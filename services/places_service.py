"""OpenStreetMap Overpass API nearby venue discovery service.

Fetches real nearby supermarkets, bakeries, pharmacies, restaurants,
convenience stores, and malls within a configurable radius (default 1,500 m)
with zero API key or credit card required.
"""

from __future__ import annotations

from typing import Any

import requests

from services.geo_utils import haversine_m, offset_coordinate, validate_coordinates

OVERPASS_ENDPOINTS: tuple[str, ...] = (
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
    "https://lz4.overpass-api.de/api/interpreter",
)

VENUE_TYPE_PRIORITY: tuple[str, ...] = (
    "supermarket",
    "bakery",
    "pharmacy",
    "restaurant",
    "convenience",
    "mall",
)

USER_AGENT = "ExpiryRadar-UniversityDSAProject/2.0 (Educational Hyperlocal Demo)"


def build_overpass_query(lat: float, lon: float, radius_m: int = 1500) -> str:
    """Build Overpass QL query fetching target retail/food venues within radius_m."""
    lat_f, lon_f = validate_coordinates(lat, lon)
    r = max(100, min(5000, int(radius_m)))
    return f"""
[out:json][timeout:18];
(
  nwr["shop"="supermarket"](around:{r},{lat_f},{lon_f});
  nwr["shop"="bakery"](around:{r},{lat_f},{lon_f});
  nwr["amenity"="pharmacy"](around:{r},{lat_f},{lon_f});
  nwr["amenity"="restaurant"](around:{r},{lat_f},{lon_f});
  nwr["shop"="convenience"](around:{r},{lat_f},{lon_f});
  nwr["shop"="mall"](around:{r},{lat_f},{lon_f});
);
out center tags 120;
""".strip()


def _classify_venue_type(tags: dict[str, Any]) -> str | None:
    shop = str(tags.get("shop", "")).lower()
    amenity = str(tags.get("amenity", "")).lower()

    if shop == "mall":
        return "mall"
    if shop == "supermarket":
        return "supermarket"
    if shop == "bakery":
        return "bakery"
    if amenity == "pharmacy" or shop == "chemist":
        return "pharmacy"
    if shop == "convenience":
        return "convenience"
    if amenity == "restaurant":
        return "restaurant"
    return None


def _extract_address(tags: dict[str, Any], venue_type: str) -> str:
    parts: list[str] = []
    for key in ("addr:housenumber", "addr:street", "addr:suburb", "addr:district", "addr:city"):
        val = str(tags.get(key, "")).strip()
        if val and val not in parts:
            parts.append(val)
    if parts:
        return ", ".join(parts[:3])
    branch = str(tags.get("branch", "")).strip()
    if branch:
        return branch
    return f"Local {venue_type.title()}"


def parse_overpass_elements(
    elements: list[dict[str, Any]],
    user_lat: float,
    user_lon: float,
    limit: int = 14,
) -> list[dict[str, Any]]:
    """Normalize, deduplicate, and diversify raw Overpass JSON elements."""
    buckets: dict[str, list[dict[str, Any]]] = {vt: [] for vt in VENUE_TYPE_PRIORITY}
    seen_keys: set[tuple[str, str]] = set()

    for elem in elements:
        tags = elem.get("tags")
        if not isinstance(tags, dict):
            continue

        name = str(tags.get("name:en") or tags.get("name") or "").strip()
        if not name:
            continue

        venue_type = _classify_venue_type(tags)
        if venue_type is None:
            continue

        v_lat = elem.get("lat")
        v_lon = elem.get("lon")
        if v_lat is None or v_lon is None:
            center = elem.get("center")
            if isinstance(center, dict):
                v_lat = center.get("lat")
                v_lon = center.get("lon")
        if v_lat is None or v_lon is None:
            continue

        v_lat_f = round(float(v_lat), 6)
        v_lon_f = round(float(v_lon), 6)
        dist_m = haversine_m(user_lat, user_lon, v_lat_f, v_lon_f)

        dedup_key = (name.lower(), venue_type)
        if dedup_key in seen_keys:
            continue
        seen_keys.add(dedup_key)

        osm_type = str(elem.get("type", "node"))
        osm_id = elem.get("id", len(seen_keys))

        buckets[venue_type].append(
            {
                "store_id": f"osm_{osm_type}_{osm_id}",
                "name": name,
                "venue_type": venue_type,
                "lat": v_lat_f,
                "lon": v_lon_f,
                "address": _extract_address(tags, venue_type),
                "distance_from_user_m": dist_m,
            }
        )

    # Sort each venue bucket closest-first so round-robin picks nearby diverse outlets
    for vt in VENUE_TYPE_PRIORITY:
        buckets[vt].sort(key=lambda item: item["distance_from_user_m"])

    selected: list[dict[str, Any]] = []
    round_idx = 0
    while len(selected) < limit:
        added_in_round = False
        for vt in VENUE_TYPE_PRIORITY:
            bucket = buckets[vt]
            if round_idx < len(bucket):
                selected.append(bucket[round_idx])
                added_in_round = True
                if len(selected) >= limit:
                    break
        if not added_in_round:
            break
        round_idx += 1

    selected.sort(key=lambda item: item["distance_from_user_m"])
    return selected


def generate_fallback_nearby_venues(
    lat: float, lon: float, limit: int = 12
) -> list[dict[str, Any]]:
    """Generate realistic geo-offset venues around (lat, lon) if offline."""
    lat_f, lon_f = validate_coordinates(lat, lon)
    specs = [
        ("Metro Plaza Mall", "mall", 140.0, 90.0, "Central Promenade"),
        ("GreenLeaf Supermarket", "supermarket", 160.0, 120.0, "Central Promenade"),
        ("Golden Crust Bakery", "bakery", 230.0, -80.0, "Baker's Walk"),
        ("CarePlus Pharmacy", "pharmacy", -180.0, 150.0, "Health Avenue"),
        ("Bistro Olive Kitchen", "restaurant", 310.0, 190.0, "Market Street"),
        ("FreshMart Convenience", "convenience", -290.0, -140.0, "Corner Plaza"),
        ("Sunrise Boulangerie", "bakery", 480.0, 260.0, "North Arcade"),
        ("MediQuick Pharmacy", "pharmacy", -410.0, 310.0, "South Boulevard"),
        ("Harvest Grocers", "supermarket", 590.0, -240.0, "West Commons"),
        ("Harborview Galleria", "mall", 640.0, -290.0, "West Commons"),
        ("Saffron Grill & Deli", "restaurant", -540.0, -320.0, "Garden Row"),
        ("Artisan Loaf Co.", "bakery", 760.0, -350.0, "Harbor Walk"),
    ]
    venues: list[dict[str, Any]] = []
    for idx, (name, vtype, north_m, east_m, street) in enumerate(specs[:limit], start=1):
        v_lat, v_lon = offset_coordinate(lat_f, lon_f, north_m, east_m)
        venues.append(
            {
                "store_id": f"fallback_{idx}",
                "name": name,
                "venue_type": vtype,
                "lat": v_lat,
                "lon": v_lon,
                "address": street,
                "distance_from_user_m": haversine_m(lat_f, lon_f, v_lat, v_lon),
            }
        )
    venues.sort(key=lambda item: item["distance_from_user_m"])
    return venues


def fetch_nearby_venues_with_source(
    lat: float,
    lon: float,
    radius_m: int = 1500,
    limit: int = 14,
    timeout_s: int = 16,
) -> tuple[list[dict[str, Any]], str]:
    """Fetch nearby OpenStreetMap venues with multi-mirror failover and source label."""
    lat_f, lon_f = validate_coordinates(lat, lon)
    query = build_overpass_query(lat_f, lon_f, radius_m=radius_m)
    headers = {"User-Agent": USER_AGENT, "Accept": "application/json"}

    for endpoint in OVERPASS_ENDPOINTS:
        try:
            resp = requests.post(
                endpoint,
                data={"data": query},
                headers=headers,
                timeout=timeout_s,
            )
            if resp.status_code != 200:
                continue
            payload = resp.json()
            elements = payload.get("elements", [])
            if not isinstance(elements, list):
                continue
            venues = parse_overpass_elements(elements, lat_f, lon_f, limit=limit)
            if venues:
                return venues, "OpenStreetMap (Live)"
        except (requests.RequestException, ValueError):
            continue

    return generate_fallback_nearby_venues(lat_f, lon_f, limit=min(limit, 12)), "Offline Geo Fallback"


def fetch_nearby_venues(
    lat: float, lon: float, radius_m: int = 1500, limit: int = 14
) -> list[dict[str, Any]]:
    """Fetch normalized nearby venues from OpenStreetMap Overpass API."""
    venues, _source = fetch_nearby_venues_with_source(
        lat=lat, lon=lon, radius_m=radius_m, limit=limit
    )
    return venues
