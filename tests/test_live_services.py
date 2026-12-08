"""Offline & mocked unit tests for Phase 1 Live Hyperlocal Services.

Strictly uses mocked HTTP responses and temporary paths — zero live external
API calls are executed prior to HITL Checkpoint 1.
"""

from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from services.ai_inventory_service import (
    FALLBACK_MODEL,
    PRIMARY_MODEL,
    generate_deterministic_deals_for_stores,
    generate_live_deals,
)
from services.cache_manager import clear_live_cache, load_cached_scan, save_cached_scan
from services.geo_utils import haversine_m, offset_coordinate, round_coord_key, validate_coordinates
from services.places_service import (
    fetch_nearby_venues_with_source,
    parse_overpass_elements,
)


def test_haversine_and_coord_helpers() -> None:
    assert haversine_m(25.2048, 55.2708, 25.2048, 55.2708) == 0.0
    lat2, lon2 = offset_coordinate(25.2048, 55.2708, 300.0, 400.0)
    dist = haversine_m(25.2048, 55.2708, lat2, lon2)
    # 3-4-5 right triangle -> ~500 m
    assert 490.0 <= dist <= 510.0
    assert round_coord_key(25.20484, 55.27081, precision=3) == "25.205,55.271"

    with pytest.raises(ValueError):
        validate_coordinates(95.0, 55.0)


def test_cache_manager_save_load_and_clear(tmp_path: Path) -> None:
    cache_file = tmp_path / "live_cache.json"
    stores = [{"store_id": "s1", "name": "Test Bakery", "venue_type": "bakery"}]
    deals = [{"deal_id": 105, "item_name": "Croissant", "store_name": "Test Bakery"}]

    assert load_cached_scan(25.2048, 55.2708, cache_path=cache_file) is None

    save_cached_scan(
        lat=25.2048,
        lon=55.2708,
        radius_m=1500,
        stores=stores,
        deals=deals,
        ai_source=f"OpenRouter ({PRIMARY_MODEL})",
        cache_path=cache_file,
    )

    # Nearby coordinate in same ~110 m rounded grid cell hits cache
    loaded = load_cached_scan(25.2049, 55.2709, radius_m=1500, cache_path=cache_file)
    assert loaded is not None
    assert loaded["stores"][0]["name"] == "Test Bakery"
    assert loaded["ai_source"] == f"OpenRouter ({PRIMARY_MODEL})"

    clear_live_cache(cache_path=cache_file)
    assert not cache_file.exists()


def test_places_service_overpass_parser_and_offline_fallback() -> None:
    elements = [
        {
            "type": "node",
            "id": 101,
            "lat": 25.2055,
            "lon": 55.2712,
            "tags": {"name": "Al Maya Supermarket", "shop": "supermarket", "addr:street": "Sheikh Zayed Rd"},
        },
        {
            "type": "way",
            "id": 202,
            "center": {"lat": 25.2060, "lon": 55.2720},
            "tags": {"name": "Paul Bakery", "shop": "bakery"},
        },
        {
            "type": "node",
            "id": 303,
            "lat": 25.2040,
            "lon": 55.2701,
            "tags": {"name": "Life Pharmacy", "amenity": "pharmacy"},
        },
        # Duplicate name+type should be deduplicated
        {
            "type": "node",
            "id": 304,
            "lat": 25.2090,
            "lon": 55.2790,
            "tags": {"name": "Life Pharmacy", "amenity": "pharmacy"},
        },
    ]

    parsed = parse_overpass_elements(elements, 25.2048, 55.2708, limit=14)
    assert len(parsed) == 3
    assert {v["venue_type"] for v in parsed} == {"supermarket", "bakery", "pharmacy"}
    assert all(v["distance_from_user_m"] >= 0 for v in parsed)

    # Simulate total network failure -> returns Offline Geo Fallback without crashing
    with patch("services.places_service.requests.post", side_effect= OSError("No network")):
        # Note: requests.RequestException caught; simulate RequestException
        import requests as req_mod

        with patch(
            "services.places_service.requests.post",
            side_effect=req_mod.ConnectionError("Offline"),
        ):
            fallback_venues, source = fetch_nearby_venues_with_source(25.2048, 55.2708)
            assert source == "Offline Geo Fallback"
            assert len(fallback_venues) >= 8


def test_ai_inventory_primary_fallback_and_offline_modes() -> None:
    stores = [
        {"store_id": "1", "name": "Al Maya Supermarket", "venue_type": "supermarket"},
        {"store_id": "2", "name": "Paul Bakery", "venue_type": "bakery"},
        {"store_id": "3", "name": "Life Pharmacy", "venue_type": "pharmacy"},
    ]

    # 1. Primary fails -> Fallback Nemotron 3.5 succeeds (even with ```json fences!)
    fenced_json = """```json
    [
      {"item_name": "Sourdough Loaf", "store_name": "Paul Bakery", "category": "Bakery", "original_price": 8.0, "discounted_price": 3.0, "hours_until_expiry": 2.5},
      {"item_name": "Butter Croissants", "store_name": "Paul Bakery", "category": "Bakery", "original_price": 10.0, "discounted_price": 4.0, "hours_until_expiry": 3.0},
      {"item_name": "Greek Yogurt", "store_name": "Al Maya Supermarket", "category": "Dairy", "original_price": 6.0, "discounted_price": 2.4, "hours_until_expiry": 2.0},
      {"item_name": "Vitamin C Pack", "store_name": "Life Pharmacy", "category": "Pharmacy", "original_price": 15.0, "discounted_price": 6.0, "hours_until_expiry": 4.0}
    ]
    ```"""

    fail_resp = MagicMock(status_code=429)
    ok_resp = MagicMock(status_code=200)
    ok_resp.json.return_value = {
        "choices": [{"message": {"content": fenced_json}}]
    }

    with patch("services.ai_inventory_service.requests.post", side_effect=[fail_resp, ok_resp]) as mock_post:
        deals, source = generate_live_deals(stores, api_key="sk-or-test-key")
        assert mock_post.call_count == 2
        assert source == f"OpenRouter ({FALLBACK_MODEL})"
        assert len(deals) == 4
        # Even though LLM gave all hours > 2.0, normalizer enforces >=25% urgent <=1.0h!
        urgent = [d for d in deals if 0.0 < d["hours_until_expiry"] <= 1.0]
        assert len(urgent) >= 2
        assert len({d["deal_id"] for d in deals}) == 4

    # 2. Missing API key -> Offline deterministic template fallback
    offline_deals, offline_src = generate_live_deals(stores, api_key="")
    assert offline_src == "Offline POS Template Fallback"
    assert len(offline_deals) >= 6
    urgent_offline = [d for d in offline_deals if 0.0 < d["hours_until_expiry"] <= 1.0]
    assert len(urgent_offline) >= len(offline_deals) // 4


def test_phase2_live_world_into_pure_dsa_and_radius_rebuild() -> None:
    from http import HTTPStatus

    from server import handle_api_post
    from services.places_service import generate_fallback_nearby_venues
    from services.radar_engine import RadarEngine

    engine = RadarEngine.create_seeded()
    stores = generate_fallback_nearby_venues(25.2048, 55.2708, limit=10)
    deals = generate_deterministic_deals_for_stores(stores)

    summary = engine.load_live_world(
        user_lat=25.2048,
        user_lon=55.2708,
        store_dicts=stores,
        deal_dicts=deals,
        walking_radius_m=450.0,
        map_source="OpenStreetMap (Live)",
        ai_source=f"OpenRouter ({PRIMARY_MODEL})",
    )

    assert summary["stores_loaded"] == 10
    assert summary["deals_loaded"] == len(deals)
    assert engine.store_directory.total_deal_count() == len(deals)
    assert len(engine.deal_bst) == len(deals)
    assert len(engine.urgent_ticker) >= len(deals) // 4
    assert engine.urgent_ticker.verify_circular_invariant() is True

    # Rebuilding walking radius via API increases edges when radius widens 200m -> 900m
    code_small, resp_small = handle_api_post(engine, "/api/rebuild-graph", {"walking_radius_m": 200})
    code_large, resp_large = handle_api_post(engine, "/api/rebuild-graph", {"walking_radius_m": 900})
    assert code_small == HTTPStatus.OK and code_large == HTTPStatus.OK
    assert resp_large["walking_edges"] > resp_small["walking_edges"]

    # BFS runs cleanly on the live geographic StoreNetworkGraph
    bfs_res = engine.discover_nearby_outlets(stores[0]["name"], max_hops=3)
    assert bfs_res.vertices_visited > 1
    assert len(bfs_res.hop_groups) >= 1
