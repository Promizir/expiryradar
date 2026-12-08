# ExpiryRadar — Live Hyperlocal Upgrade Blueprint (`LIVE_UPGRADE_PLAN.md`)

> **Architecture Goal:** Upgrade ExpiryRadar from a static-seed demo into a live, real-world hyperlocal web application powered by **OpenStreetMap (Overpass API)** and **OpenRouter AI**, while strictly preserving 100% pure, from-scratch Python implementations of all Data Structures & Algorithms (CLO1–CLO5) inside `dsa/`.

## 1. Strict 3-Layer Separation
1. **Layer 1 — External Live Services (`services/`)**
   - `geo_utils.py`: Pure Haversine distance calculator (meters) & coordinate rounding.
   - `places_service.py`: OpenStreetMap Overpass API fetcher (1,500 m radius; supermarkets, bakeries, pharmacies, restaurants, groceries, malls). No API key required.
   - `ai_inventory_service.py`: Single batched structured-JSON OpenRouter client (`google/gemma-4-26b-a4b-it:free` -> `nvidia/nemotron-3.5-lightning:free` -> deterministic offline POS generator). Guarantees >= 25% deals with `hours_until_expiry <= 1.0`.
   - `cache_manager.py`: Local disk cache (`data/live_cache.json`) keyed by rounded `(lat, lon)`.
2. **Layer 2 — Pure From-Scratch DSA Engine (`dsa/`) — UNTOUCHED ACADEMIC CORE**
   - Zero UI/API imports, zero forbidden built-ins (`.sort()`, `sorted()`, `dict`, `set`, `bisect`, `heapq`, `networkx`, `collections`).
   - All 10 required DSA concepts populated from live neighborhood venues & deals.
3. **Layer 3 — Interactive Live Map & Web UI**
   - Live street map with user pin, click-to-relocate neighborhood scan, `200 m – 1,000 m` Walking Edge Radius slider (default `450 m`), BFS hop-colored store markers, Urgent `< 1h` Circular Ticker, Doubly Linked List History, Search & BST Arena, Benchmarks, and Merchant Post Deal form.

## 2. Build Phases & HITL Checkpoints
- **Phase 1:** Environment, Config & Live Data Services (`geo_utils`, `cache_manager`, `places_service`, `ai_inventory_service`) -> **STOP at HITL Checkpoint 1** (collect `OPENROUTER_API_KEY` & default location).
- **Phase 2:** Connect Live Geography & Deals to Pure `dsa/` Engine (`Store` metadata, Haversine walking edges within `450 m` + category affinity edges, custom `FIFOQueue` BFS).
- **Phase 3 & 4:** Interactive Live Map UI, Walking Radius Slider, Source Badges, & Demo Reliability Verification -> **STOP at HITL Checkpoint 2**.
