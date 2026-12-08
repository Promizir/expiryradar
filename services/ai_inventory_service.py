"""OpenRouter AI simulated merchant POS clearance deal generator.

Sends all discovered neighborhood venues in ONE single batched structured-JSON
request to OpenRouter with automatic 3-tier failover:
    1. Primary:  google/gemma-4-26b-a4b-it:free
    2. Fallback: nvidia/nemotron-3.5-lightning:free
    3. Offline:  Deterministic venue-aware local POS template generator

Strictly validates every returned deal and guarantees >= 25% of generated deals
have hours_until_expiry <= 1.0 so UrgentAlertTicker (Circular Linked List) is
always populated for live demos.
"""

from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Any

import requests

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover
    load_dotenv = None

OPENROUTER_CHAT_URL = "https://openrouter.ai/api/v1/chat/completions"
PRIMARY_MODEL = "google/gemma-4-26b-a4b-it:free"
FALLBACK_MODEL = "nvidia/nemotron-3.5-lightning:free"
SECONDARY_FALLBACK_MODEL = "google/gemma-4-26b-a4b-it"

ALLOWED_CATEGORIES: tuple[str, ...] = (
    "Bakery",
    "Dairy",
    "Pharmacy",
    "Produce",
    "Prepared Food",
)

_VENUE_TEMPLATES: dict[str, list[tuple[str, str, float, float]]] = {
    "supermarket": [
        ("Organic Greek Yogurt Tub (500g)", "Dairy", 6.50, 2.60),
        ("Baby Spinach & Rocket Salad Box", "Produce", 5.20, 1.95),
        ("Fresh Atlantic Salmon Maki Pack", "Prepared Food", 13.00, 4.55),
    ],
    "bakery": [
        ("Artisan Sourdough Country Boule", "Bakery", 7.80, 2.35),
        ("All-Butter Croissant 4-Pack", "Bakery", 9.00, 2.70),
        ("Cinnamon Brioche Swirl Duo", "Bakery", 7.50, 2.60),
    ],
    "pharmacy": [
        ("Vitamin C + Zinc Effervescent (20s)", "Pharmacy", 14.00, 5.60),
        ("Probiotic Daily Flora Capsules", "Pharmacy", 22.00, 9.90),
        ("Electrolyte Hydration Sachets (10s)", "Pharmacy", 11.50, 4.60),
    ],
    "restaurant": [
        ("Grilled Chicken Mezze & Quinoa Box", "Prepared Food", 12.50, 4.50),
        ("Roasted Vegetable Lasagna Portion", "Prepared Food", 11.00, 3.85),
        ("Fresh Caesar Wrap & Fruit Cup", "Prepared Food", 9.50, 3.30),
    ],
    "convenience": [
        ("Farmhouse Whole Milk (1L)", "Dairy", 3.80, 1.50),
        ("Ripe Hass Avocados Twin-Pack", "Produce", 5.00, 2.00),
        ("Egg & Cress Deli Sandwich", "Prepared Food", 6.00, 2.10),
    ],
    "mall": [
        ("Food-Court Sushi Bento Box", "Prepared Food", 14.50, 5.10),
        ("Glazed Pastry Assortment Box", "Bakery", 10.00, 3.50),
    ],
}


def load_openrouter_api_key() -> str:
    """Load OPENROUTER_API_KEY from environment or project .env file."""
    env_path = Path(__file__).resolve().parent.parent / ".env"
    if load_dotenv is not None and env_path.exists():
        load_dotenv(dotenv_path=env_path, override=True)
    elif env_path.exists():
        for line in env_path.read_text(encoding="utf-8").splitlines():
            stripped = line.strip()
            if stripped and not stripped.startswith("#") and "=" in stripped:
                k, v = stripped.split("=", 1)
                if k.strip() == "OPENROUTER_API_KEY":
                    os.environ["OPENROUTER_API_KEY"] = v.strip().strip('"').strip("'")

    key = os.environ.get("OPENROUTER_API_KEY", "").strip()
    if key in ("", "your_openrouter_api_key_here"):
        return ""
    return key


def _balanced_bst_ids(count: int, start_id: int = 105, step: int = 4) -> list[int]:
    """Generate `count` unique integers ordered median-first for a balanced DealBST."""
    sorted_ids = [start_id + i * step for i in range(count)]
    ordered: list[int] = []

    def _emit_median(low: int, high: int) -> None:
        if low > high:
            return
        mid = (low + high) // 2
        ordered.append(sorted_ids[mid])
        _emit_median(low, mid - 1)
        _emit_median(mid + 1, high)

    _emit_median(0, len(sorted_ids) - 1)
    return ordered


def _build_batched_prompt(stores: list[dict[str, Any]]) -> str:
    store_lines = [
        f'- "{s["name"]}" (type: {s.get("venue_type", "supermarket")})'
        for s in stores
    ]
    stores_block = "\n".join(store_lines)
    return (
        "You are simulating a live hyperlocal near-expiry clearance POS feed.\n"
        "Generate 2 to 3 realistic evening clearance deals for EACH store listed below.\n"
        "RULES:\n"
        "1. Return ONLY valid JSON — a single JSON array of deal objects (no markdown prose).\n"
        "2. Use the EXACT `store_name` strings from the list below.\n"
        f"3. `category` MUST be one of: {list(ALLOWED_CATEGORIES)}.\n"
        "4. Discounts must be 40% to 70% off (`0 < discounted_price < original_price`).\n"
        "5. At least 30% of deals MUST have `hours_until_expiry` between 0.3 and 0.9 "
        "(urgent flash deals), and the rest between 1.2 and 5.0.\n"
        "6. Each object must have keys: `item_name`, `store_name`, `category`, "
        "`original_price`, `discounted_price`, `hours_until_expiry`.\n\n"
        f"STORES:\n{stores_block}\n"
    )


def _extract_json_array(raw_text: str) -> list[dict[str, Any]]:
    """Extract a JSON list of dicts even if wrapped in markdown code fences."""
    cleaned = raw_text.strip()
    fence_match = re.search(r"```(?:json)?\s*([\s\S]*?)```", cleaned)
    if fence_match:
        cleaned = fence_match.group(1).strip()

    try:
        parsed = json.loads(cleaned)
    except json.JSONDecodeError:
        bracket_start = cleaned.find("[")
        bracket_end = cleaned.rfind("]")
        if bracket_start == -1 or bracket_end == -1 or bracket_end <= bracket_start:
            raise ValueError("No JSON array found in model output")
        parsed = json.loads(cleaned[bracket_start : bracket_end + 1])

    if isinstance(parsed, dict):
        for key in ("deals", "items", "data"):
            if isinstance(parsed.get(key), list):
                parsed = parsed[key]
                break

    if not isinstance(parsed, list):
        raise ValueError("Parsed JSON root is not a list")
    return [item for item in parsed if isinstance(item, dict)]


def _normalize_and_enforce_urgent_mix(
    raw_deals: list[dict[str, Any]],
    stores: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Validate fields, match store names, assign balanced IDs, and ensure >=25% <=1.0h."""
    valid_store_map = {s["name"].lower(): s["name"] for s in stores}
    default_store_name = stores[0]["name"]

    normalized: list[dict[str, Any]] = []
    for item in raw_deals:
        item_name = str(item.get("item_name", "")).strip()
        if not item_name:
            continue

        raw_store = str(item.get("store_name", "")).strip()
        store_name = valid_store_map.get(raw_store.lower())
        if store_name is None:
            # Fuzzy substring match for minor capitalization/punctuation edits by LLM
            for lower_name, canonical in valid_store_map.items():
                if lower_name in raw_store.lower() or raw_store.lower() in lower_name:
                    store_name = canonical
                    break
        if store_name is None:
            store_name = default_store_name

        raw_cat = str(item.get("category", "")).strip()
        if raw_cat == "Ready-to-Eat":
            category = "Prepared Food"
        elif raw_cat in ALLOWED_CATEGORIES:
            category = raw_cat
        else:
            category = "Prepared Food"

        try:
            orig = round(float(item.get("original_price", 8.0)), 2)
            disc = round(float(item.get("discounted_price", 3.2)), 2)
            hours = round(float(item.get("hours_until_expiry", 1.8)), 2)
        except (TypeError, ValueError):
            continue

        if orig <= 0.5:
            orig = 8.0
        if disc <= 0.0 or disc >= orig:
            disc = round(orig * 0.45, 2)
        if hours <= 0.0:
            hours = 0.5
        elif hours > 12.0:
            hours = 5.0

        discount_pct = round((1.0 - disc / orig) * 100.0, 1)
        normalized.append(
            {
                "deal_id": 0,  # Assigned below in balanced BST order
                "item_name": item_name,
                "store_name": store_name,
                "category": category,
                "original_price": orig,
                "discounted_price": disc,
                "discount_percent": discount_pct,
                "hours_until_expiry": hours,
            }
        )

    if len(normalized) < max(3, len(stores)):
        raise ValueError("Insufficient valid deals returned by AI response")

    # Guarantee at least 25% of deals are in the urgent <= 1.0h flash window
    min_urgent = max(2, (len(normalized) + 3) // 4)
    urgent_indices = [i for i, d in enumerate(normalized) if 0.0 < d["hours_until_expiry"] <= 1.0]
    urgent_hours_cycle = (0.3, 0.5, 0.7, 0.9)
    idx_cursor = 0
    while len(urgent_indices) < min_urgent and idx_cursor < len(normalized):
        if normalized[idx_cursor]["hours_until_expiry"] > 1.0:
            normalized[idx_cursor]["hours_until_expiry"] = urgent_hours_cycle[
                len(urgent_indices) % len(urgent_hours_cycle)
            ]
            urgent_indices.append(idx_cursor)
        idx_cursor += 1

    balanced_ids = _balanced_bst_ids(len(normalized))
    for deal_dict, deal_id in zip(normalized, balanced_ids):
        deal_dict["deal_id"] = deal_id

    return normalized


def generate_deterministic_deals_for_stores(stores: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Offline fallback generating 2-3 realistic venue-matched clearance deals per store."""
    if not stores:
        return []

    hours_schedule = (0.4, 1.4, 2.5, 0.7, 1.8, 3.6, 0.9, 2.2, 4.5, 0.5, 1.6, 3.0)
    raw_deals: list[dict[str, Any]] = []
    h_idx = 0

    for store in stores:
        vtype = str(store.get("venue_type", "supermarket")).lower()
        templates = _VENUE_TEMPLATES.get(vtype, _VENUE_TEMPLATES["supermarket"])
        count_for_store = 2 if vtype == "mall" else min(3, len(templates))

        for t_idx in range(count_for_store):
            item_name, category, orig, disc = templates[t_idx]
            hours = hours_schedule[h_idx % len(hours_schedule)]
            h_idx += 1
            raw_deals.append(
                {
                    "item_name": item_name,
                    "store_name": store["name"],
                    "category": category,
                    "original_price": orig,
                    "discounted_price": disc,
                    "hours_until_expiry": hours,
                }
            )

    return _normalize_and_enforce_urgent_mix(raw_deals, stores)


def _call_openrouter_model(
    model_name: str,
    prompt: str,
    api_key: str,
    timeout_s: int = 28,
) -> list[dict[str, Any]]:
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "http://localhost:8000",
        "X-Title": "ExpiryRadar Hyperlocal DSA Platform",
    }
    payload = {
        "model": model_name,
        "messages": [
            {
                "role": "user",
                "content": prompt,
            }
        ],
        "temperature": 0.4,
        "max_tokens": 2600,
    }
    resp = requests.post(
        OPENROUTER_CHAT_URL,
        headers=headers,
        json=payload,
        timeout=timeout_s,
    )
    if resp.status_code != 200:
        raise RuntimeError(f"OpenRouter HTTP {resp.status_code} for {model_name}")
    body = resp.json()
    choices = body.get("choices", [])
    if not choices:
        raise RuntimeError(f"Empty choices from {model_name}")
    content = str(choices[0].get("message", {}).get("content", ""))
    return _extract_json_array(content)


def generate_live_deals(
    stores: list[dict[str, Any]],
    api_key: str | None = None,
) -> tuple[list[dict[str, Any]], str]:
    """Generate 2-3 near-expiry deals per store via OpenRouter with 3-tier fallback.

    Fallback order:
        1. google/gemma-4-26b-a4b-it:free
        2. nvidia/nemotron-3.5-lightning:free
        3. Local Deterministic POS Fallback (offline / missing key / rate-limited)

    Returns:
        Tuple of (validated_deals_list, model_source_label).
    """
    if not stores:
        return [], "No Stores Provided"

    resolved_key = (api_key if api_key is not None else load_openrouter_api_key()).strip()
    if resolved_key:
        prompt = _build_batched_prompt(stores)
        for model_id in (PRIMARY_MODEL, FALLBACK_MODEL, SECONDARY_FALLBACK_MODEL):
            try:
                raw_items = _call_openrouter_model(model_id, prompt, resolved_key)
                validated = _normalize_and_enforce_urgent_mix(raw_items, stores)
                return validated, f"OpenRouter ({model_id})"
            except Exception:
                continue

    return generate_deterministic_deals_for_stores(stores), "Offline POS Template Fallback"
