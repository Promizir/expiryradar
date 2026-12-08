"""Local JSON disk cache for scanned neighborhood venues and AI deals.

Keys scans by rounded (lat, lon) + scan radius so repeated refreshes or
campus Wi-Fi hiccups during a live demo load instantaneously without
hammering Overpass or OpenRouter rate limits.
"""

from __future__ import annotations

import json
import os
import tempfile
import threading
import time
from pathlib import Path
from typing import Any

from services.geo_utils import round_coord_key

DEFAULT_CACHE_PATH = Path(
    os.environ.get(
        "EXPIRYRADAR_CACHE_PATH",
        str(Path(__file__).resolve().parent.parent / "data" / "live_cache.json"),
    )
)
TMP_FALLBACK_CACHE_PATH = Path(tempfile.gettempdir()) / "expiryradar_live_cache.json"
_CACHE_LOCK = threading.Lock()


def make_scan_cache_key(lat: float, lon: float, radius_m: int = 1500, precision: int = 3) -> str:
    """Build deterministic cache key for a neighborhood scan."""
    return f"{round_coord_key(lat, lon, precision=precision)}|r={int(radius_m)}"


def _read_raw_cache(cache_path: Path) -> dict[str, Any]:
    if not cache_path.exists():
        return {}
    try:
        raw = json.loads(cache_path.read_text(encoding="utf-8"))
        return raw if isinstance(raw, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def load_cached_scan(
    lat: float,
    lon: float,
    radius_m: int = 1500,
    max_age_hours: float = 24.0,
    cache_path: Path = DEFAULT_CACHE_PATH,
) -> dict[str, Any] | None:
    """Return cached neighborhood scan entry if present and younger than max_age_hours."""
    key = make_scan_cache_key(lat, lon, radius_m=radius_m)
    with _CACHE_LOCK:
        store = _read_raw_cache(cache_path)
        entry = store.get(key)
        if not isinstance(entry, dict) and cache_path == DEFAULT_CACHE_PATH:
            entry = _read_raw_cache(TMP_FALLBACK_CACHE_PATH).get(key)
        if not isinstance(entry, dict):
            return None

        saved_ts = float(entry.get("timestamp", 0.0))
        if max_age_hours > 0 and (time.time() - saved_ts) > max_age_hours * 3600.0:
            return None

        if not entry.get("stores") or not entry.get("deals"):
            return None
        if "Fallback" in str(entry.get("map_source", "")):
            return None
        return entry


def save_cached_scan(
    lat: float,
    lon: float,
    radius_m: int,
    stores: list[dict[str, Any]],
    deals: list[dict[str, Any]],
    ai_source: str,
    map_source: str = "OpenStreetMap (Live)",
    cache_path: Path = DEFAULT_CACHE_PATH,
) -> str:
    """Persist a scanned neighborhood payload to disk and return its cache key."""
    key = make_scan_cache_key(lat, lon, radius_m=radius_m)
    payload = {
        "cache_key": key,
        "timestamp": round(time.time(), 2),
        "center_lat": round(float(lat), 6),
        "center_lon": round(float(lon), 6),
        "radius_m": int(radius_m),
        "map_source": map_source,
        "ai_source": ai_source,
        "stores": stores,
        "deals": deals,
    }
    with _CACHE_LOCK:
        target = cache_path
        try:
            data = _read_raw_cache(target)
            data[key] = payload
            target.parent.mkdir(parents=True, exist_ok=True)
            tmp_path = target.with_suffix(".tmp")
            tmp_path.write_text(json.dumps(data, indent=2), encoding="utf-8")
            tmp_path.replace(target)
        except OSError:
            if cache_path != DEFAULT_CACHE_PATH:
                raise
            fallback_data = _read_raw_cache(TMP_FALLBACK_CACHE_PATH)
            fallback_data[key] = payload
            tmp_fb = TMP_FALLBACK_CACHE_PATH.with_suffix(".tmp")
            try:
                tmp_fb.write_text(json.dumps(fallback_data, indent=2), encoding="utf-8")
                tmp_fb.replace(TMP_FALLBACK_CACHE_PATH)
            except OSError:
                pass
    return key


def clear_live_cache(cache_path: Path = DEFAULT_CACHE_PATH) -> None:
    """Delete the local live neighborhood cache file if it exists."""
    with _CACHE_LOCK:
        if cache_path.exists():
            cache_path.unlink()
