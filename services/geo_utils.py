"""Pure mathematical geographic utilities for hyperlocal distance & grid keys.

Provides exact Haversine great-circle distance in meters (used to construct
real neighborhood walking edges in StoreNetworkGraph) and coordinate rounding
for deterministic neighborhood disk caching.
"""

from __future__ import annotations

import math

EARTH_RADIUS_M: float = 6_371_000.0


def validate_coordinates(lat: float, lon: float) -> tuple[float, float]:
    """Validate latitude [-90, 90] and longitude [-180, 180]."""
    lat_f = float(lat)
    lon_f = float(lon)
    if not (-90.0 <= lat_f <= 90.0):
        raise ValueError(f"Latitude must be in [-90, 90], got {lat_f}")
    if not (-180.0 <= lon_f <= 180.0):
        raise ValueError(f"Longitude must be in [-180, 180], got {lon_f}")
    return lat_f, lon_f


def haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Compute great-circle distance in meters between two WGS84 coordinates.

    Time Complexity: O(1)
    Space Complexity: O(1)
    """
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)

    sin_half_phi = math.sin(delta_phi / 2.0)
    sin_half_lambda = math.sin(delta_lambda / 2.0)

    a = (
        sin_half_phi * sin_half_phi
        + math.cos(phi1) * math.cos(phi2) * sin_half_lambda * sin_half_lambda
    )
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(max(0.0, 1.0 - a)))
    return round(EARTH_RADIUS_M * c, 1)


def round_coord_key(lat: float, lon: float, precision: int = 3) -> str:
    """Round (lat, lon) into a stable string cache key (~110 m cell at precision=3)."""
    lat_f, lon_f = validate_coordinates(lat, lon)
    return f"{lat_f:.{precision}f},{lon_f:.{precision}f}"


def offset_coordinate(lat: float, lon: float, north_m: float, east_m: float) -> tuple[float, float]:
    """Return (lat, lon) displaced by north_m and east_m meters (for offline geo fallback)."""
    d_lat = (north_m / EARTH_RADIUS_M) * (180.0 / math.pi)
    cos_lat = max(0.01, math.cos(math.radians(lat)))
    d_lon = (east_m / (EARTH_RADIUS_M * cos_lat)) * (180.0 / math.pi)
    return round(lat + d_lat, 6), round(lon + d_lon, 6)
