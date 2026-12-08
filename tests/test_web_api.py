"""End-to-end REST API & static web asset verification for server.py."""

from __future__ import annotations

from http import HTTPStatus

from server import WEB_DIR, handle_api_get, handle_api_post
from services.radar_engine import RadarEngine


def test_web_static_assets_present() -> None:
    expected = [
        "index.html",
        "css/styles.css",
        "js/api.js",
        "js/diagrams.js",
        "js/charts.js",
        "js/app.js",
    ]
    for rel in expected:
        asset = WEB_DIR / rel
        assert asset.exists() and asset.stat().st_size > 100, f"Missing asset: {asset}"


def test_web_api_full_dsa_lifecycle() -> None:
    engine = RadarEngine.create_seeded()

    # 0. Cloud health check endpoint
    code, health = handle_api_get(engine, "/api/health")
    assert code == HTTPStatus.OK
    assert health["status"] == "ok"
    assert health["active_count"] == 24

    # 1. Initial state
    code, state = handle_api_get(engine, "/api/state")
    assert code == HTTPStatus.OK
    assert state["active_count"] == 24
    assert state["bst"]["size"] == 24
    assert state["urgent_ticker"]["size"] == 6
    assert state["urgent_ticker"]["valid"] is True

    # 2. Compare Both Sorts (Merge Sort vs Quick Sort)
    code, sort_resp = handle_api_post(
        engine,
        "/api/sort",
        {"algorithm": "Compare Both", "criterion": "discount_percent"},
    )
    assert code == HTTPStatus.OK
    assert sort_resp["mode"] == "compare"
    assert [d["deal_id"] for d in sort_resp["merge"]["deals"]] == [
        d["deal_id"] for d in sort_resp["quick"]["deals"]
    ]

    # 3. 3-Way Search Race (Linear vs Binary vs BST)
    code, search_resp = handle_api_post(engine, "/api/search", {"deal_id": 150})
    assert code == HTTPStatus.OK
    assert search_resp["linear"]["found_deal"]["deal_id"] == 150
    assert search_resp["binary"]["found_deal"]["deal_id"] == 150
    assert search_resp["bst"]["found_deal"]["deal_id"] == 150

    # 4. DLL Browsing History (visit -> visit -> back -> forward)
    code, _ = handle_api_post(engine, "/api/history/visit", {"deal_id": 150})
    assert code == HTTPStatus.OK
    code, h2 = handle_api_post(engine, "/api/history/visit", {"deal_id": 104})
    assert code == HTTPStatus.OK and h2["state"]["history"]["size"] == 2
    code, hb = handle_api_post(engine, "/api/history/back", {})
    assert code == HTTPStatus.OK and hb["state"]["history"]["current"]["deal_id"] == 150
    code, hf = handle_api_post(engine, "/api/history/forward", {})
    assert code == HTTPStatus.OK and hf["state"]["history"]["current"]["deal_id"] == 104

    # 5. CLL Ticker Next
    code, t_resp = handle_api_post(engine, "/api/ticker/next", {})
    assert code == HTTPStatus.OK and t_resp["deal"] is not None

    # 6. Simulate +1 Hour Passing (SLL prune + BST delete + CLL sync)
    code, adv = handle_api_post(engine, "/api/advance-time", {"hours": 1.0})
    assert code == HTTPStatus.OK
    assert len(adv["report"]["pruned_deals"]) == 6
    assert adv["state"]["active_count"] == 18
    assert adv["state"]["bst"]["size"] == 18
    assert adv["state"]["urgent_ticker"]["size"] == 6

    # 7. Add live urgent deal (< 1.0h)
    code, added = handle_api_post(
        engine,
        "/api/add-deal",
        {
            "item_name": "Evening Croissant Box",
            "store_name": "Golden Crust Bakery",
            "category": "Bakery",
            "original_price": 10.0,
            "discounted_price": 3.0,
            "hours_until_expiry": 0.5,
        },
    )
    assert code == HTTPStatus.OK
    assert added["deal"]["discount_percent"] == 70.0
    assert added["state"]["active_count"] == 19
    assert added["state"]["urgent_ticker"]["size"] == 7

    # 8. Graph BFS Discovery
    code, bfs_resp = handle_api_post(
        engine,
        "/api/bfs",
        {"origin_name": "Golden Crust Bakery", "max_hops": 2, "include_category_bridges": True},
    )
    assert code == HTTPStatus.OK
    assert bfs_resp["bfs"]["vertices_visited"] > 1
    assert len(bfs_resp["bfs"]["hop_groups"]) >= 1

    # 9. Benchmarks endpoint
    code, bench = handle_api_post(
        engine,
        "/api/benchmarks",
        {"max_lookup_n": 1000, "max_prune_n": 800, "expired_ratio": 0.3},
    )
    assert code == HTTPStatus.OK
    assert len(bench["lookup"]) == 5
    assert len(bench["pruning"]) == 5

    # 10. Pure dsa/ Source Code endpoint, path traversal guard & Reset
    code, src = handle_api_get(engine, "/api/source", {"file": ["bst.py"]})
    assert code == HTTPStatus.OK and "class DealBST" in src["code"]

    code, bad_src = handle_api_get(engine, "/api/source", {"file": ["../server.py"]})
    assert code == HTTPStatus.BAD_REQUEST

    code, reset = handle_api_post(engine, "/api/reset", {})
    assert code == HTTPStatus.OK and reset["state"]["active_count"] == 24
