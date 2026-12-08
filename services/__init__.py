"""Stateful application services & live hyperlocal fetchers for ExpiryRadar."""

from services.ai_inventory_service import (
    FALLBACK_MODEL,
    PRIMARY_MODEL,
    generate_deterministic_deals_for_stores,
    generate_live_deals,
    load_openrouter_api_key,
)
from services.cache_manager import (
    clear_live_cache,
    load_cached_scan,
    make_scan_cache_key,
    save_cached_scan,
)
from services.geo_utils import (
    haversine_m,
    offset_coordinate,
    round_coord_key,
    validate_coordinates,
)
from services.places_service import (
    fetch_nearby_venues,
    fetch_nearby_venues_with_source,
    generate_fallback_nearby_venues,
    parse_overpass_elements,
)
from services.radar_engine import OperationLogEntry, RadarEngine

__all__ = [
    "OperationLogEntry",
    "RadarEngine",
    "haversine_m",
    "round_coord_key",
    "validate_coordinates",
    "offset_coordinate",
    "make_scan_cache_key",
    "load_cached_scan",
    "save_cached_scan",
    "clear_live_cache",
    "fetch_nearby_venues",
    "fetch_nearby_venues_with_source",
    "parse_overpass_elements",
    "generate_fallback_nearby_venues",
    "PRIMARY_MODEL",
    "FALLBACK_MODEL",
    "load_openrouter_api_key",
    "generate_live_deals",
    "generate_deterministic_deals_for_stores",
]
