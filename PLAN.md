# PLAN.md — ExpiryRadar Master Engineering Blueprint & Execution Roadmap

> **Project:** ExpiryRadar — Hyperlocal Near-Expiry & Clearance Deal Aggregator  
> **Context:** Graded University Data Structures & Algorithms (DSA) Course Project (Python 3.11+ & Streamlit)  
> **Architecture Mandate:** Strict Two-Layer Separation — **100% Pure, From-Scratch Pointer-Based DSA Engine (`dsa/`)** + **Interactive Stateful Streamlit Web Platform (`app.py`, `services/`, `ui/`)**

---

## 0. Executive Summary, Non-Negotiable Academic Rules & CLO Verification Matrix

### 0.1 Problem & Engineering Thesis
Every evening, neighborhood supermarkets, bakeries, and pharmacies apply steep markdowns (`40%–70%` off) to near-expiry inventory. Currently, these flash deals remain isolated on physical shelf stickers with no unified live feed across nearby outlets. Computationally, clearance inventory is **highly volatile**: deals spawn, get claimed, enter `< 1 hour` urgent flash windows, and expire every hour. Storing volatile deals in static contiguous arrays incurs $O(n)$ element-shifting overhead on every mid-collection expiry deletion (degrading batch hourly sweeps to $O(k \cdot n)$). **ExpiryRadar** solves both the consumer discovery gap and the volatile-stream mutation bottleneck through purpose-built pointer-based Linked Lists, a dynamic Binary Search Tree, custom $O(n \log n)$ sorting, and a hyperlocal Breadth-First Search (BFS) store-category graph.

### 0.2 Strict Architectural Non-Negotiables (Full-Marks Guardrails)

1. **Layer 1 — Pure Textbook DSA Engine (`dsa/` directory):**
   - Python `3.11+` using explicit custom `Node` classes (`self.next`, `self.prev`, `self.left`, `self.right`, `self.adj_head`).
   - **STRICTLY FORBIDDEN inside `dsa/`:**
     - Built-in sorting: `list.sort()`, `sorted()`
     - Built-in search/heap/graph/queue helpers: `bisect`, `heapq`, `networkx`, `collections.deque`
     - Hash-table shortcuts: `dict` (`{}`) or `set` used anywhere inside `dsa/` as a substitute for Linked Lists, BST indexing, graph adjacency lists, or BFS visited tracking
     - Any UI, plotting, or dataframe libraries (`streamlit`, `pandas`, `plotly`, `altair`)
   - Every algorithm and data structure operation in `dsa/` must return **instrumented step metrics** (comparisons, pointer relinks, swaps, nodes traversed, BFS hops, and nanosecond timing) alongside domain results.
   - Enforced automatically via an AST static-analysis unit test (`tests/test_academic_purity.py`).

2. **Layer 2 — Stateful Web Application Layer (`app.py`, `services/`, `ui/`):**
   - Interactive **Streamlit** web application styled as a realistic hyperlocal deal-aggregator platform.
   - All live DSA instances (`StoreDirectory` of `ActiveStoreDeals` Singly Linked Lists, `BrowsingHistory` Doubly Linked List, `UrgentAlertTicker` Circular Linked List, `DealBST`, and `StoreNetworkGraph`) persist in `st.session_state` via `RadarEngine` (`services/radar_engine.py`).
   - Includes a global **"Code & Complexity Inspector"** live telemetry panel/drawer showing real-time operation counters, pointer states, and Big-O verification during live grading demos.

### 0.3 Core Domain Data Model (`Deal`)

Defined in `dsa/models.py` as a pure Python `@dataclass` (mutable `hours_until_expiry` for hourly time simulation, deterministic validation on initialization):

| Field | Type | Constraints & Role in DSA Engine |
| :--- | :--- | :--- |
| `deal_id` | `int` | Unique positive integer primary key; drives **Linear Search**, **Binary Search**, and **`DealBST`** ordering ($left < root < right$). |
| `item_name` | `str` | Human-readable product title (e.g., `"Artisan Sourdough Boule"`). |
| `store_name` | `str` | Owning outlet; links the deal to its store's **`ActiveStoreDeals` (SLL)** and **`StoreNetworkGraph`** vertex. |
| `category` | `str` | One of `Bakery`, `Dairy`, `Pharmacy`, `Produce`, `Ready-to-Eat`; connects outlets via category affinity in **`StoreNetworkGraph`**. |
| `original_price` | `float` | Pre-markdown retail price (`> 0.0`). |
| `discounted_price` | `float` | Clearance price (`0.0 < discounted_price <= original_price`); drives **Sort Criterion #3 (Lowest Price)**. |
| `discount_percent` | `float` | Computed/validated as `round((1 - discounted_price / original_price) * 100, 1)`; drives **Sort Criterion #1 (Highest Discount)**. |
| `hours_until_expiry` | `float` | Remaining shelf life in hours; drives **Sort Criterion #2 (Fewest Hours)**, **`<= 0` expiry pruning**, and **`<= 1.0` `UrgentAlertTicker` (CLL)** membership. |

> **Shared-Reference Synchronization Contract:** A single live `Deal` object reference is shared across its store's `ActiveStoreDeals` (SLL), `DealBST`, and (when `0 < hours_until_expiry <= 1.0`) `UrgentAlertTicker` (CLL). During **"Simulate 1 Hour Passing"**, `hours_until_expiry` is decremented **exactly once** during the SLL sweep; expired `deal_id`s (`<= 0`) are unlinked in-place from SLL ($O(1)$ pointer relink per removal), deleted by key from `DealBST`, and unlinked from `UrgentAlertTicker`, while deals newly entering `(0, 1.0]` are promoted into `UrgentAlertTicker`.

### 0.4 Master CLO Verification Matrix (Grading Rubric Map)

| CLO | Academic Requirement | Primary `dsa/` Implementation | Key Classes & Methods | Time / Space Complexity | Live UI Verification Surface |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **CLO1** | Data structure selection & justification (Linked Lists vs. Static Arrays for volatile deals) | `dsa/singly_linked_list.py`<br>`dsa/benchmarks.py` | `ActiveStoreDeals.prune_expired()` vs. `simulate_static_array_pruning()` | SLL Sweep: $O(n)$ time, $O(1)$ unlink, $0$ shifts<br>Array Shift: $O(k \cdot n)$ time, $O(n)$ shifts/delete | **Tab 4: Complexity & Benchmark Lab** (Theory callouts + Pointer Relinks vs. Array Shifts chart) |
| **CLO2** | Asymptotic & empirical complexity measurement across operations | `dsa/benchmarks.py`<br>`dsa/models.py` | `run_lookup_benchmarks()`<br>`run_pruning_benchmarks()`<br>`OperationMetrics` | Empirical $\mu\text{s}$ + exact comparison/shift counts across $N \in [25..5000]$ | **Tab 4: Complexity & Benchmark Lab** + **Sidebar/Drawer: Code & Complexity Inspector** |
| **CLO3 (Search)** | Linear Search & Binary Search by `deal_id` from scratch with step counters | `dsa/searching.py` | `linear_search_by_id()`<br>`binary_search_by_id()` | Linear: $O(n)$ time, $O(1)$ space<br>Binary: $O(\log n)$ search time, $O(1)$ space | **Tab 2: Deal ID Search Arena** (Side-by-side Linear vs. Binary vs. BST race) |
| **CLO3 (Sort)** | Two custom sorting algorithms from scratch across 3 deal criteria | `dsa/sorting.py` | `merge_sort_deals()`<br>`quick_sort_deals()` (Median-of-3 pivot) | Merge: $O(n \log n)$ all cases, $O(n)$ space<br>Quick: $O(n \log n)$ avg, $O(\log n)$ stack | **Tab 1: Live Clearance Feed** (Algorithm selector + 3 sort criteria + live comparison/swap badges) |
| **CLO4 (SLL)** | Singly Linked List for live store deals & shift-free expiry pruning | `dsa/singly_linked_list.py` | `SLLNode`, `ActiveStoreDeals`, `StoreBucketNode`, `StoreDirectory` | Head/Tail Insert: $O(1)$<br>In-place Expiry Prune Sweep: $O(n)$ | **Tab 1: Live Feed** + **Sidebar: Simulate 1 Hour Passing & Add Deal Form** |
| **CLO4 (DLL)** | Doubly Linked List for Deal Browsing History (`Back` / `Forward`) | `dsa/doubly_linked_list.py` | `DLLNode`, `BrowsingHistory.visit()`, `.go_back()`, `.go_forward()` | Visit / Back / Forward: **$O(1)$** pointer hops | **Persistent History Bar & Inspector Modal/Panel** (`⬅ Back` / `Forward ➡` buttons + DLL chain viewer) |
| **CLO4 (CLL)** | Circular Linked List for `< 1h` Urgent Flash Ticker | `dsa/circular_linked_list.py` | `CLLNode`, `UrgentAlertTicker.advance_ticker()`, `.sync_urgent_deals()` | Advance Cursor (`tail.next -> head`): **$O(1)$** | **Top Urgent Alert Ticker Banner** (`⏭ Next Urgent Deal` wrap-around control + ring visualizer) |
| **CLO5 (BST)** | Binary Search Tree keyed by `deal_id` (insert, search, 3-case delete, traversal) | `dsa/bst.py` | `BSTNode`, `DealBST.insert()`, `.search()`, `.delete()`, `.inorder_traversal()` | Avg Insert/Search/Delete: $O(\log n)$; Worst: $O(n)$; Traversal: $O(n)$ | **Tab 2: Search Arena & BST Explorer** (Live tree Graphviz diagram + path trace + in-order table) |
| **CLO5 (Graph)** | Adjacency-list Graph + BFS discovering nearby stores/malls/categories by hop count | `dsa/graph.py` | `EdgeNode`, `GraphVertex`, `FIFOQueue`, `StoreNetworkGraph.bfs_discover()` | BFS Traversal: **$O(V + E)$** time, $O(V)$ queue/visited arrays | **Tab 3: Nearby Store & Category Radar** (Hop-1 / Hop-2 / Hop-3 cards + network topology graph) |

---

## 1. System Architecture & Tech Stack

### 1.1 End-to-End Architecture & Data Flow

```mermaid
flowchart TD
    subgraph SeedLayer["Data & Seeding Layer (data/)"]
        SEED["seed_deals.py<br/>(24 Multi-Wave Deals, 8 Stores, 3 Malls, Graph Edges)"]
    end

    subgraph CoordinatorLayer["Stateful Bridge Layer (services/)"]
        ENGINE["RadarEngine (radar_engine.py)<br/>Persisted in st.session_state['radar_engine']"]
        LOG["Telemetry Log (list[OperationLogEntry])<br/>Tracks Every Operation's Exact Step Counts"]
    end

    subgraph PureDSALayer["Layer 1: 100% Pure From-Scratch DSA Engine (dsa/) — ZERO UI/Forbidden Imports"]
        MODELS["models.py<br/>Deal & Metrics Dataclasses"]
        SLL["singly_linked_list.py<br/>StoreDirectory & ActiveStoreDeals (SLL)"]
        DLL["doubly_linked_list.py<br/>BrowsingHistory (DLL)"]
        CLL["circular_linked_list.py<br/>UrgentAlertTicker (CLL, <= 1.0h)"]
        BST["bst.py<br/>DealBST (Keyed by deal_id)"]
        GRAPH["graph.py<br/>StoreNetworkGraph + Custom FIFOQueue BFS"]
        SORT["sorting.py<br/>Merge Sort & Quick Sort"]
        SEARCH["searching.py<br/>Linear Search & Binary Search"]
        BENCH["benchmarks.py<br/>Lookup & Array-vs-SLL Pruning Suite"]
    end

    subgraph UILayer["Layer 2: Streamlit Web Application (app.py & ui/)"]
        TICKER["Top Urgent Flash Banner (CLL Wrap-Around)"]
        SIDEBAR["Sidebar Controls: Simulate +1h | Add Deal | Reset Seed | Inspector Toggle"]
        HIST["Browsing History Bar: Inspect Deal | O(1) Back & Forward (DLL)"]
        T1["Tab 1: Live Clearance Feed (SLL + Merge/Quick Sort)"]
        T2["Tab 2: Deal ID Search & BST Explorer (Linear vs Binary vs BST)"]
        T3["Tab 3: Hyperlocal Store Radar (Graph + Hop-Grouped BFS)"]
        T4["Tab 4: CLO1/CLO2 Benchmark & Complexity Lab"]
        INSP["Live Code & Complexity Inspector Panel"]
    end

    SEED -->|"Initial Hydration / Reset"| ENGINE
    ENGINE --> SLL & DLL & CLL & BST & GRAPH
    SLL -.->|"Snapshot list[Deal]"| SORT & SEARCH
    ENGINE --> BENCH
    ENGINE --> LOG

    SIDEBAR -->|"Mutates Live Structures"| ENGINE
    T1 & T2 & T3 & T4 <-->|"Reads State & Triggers Algorithms"| ENGINE
    TICKER <--> CLL
    HIST <--> DLL
    LOG --> INSP
```

### 1.2 Lifecycle of Key User Workflows

1. **Cold Boot / Demo Reset:** `app.py` checks `st.session_state`. If uninitialized, `RadarEngine.from_seed_data()` instantiates empty `StoreDirectory` (SLLs), `DealBST`, `UrgentAlertTicker` (CLL), `BrowsingHistory` (DLL), and `StoreNetworkGraph`. It inserts all 24 pre-loaded deals across 8 neighborhood stores and wires 3 malls + 5 product categories into the Graph. Deals with `0 < hours_until_expiry <= 1.0` automatically populate `UrgentAlertTicker`.
2. **Browsing & Custom Sorting (CLO3 + CLO4):** `RadarEngine.get_sorted_deals(algorithm, criterion, store_filter, category_filter)` extracts a `list[Deal]` snapshot by traversing the per-store `ActiveStoreDeals` SLLs, passes that snapshot into `merge_sort_deals()` or `quick_sort_deals()`, records exact `comparisons` and `swaps_or_writes` into the telemetry log, and renders deal cards.
3. **Inspecting a Deal & Stepping Back/Forward (CLO4 DLL):** Clicking **"Inspect Deal"** calls `BrowsingHistory.visit(deal)` ($O(1)$ tail append, or $O(1)$ forward-history truncation if the user had stepped back). Clicking **⬅ Back** or **Forward ➡** moves `BrowsingHistory.current` via `current.prev` or `current.next` in **$O(1)$** with 1 pointer hop.
4. **"Simulate 1 Hour Passing" (CLO1 + CLO4 + CLO5):** Clicking the sidebar time-step button runs `RadarEngine.advance_time(1.0)`:
   - Sweeps every store's `ActiveStoreDeals` SLL in $O(n)$, decrementing `hours_until_expiry -= 1.0` and unlinking nodes where `hours_until_expiry <= 0` in $O(1)$ per expired node (zero array shifting).
   - Deletes each pruned `deal_id` from `DealBST` via 3-case BST deletion.
   - Updates `UrgentAlertTicker` (CLL): unlinks expired nodes and inserts surviving deals that crossed into `0 < hours_until_expiry <= 1.0`, maintaining `tail.next == head`.
   - Surfaces a live pruning toast/summary banner + telemetry log entry showing exact nodes traversed, pointer relinks, and BST deletions.
5. **Adding a Live Deal During Grading:** Submitting the sidebar **"Add New Deal"** form validates inputs, creates a `Deal`, inserts into the store's `ActiveStoreDeals` SLL ($O(1)$), inserts into `DealBST` ($O(\log n)$ avg), conditionally inserts into `UrgentAlertTicker` ($O(1)$ if `<= 1.0h`), ensures the store-category edge exists in `StoreNetworkGraph`, and logs every operation counter.

### 1.3 Recommended Tech Stack & Dependencies

| Layer | Technology | Version | Why Chosen for This University / Hackathon MVP |
| :--- | :--- | :--- | :--- |
| **Language** | **Python** | `3.11+` | Native `Self` / union type hints, `@dataclass(slots=True)`, `time.perf_counter_ns()` high-resolution timing, textbook readability for `dsa/` grading. |
| **Web UI Framework** | **Streamlit** | `>=1.38.0` | Rapid multi-tab dashboard, native `st.session_state` RAM persistence for live pointer structures, zero frontend build step, crisp interactive forms & metrics. |
| **Charts & Benchmarks** | **Altair** + **Pandas** *(UI layer only!)* | `altair>=5.3.0`, `pandas>=2.2.0` | Bundled cleanly with Streamlit; renders publication-grade complexity scaling curves and grouped bar charts in `ui/tab_benchmarks.py` without touching `dsa/`. |
| **Tree & Graph Rendering** | **`st.graphviz_chart` ( pure DOT strings)** *(UI layer only!)* | Built into Streamlit *(with pure-HTML/ASCII fallback)* | Generates live visual node-and-pointer diagrams of `DealBST`, `StoreNetworkGraph` BFS hop rings, and Linked List chains from pure DOT strings—if system Graphviz binary isn't installed on a demo laptop, gracefully falls back to a styled HTML/SVG tree & chain renderer! |
| **Testing & AST Audit** | **Pytest** | `>=8.2.0` | Fast unit testing for every CLO edge case + Python `ast` static check guaranteeing zero forbidden built-ins inside `dsa/`. |
| **External APIs / DB** | **None (Zero External Keys)** | N/A | **100% offline-deterministic.** Live classroom demos frequently suffer from Wi-Fi walls or expired API keys; keeping live pointer structures in RAM (`st.session_state`) hydrated from `data/seed_deals.py` guarantees instant startup and authentic in-memory pointer manipulation. |

---

## 2. Complete File-by-File Project Structure

### 2.1 Repository Directory Tree

```text
DSA_EXPIRYRADAR/
├── PLAN.md                          # This master architectural & execution blueprint
├── README.md                        # Setup guide, architecture overview, and CLO1-CLO5 grading guide
├── requirements.txt                 # Minimal pinned dependencies (streamlit, pandas, altair, pytest)
├── app.py                           # Streamlit entry point: page config, global ticker, sidebar, tabs, inspector
│
├── dsa/                             # LAYER 1: 100% PURE FROM-SCRATCH PYTHON (ZERO UI / FORBIDDEN IMPORTS)
│   ├── __init__.py                  # Clean public exports of pure DSA classes and algorithms
│   ├── models.py                    # Deal dataclass + instrumented result/metric dataclasses
│   ├── singly_linked_list.py        # CLO4: SLLNode, ActiveStoreDeals, StoreBucketNode, StoreDirectory
│   ├── doubly_linked_list.py        # CLO4: DLLNode, BrowsingHistory (O(1) Back/Forward + branch truncation)
│   ├── circular_linked_list.py      # CLO4: CLLNode, UrgentAlertTicker (<= 1h ring, tail.next == head)
│   ├── bst.py                       # CLO5: BSTNode, DealBST (insert, search, 3-case delete, traversals)
│   ├── graph.py                     # CLO5: EdgeNode, GraphVertex, FIFOQueue, StoreNetworkGraph + BFS
│   ├── searching.py                 # CLO3: linear_search_by_id & binary_search_by_id with step traces
│   ├── sorting.py                   # CLO3: merge_sort_deals & quick_sort_deals across 3 sort criteria
│   └── benchmarks.py                # CLO1 & CLO2: Lookup & Expiry-Pruning (SLL vs Array Shift) benchmarks
│
├── data/                            # DETERMINISTIC HYPERLOCAL SEED DATASET
│   ├── __init__.py
│   └── seed_deals.py                # 24 realistic deals across 8 stores, 3 malls, 5 categories + graph topology
│
├── services/                        # STATEFUL APPLICATION COORDINATOR (BRIDGE BETWEEN UI & PURE DSA)
│   ├── __init__.py
│   └── radar_engine.py              # RadarEngine: orchestrates synchronized mutations & telemetry log
│
├── ui/                              # LAYER 2: MODULAR STREAMLIT UI COMPONENTS & VISUALIZERS
│   ├── __init__.py
│   ├── styles.py                    # Custom CSS badges, urgent flash ticker styling, metric cards
│   ├── components.py                # Shared widgets: Urgent Ticker Banner, History Bar, Deal Card, Sidebar
│   ├── visualizers.py               # DOT/HTML visual renderers for SLL/DLL/CLL chains, BST, and Graph
│   ├── inspector.py                 # "Code & Complexity Inspector" live telemetry drawer & source viewer
│   ├── tab_feed.py                  # Tab 1: Live Clearance Feed (Filtering, Merge/Quick Sort, Deal Cards)
│   ├── tab_search_bst.py            # Tab 2: Deal ID Search Arena (Linear vs Binary vs BST) & BST Explorer
│   ├── tab_network_bfs.py           # Tab 3: Hyperlocal Store & Category Radar (Graph + Hop-Grouped BFS)
│   └── tab_benchmarks.py            # Tab 4: CLO1 & CLO2 Empirical Complexity & Array-Shift Benchmark Lab
│
└── tests/                           # AUTOMATED VERIFICATION & ACADEMIC PURITY SUITE
    ├── __init__.py
    ├── test_academic_purity.py      # AST static analyzer banning .sort, sorted, bisect, heapq, dict, etc. in dsa/
    ├── test_linked_lists.py         # Unit tests for SLL, DLL, and CLL invariants & edge cases
    ├── test_searching_sorting.py    # Unit tests for Linear/Binary search & Merge/Quick sort across criteria
    ├── test_bst_and_graph.py        # Unit tests for 3-case BST deletion, traversals, and BFS hop accuracy
    └── test_engine_integration.py   # End-to-end tests for RadarEngine (+1h simulation, add deal, benchmarks)
```

---

### 2.2 Detailed File-by-File Specification

#### Root Files

1. **`requirements.txt`**
   - **Purpose:** Declares reproducible runtime and testing dependencies.
   - **Contents:** `streamlit>=1.38.0`, `pandas>=2.2.0`, `altair>=5.3.0`, `pytest>=8.2.0`.
   - **Connections:** Installed into `.venv` before running `pytest` or `streamlit run app.py`.

2. **`README.md`**
   - **Purpose:** Academic & developer documentation for the grading professor and team.
   - **Contents:** 1-command quickstart, two-layer architecture diagram, explicit **CLO1–CLO5 Grading Walkthrough Script** (exact buttons to click during a 5-minute live defense), and command to run `pytest`.
   - **Connections:** References `app.py`, `dsa/*`, and `tests/*`.

3. **`app.py`**
   - **Purpose:** Main Streamlit entry point assembling page layout, session hydration, persistent banners, sidebar controls, main navigation tabs, and the live complexity inspector.
   - **Key Functions:** `init_session_state()`, `main()`.
   - **Connections:** Imports `RadarEngine` from `services/radar_engine.py` and UI renderers from `ui/*`. Never manipulates `Node` pointers directly—delegates all mutations to `RadarEngine`.

---

#### Layer 1: Pure DSA Engine (`dsa/`) — *Zero External/UI/Forbidden Dependencies*

4. **`dsa/__init__.py`**
   - **Purpose:** Exposes clean public symbols from `dsa/` modules for `services/` and `tests/`.
   - **Connections:** Re-exports classes/functions from `models`, `singly_linked_list`, `doubly_linked_list`, `circular_linked_list`, `bst`, `graph`, `searching`, `sorting`, `benchmarks`.

5. **`dsa/models.py`**
   - **Purpose:** Defines the core `Deal` class and immutable/structured telemetry return types used across all algorithms.
   - **Key Classes:**
     - `Deal`: Fields `deal_id`, `item_name`, `store_name`, `category`, `original_price`, `discounted_price`, `discount_percent`, `hours_until_expiry`, plus helper properties `is_expired` (`hours_until_expiry <= 0`) and `is_urgent` (`0 < hours_until_expiry <= 1.0`). `__post_init__` validates positive prices and auto-computes `discount_percent` if `0.0` is passed.
     - `SearchResult`: `found_deal: Deal | None`, `algorithm: str`, `comparisons: int`, `prep_comparisons: int`, `elapsed_ns: int`, `visited_ids: list[int]`.
     - `SortResult`: `sorted_deals: list[Deal]`, `algorithm: str`, `criterion: str`, `comparisons: int`, `swaps_or_writes: int`, `recursive_calls: int`, `elapsed_ns: int`.
     - `StorePruneStat` & `PruningReport`: `pruned_deals: list[Deal]`, `nodes_traversed: int`, `pointer_relinks: int`, `bst_deletions: int`, `bst_comparisons: int`, `newly_urgent_count: int`, `elapsed_ns: int`.
     - `BFSDiscoveredNode`, `BFSHopGroup`, `BFSDiscoveryResult`: `origin_name: str`, `hop_groups: list[BFSHopGroup]`, `vertices_visited: int`, `edges_explored: int`, `max_hop_reached: int`, `elapsed_ns: int`.
     - `LookupBenchmarkPoint`, `PruningBenchmarkPoint`: Structured benchmark rows for CLO1/CLO2.
   - **Connections:** Imported by every module in `dsa/`, `data/`, `services/`, and `ui/`. Imports only standard library `dataclasses`.

6. **`dsa/singly_linked_list.py` (CLO1 & CLO4)**
   - **Purpose:** Implements explicit pointer-based Singly Linked Lists for volatile store clearance inventory and a `StoreDirectory` list organizing per-store SLLs without Python `dict`s.
   - **Key Classes & Methods:**
     - `SLLNode`: `self.deal: Deal`, `self.next: SLLNode | None`.
     - `ActiveStoreDeals`:
       - `self.head`, `self.tail`, `self.size`.
       - `insert_head(deal)` — $O(1)$ flash insertion at head (`pointer_relinks = 1` or `2`).
       - `insert_tail(deal)` — $O(1)$ insertion via `self.tail`.
       - `delete_by_id(deal_id) -> tuple[Deal | None, int, int]` — Returns `(removed_deal, nodes_traversed, pointer_relinks)`.
       - `decrement_and_prune_expired(hours: float) -> tuple[list[Deal], int, int]` — Single $O(n)$ sweep decrementing `deal.hours_until_expiry = round(deal.hours_until_expiry - hours, 2)` and unlinking any node with `hours_until_expiry <= 0` in-place ($O(1)$ pointer update, correctly updating `self.head` and `self.tail` when boundary nodes expire).
       - `prune_currently_expired() -> tuple[list[Deal], int, int]` — Unlinks nodes already `<= 0` without decrementing (used in isolated pruning benchmarks).
       - `to_list() -> list[Deal]` — $O(n)$ traversal returning a snapshot list.
     - `StoreBucketNode` (`store_name`, `deals: ActiveStoreDeals`, `next`) & `StoreDirectory`: Manages all stores' `ActiveStoreDeals` instances via a linked list (`get_or_create_store(store_name)`, `iter_stores()`, `collect_all_active_deals()`, `decrement_and_prune_all(hours)`).
   - **Connections:** Depends only on `dsa/models.py` and `time`. Consumed by `services/radar_engine.py` and `dsa/benchmarks.py`.

7. **`dsa/doubly_linked_list.py` (CLO4)**
   - **Purpose:** Implements a cursor-tracked Doubly Linked List powering browser-grade $O(1)$ **Back** and **Forward** deal inspection history.
   - **Key Classes & Methods:**
     - `DLLNode`: `self.deal: Deal`, `self.prev: DLLNode | None`, `self.next: DLLNode | None`.
     - `BrowsingHistory`:
       - `self.head`, `self.tail`, `self.current`, `self.size`, `self.max_capacity` (optional cap e.g. 50, evicting `head` in $O(1)$).
       - `visit(deal: Deal) -> tuple[int, int]` — If `current` already holds `deal.deal_id`, no-op; if `current` is mid-list (`current is not tail`), severs forward branch (`current.next.prev = None`, `current.next = new_node`) before linking `new_node` as `tail` in $O(1)$ pointer operations! Returns `(pointer_updates, truncated_forward_nodes)`.
       - `can_go_back() -> bool` / `can_go_forward() -> bool` — $O(1)$ null checks on `current.prev` and `current.next`.
       - `go_back() -> tuple[Deal | None, int]` — Moves `self.current = self.current.prev` in **$O(1)$** (`1` pointer hop).
       - `go_forward() -> tuple[Deal | None, int]` — Moves `self.current = self.current.next` in **$O(1)$** (`1` pointer hop).
       - `to_annotated_list() -> list[tuple[Deal, bool]]` — Returns `(deal, is_current_cursor)` sequence for the visual DLL chain inspector.
   - **Connections:** Depends only on `dsa/models.py`. Consumed by `services/radar_engine.py` and `ui/components.py`.

8. **`dsa/circular_linked_list.py` (CLO4)**
   - **Purpose:** Implements a true Circular Linked List (`self.tail.next is self.head`) holding urgent clearance deals (`0 < hours_until_expiry <= 1.0`) for an endlessly looping top alert banner.
   - **Key Classes & Methods:**
     - `CLLNode`: `self.deal: Deal`, `self.next: CLLNode | None`.
     - `UrgentAlertTicker`:
       - `self.head`, `self.tail`, `self.current`, `self.size`.
       - `insert_urgent(deal: Deal) -> int` — Inserts into ring if `deal.is_urgent` and `deal_id` not already in ring; enforces `self.tail.next = self.head` (for size 1: `node.next = node`). Returns pointer relinks count.
       - `advance_ticker() -> tuple[Deal | None, bool]` — Executes `self.current = self.current.next` in **$O(1)$**; returns `(current_deal, wrapped_around_to_head)`.
       - `remove_by_id(deal_id: int) -> tuple[bool, int]` — Handles empty, single-node (`head = tail = current = None`), head removal (`tail.next = new_head`), tail removal, and cursor recovery (`if current == removed: current = removed.next`).
       - `sync_with_live_deals(active_deals: list[Deal]) -> tuple[int, int]` — Prunes nodes no longer `(0, 1.0]` and inserts newly urgent deals, returning `(added_count, removed_count)`.
       - `to_ring_list() -> list[tuple[Deal, bool]]` — Traverses exactly `self.size` steps from `head` without infinite looping; flags `is_current` node.
       - `verify_circular_invariant() -> bool` — Returns `True` iff `(size == 0 and head is None)` or `(tail.next is head)`.
   - **Connections:** Depends only on `dsa/models.py`. Consumed by `services/radar_engine.py` and `ui/components.py`.

9. **`dsa/bst.py` (CLO5)**
   - **Purpose:** Implements an explicit Binary Search Tree keyed by `deal_id` supporting dynamic $O(\log n)$ average-case lookup, insertion, 3-case deletion, and tree traversals without re-sorting arrays.
   - **Key Classes & Methods:**
     - `BSTNode`: `self.deal: Deal`, `self.left: BSTNode | None`, `self.right: BSTNode | None`.
     - `DealBST`:
       - `self.root: BSTNode | None`, `self.size: int`.
       - `insert(deal: Deal) -> int` — Iterative/recursive BST insertion by `deal.deal_id` (updates `deal` if duplicate key); returns `comparisons`.
       - `search(deal_id: int) -> SearchResult` — Traverses left/right comparing `deal_id`; records exact `comparisons`, `visited_ids` path trace, and `elapsed_ns`.
       - `delete(deal_id: int) -> tuple[bool, int]` — Full textbook 3-case BST deletion:
         1. Leaf node (`left is None and right is None`)
         2. Single child (`left is None` or `right is None`)
         3. Two children (replaces node payload with `_find_min(node.right)` in-order successor and deletes successor from right subtree). Returns `(deleted_flag, comparisons)`.
       - `inorder_traversal() -> list[Deal]` — $O(n)$ left-root-right traversal yielding deals naturally ordered by `deal_id` ascending!
       - `height() -> int` — Computes tree height for balance inspection in the UI.
       - `iter_edges() -> list[tuple[int, int, str]]` — Exports `(parent_id, child_id, "L"|"R")` tuples so `ui/visualizers.py` can render the live BST diagram without touching `BSTNode` internals.
   - **Connections:** Depends only on `dsa/models.py` and `time`. Consumed by `services/radar_engine.py` and `dsa/benchmarks.py`.

10. **`dsa/graph.py` (CLO5)**
    - **Purpose:** Implements a custom Adjacency-List Graph and custom pointer-based `FIFOQueue` to run textbook Breadth-First Search ($O(V + E)$) across nearby stores, malls, and clearance categories.
    - **Key Classes & Methods:**
      - `EdgeNode`: `self.target_idx: int`, `self.edge_type: str` (`"WALKING"` or `"CATEGORY"`), `self.label: str` (e.g., `"350m walk"` or `"Stocks Bakery"`), `self.next: EdgeNode | None`.
      - `GraphVertex`: `self.vertex_id: int`, `self.name: str`, `self.vertex_type: str` (`"STORE"`, `"MALL"`, `"CATEGORY"`), `self.zone: str`, `self.adj_head: EdgeNode | None`.
      - `QueueNode` & `FIFOQueue`: Explicit linked queue (`enqueue` at `tail` in $O(1)$, `dequeue` at `head` in $O(1)$) — zero `collections.deque` or $O(V)$ `list.pop(0)`.
      - `StoreNetworkGraph`:
        - `self.vertices: list[GraphVertex]`, `self.edge_count: int`.
        - `add_vertex(name, vertex_type, zone="") -> int` — Idempotent by `(name, vertex_type)` via linear vertex scan; returns `vertex_id`.
        - `add_undirected_edge(name_a, name_b, edge_type, label="") -> bool` — Prepends `EdgeNode` to both `adj_head` lists (avoids duplicate parallel edges).
        - `bfs_discover(origin_name: str, max_hops: int = 4, include_category_bridges: bool = True, category_filter: str | None = None) -> BFSDiscoveryResult` — Runs textbook BFS using `visited = [False] * V`, `hop_dist = [-1] * V`, `parent_idx = [-1] * V`, `edge_via = [""] * V`. Reconstructs shortest-hop paths (e.g., `GreenLeaf Supermarket -> Downtown Galleria -> Golden Crust Bakery`) and groups discovered outlets/hubs into `Hop 1`, `Hop 2`, `Hop 3+` buckets with exact `vertices_visited` and `edges_explored` metrics.
        - `get_all_edges() -> list[tuple[str, str, str, str]]` — Exports undirected edges for network visualization in `ui/visualizers.py`.
    - **Connections:** Depends only on `dsa/models.py` and `time`. Consumed by `services/radar_engine.py`.

11. **`dsa/searching.py` (CLO3)**
    - **Purpose:** Implements from-scratch **Linear Search** and **Binary Search** by `deal_id` with exact comparison counters and visited-ID step traces.
    - **Key Functions:**
      - `linear_search_by_id(deals: list[Deal], target_id: int) -> SearchResult` — Scans index `0..n-1`, counting every equality check (`comparisons`) and recording `visited_ids`. $O(n)$ time, $O(1)$ auxiliary space.
      - `binary_search_by_id(deals: list[Deal], target_id: int, is_presorted: bool = False) -> SearchResult` — If `not is_presorted`, sorts a snapshot by `deal_id` using `merge_sort_deals(..., criterion="deal_id")` (recording `prep_comparisons` separately!). Then runs iterative `low` / `mid` / `high` binary search counting search `comparisons` (1 equality + 1 `<` check, or clean 3-way comparison model clearly documented) and `visited_ids` (`mid` sequence). $O(\log n)$ search time, $O(1)$ search space.
    - **Connections:** Depends on `dsa/models.py`, `dsa/sorting.py`, and `time`.

12. **`dsa/sorting.py` (CLO3)**
    - **Purpose:** Implements **Merge Sort** and **Quick Sort** completely from scratch across all 3 required clearance-deal ranking criteria (plus internal `deal_id` ascending for Binary Search snapshot prep).
    - **Supported Criteria (`criterion` parameter):**
      1. `"discount_percent"` — Highest discount first (descending), tie-broken by `hours_until_expiry` asc, then `deal_id` asc.
      2. `"hours_until_expiry"` — Fewest hours remaining first (ascending), tie-broken by `discount_percent` desc, then `deal_id` asc.
      3. `"discounted_price"` — Lowest clearance price first (ascending), tie-broken by `discount_percent` desc, then `deal_id` asc.
      4. `"deal_id"` — Ascending integer `deal_id` (used to prepare Binary Search snapshots without Python's `sorted()`).
    - **Key Functions:**
      - `comes_before(a: Deal, b: Deal, criterion: str) -> bool` — Pure comparator helper invoked by both algorithms so comparison counts are 100% apples-to-apples!
      - `merge_sort_deals(deals: list[Deal], criterion: str) -> SortResult` — Recursive top-down divide-and-conquer with explicit `_merge(left, right)` step; counts `comparisons`, `swaps_or_writes` (auxiliary array writes), and `recursive_calls`. Stable $O(n \log n)$ time, $O(n)$ space.
      - `quick_sort_deals(deals: list[Deal], criterion: str) -> SortResult` — In-place Lomuto/Hoare partitioning on a shallow-copied list using **Median-of-Three pivot selection** (`low`, `mid`, `high`) to prevent $O(n^2)$ stack overflow on pre-sorted feeds; counts `comparisons`, `swaps_or_writes` (in-place swaps), and `recursive_calls`. $O(n \log n)$ average time, $O(\log n)$ auxiliary stack space.
    - **Connections:** Depends only on `dsa/models.py` and `time`.

13. **`dsa/benchmarks.py` (CLO1 & CLO2)**
    - **Purpose:** Empirical complexity laboratory measuring step counts and wall-clock execution time across dataset scales without polluting live session deals.
    - **Key Functions:**
      - `generate_synthetic_deals(n: int, expired_ratio: float = 0.25, seed: int = 42) -> list[Deal]` — Deterministic synthetic deal generator (shuffled IDs so BST isn't degenerate, controlled `expired_ratio` for pruning tests).
      - `simulate_static_array_pruning(deals_array: list[Deal | None]) -> tuple[int, int, int]` — **Authentic Static-Array Deletion Simulation:** Iterates through a fixed-buffer array; whenever `hours_until_expiry <= 0`, explicitly executes the inner shift loop `for j in range(i, logical_len - 1): arr[j] = arr[j + 1]` and increments `element_shifts += 1` per shifted slot! Returns `(pruned_count, comparisons, element_shifts, elapsed_ns)`.
      - `run_lookup_benchmarks(sizes: list[int] = [25, 100, 500, 1000, 2500], trials_per_size: int = 20) -> list[LookupBenchmarkPoint]` — Benchmarks **Linear Search** vs. **Binary Search (on sorted snapshot)** vs. **Binary Search (including re-sort cost)** vs. **`DealBST.search()`** across hit & miss queries, averaging comparisons and $\mu\text{s}$ latency.
      - `run_pruning_benchmarks(sizes: list[int] = [100, 300, 600, 1200, 2000], expired_ratio: float = 0.30) -> list[PruningBenchmarkPoint]` — Benchmarks **`ActiveStoreDeals.prune_currently_expired()`** (SLL pointer unlinking) vs. **`simulate_static_array_pruning()`** (contiguous array element shifting), proving $O(n)$ vs. $O(k \cdot n)$ empirically!
    - **Connections:** Imports `dsa/models.py`, `dsa/singly_linked_list.py`, `dsa/bst.py`, `dsa/searching.py`, plus standard `random` and `time`.

---

#### Seed Data & Service Bridge (`data/` & `services/`)

14. **`data/seed_deals.py`**
    - **Purpose:** Provides a rich, deterministic neighborhood dataset designed specifically to showcase every DSA behavior during a live grading demo.
    - **Dataset Composition:**
      - **8 Stores** across **3 Neighborhood Malls / Hubs** (*Al Noor Galleria*, *Metro Walk Plaza*, *Creekside Commons* — or clean neighborhood equivalents):
        - Supermarkets (3): *GreenLeaf Supermarket*, *FreshMart Express*, *Harvest Grocers*
        - Bakeries (3): *Golden Crust Bakery*, *Sunrise Boulangerie*, *Artisan Loaf Co.*
        - Pharmacies (2): *CarePlus Pharmacy*, *MediQuick Pharmacy*
      - **5 Clearance Categories:** `Bakery`, `Dairy`, `Pharmacy`, `Produce`, `Ready-to-Eat`.
      - **24 Pre-loaded `Deal` records** with non-sequential `deal_id`s (e.g., `104..198` ordered to build a balanced 5-level `DealBST` out of the box!) and **4 deliberate expiry waves**:
        - *Wave A (`0.3h – 0.9h`, 6 deals):* Immediately active inside `UrgentAlertTicker` (CLL) on app launch; will **expire & auto-prune** on the very first click of **"Simulate 1 Hour Passing"**!
        - *Wave B (`1.2h – 1.9h`, 6 deals):* Drop into `(0, 1.0]` on the first `+1h` click, **dynamically repopulating the Circular Ticker**!
        - *Wave C (`2.2h – 3.0h`, 6 deals):* Promote & prune on clicks 2 and 3.
        - *Wave D (`3.5h – 7.5h`, 6 deals):* Stable multi-hour deals keeping the feed populated through multiple demo clicks.
      - **16+ Walking & Category Graph Edges** connecting stores to malls, adjacent stores to stores, and stores to their active clearance categories.
    - **Key Functions:** `get_seed_deals() -> list[Deal]`, `get_seed_network_spec() -> tuple[list[tuple[str, str, str]], list[tuple[str, str, str, str]]]`.
    - **Connections:** Imports `Deal` from `dsa/models.py`; consumed by `services/radar_engine.py`.

15. **`services/radar_engine.py`**
    - **Purpose:** Stateful facade/coordinator holding all live DSA instances (`store_directory`, `deal_bst`, `urgent_ticker`, `browsing_history`, `network_graph`, `simulated_hours_elapsed`, `next_auto_deal_id`, and `telemetry_log`).
    - **Key Methods:**
      - `RadarEngine.create_seeded() -> RadarEngine` / `reset_to_seed()`
      - `add_new_deal(...) -> tuple[Deal, str]` — Synchronized insert across SLL, BST, CLL (if `<= 1.0h`), and Graph category edge; appends telemetry entry.
      - `advance_time_by_hours(hours: float = 1.0) -> PruningReport` — Executes coordinated SLL sweep $\rightarrow$ BST deletions $\rightarrow$ CLL sync; records pruning report & telemetry entry.
      - `get_feed_deals(sort_algo: str, criterion: str, store_filter: str, category_filter: str) -> SortResult`
      - `compare_all_searches(deal_id: int) -> dict[str, SearchResult]` *(Note: `dict` is allowed here in `services/`, outside `dsa/`!)* — Runs Linear Search, Binary Search, and `DealBST.search` on the exact same `deal_id` for instant 3-way comparison.
      - `inspect_deal(deal: Deal)` / `navigate_history_back()` / `navigate_history_forward()`
      - `step_urgent_ticker()`
      - `discover_nearby_outlets(origin_name, max_hops, include_category_bridges, category_filter) -> BFSDiscoveryResult`
    - **Connections:** Imports `dsa/*` and `data/seed_deals.py`; stored in `st.session_state["engine"]` by `app.py`.

---

#### Layer 2: Streamlit Web Application UI (`ui/`)

16. **`ui/styles.py`**
    - **Purpose:** Injects clean, modern CSS styling (urgent red/amber/emerald expiry pills, store category tags, ticker banner glow, compact metric strips, readable dark/light-compatible cards).
    - **Key Function:** `apply_custom_styles()`.

17. **`ui/components.py`**
    - **Purpose:** Renders persistent global UI chrome visible across tabs.
    - **Key Functions:**
      - `render_urgent_ticker_banner(engine)` — Top banner powered by `UrgentAlertTicker` (CLL): shows current `< 1h` flash deal, countdown badge, ring position (`Node k of m — tail.next ↻ head`), **"⏭ Next Urgent Deal"** ($O(1)$ `advance_ticker()`), and **"🔍 Inspect"** button.
      - `render_browsing_history_bar(engine)` — Compact browser-like toolbar powered by `BrowsingHistory` (DLL): **⬅ Back ($O(1)$)**, **Forward ($O(1)$) ➡**, currently inspected deal summary drawer, and collapsible live `prev <-> current <-> next` chain strip.
      - `render_sidebar_controls(engine)` — Houses:
        1. **⏱ Simulate 1 Hour Passing (`-1.0h`)** primary action button + last pruning summary card
        2. **➕ Add Live Clearance Deal** expandable form (`item_name`, `store_name`, `category`, `original_price`, `discounted_price`, `hours_until_expiry`)
        3. **🔬 Code & Complexity Inspector** visibility toggle
        4. **🔄 Reset Demo Dataset** button + live global structural counters (`Active Deals`, `Urgent CLL Size`, `BST Height`, `DLL History Size`, `Simulated Clock`).
      - `render_deal_card(deal, engine, key_prefix)` — Retail clearance card with % OFF ribbon, original strikethrough price, clearance price, expiry urgency badge, store/category chips, and **"Inspect Deal (Push to DLL)"** action.

18. **`ui/visualizers.py`**
    - **Purpose:** Converts pure DSA structural snapshots into Graphviz DOT diagrams and styled HTML pointer chains for live visual proof during grading.
    - **Key Functions:**
      - `render_bst_diagram(bst: DealBST, highlight_ids: list[int] | None)` — Graphviz DOT tree showing `deal_id`, discount, and highlighted search traversal path (with clean indented ASCII/HTML tree fallback if Graphviz OS binary is absent).
      - `render_graph_diagram(graph: StoreNetworkGraph, bfs_result: BFSDiscoveryResult | None)` — Color-coded node-link diagram distinguishing Malls, Stores, and Categories + BFS hop rings.
      - `render_linked_list_chain(nodes_info, variant: Literal["SLL", "DLL", "CLL"])` — Visualizes explicit `HEAD`, `->`, `<->`, `NULL`, and `↻ HEAD` pointer topology!

19. **`ui/inspector.py`**
    - **Purpose:** Powers the **"Code & Complexity Inspector"** live grading panel/tab.
    - **Key Functions:**
      - `render_complexity_inspector(engine)` — Displays:
        1. **Live Telemetry Feed:** Most recent operations executed by the user with exact `comparisons`, `pointer_relinks`, `swaps`, `bfs_hops`, `elapsed_us`, and theoretical Big-O badge.
        2. **Live Memory & Pointer State Snapshot:** Expanders inspecting raw `ActiveStoreDeals` SLL chains per store, `BrowsingHistory` DLL pointers, and `UrgentAlertTicker` CLL circularity check (`tail.next is head == True`).
        3. **DSA Source Code Peek:** Uses `pathlib.Path("dsa/...").read_text()` + `st.code(..., language="python")` so during the live presentation, the student can display the actual pure Python `Node` code from `dsa/` right inside the app without switching windows!

20. **`ui/tab_feed.py`**
    - **Purpose:** **Tab 1 — Live Clearance Feed (CLO3 Sorting + CLO4 SLL).**
    - **Features:** Store & category filters, Algorithm radio toggle (**Merge Sort** vs. **Quick Sort**), Sort Criterion selector (**Highest Discount %**, **Fewest Hours Until Expiry**, **Lowest Discounted Price**), live sort-execution telemetry banner (`comparisons`, `swaps/writes`, `recursive_calls`, $\mu\text{s}$), and responsive 3-column grid of `render_deal_card`s + per-store SLL pointer chain expander.

21. **`ui/tab_search_bst.py`**
    - **Purpose:** **Tab 2 — Deal ID Search Arena & BST Explorer (CLO3 Searching + CLO5 BST).**
    - **Features:** Quick-pick chips for existing/missing `deal_id`s + numeric input; executes **Linear Search**, **Binary Search**, and **`DealBST.search()`** simultaneously on live deals; displays 3 side-by-side comparison cards (`Comparisons`, `Prep Sort Cost`, `Visited Path`, `Time`), interactive live `DealBST` visual diagram highlighting the visited search path, and `DealBST.inorder_traversal()` sorted table.

22. **`ui/tab_network_bfs.py`**
    - **Purpose:** **Tab 3 — Hyperlocal Store & Category Radar (CLO5 Graph + BFS).**
    - **Features:** Select starting **Store** or **Mall**, max hop slider (`1–4`), toggle `"Include Category Affinity Bridges"`, and optional target Category filter. Runs `StoreNetworkGraph.bfs_discover()` and renders hop-grouped sections (**1 Hop Away**, **2 Hops Away**, **3+ Hops Away**), shortest-path breadcrumbs, live active clearance deal counts at each discovered outlet, BFS telemetry (`Vertices Visited`, `Edges Explored`), and network topology graph.

23. **`ui/tab_benchmarks.py`**
    - **Purpose:** **Tab 4 — Complexity Justification & Benchmark Lab (CLO1 & CLO2).**
    - **Features:**
      1. Concise academic justification card comparing Static Contiguous Arrays vs. Dynamic Linked Lists for volatile hourly markdowns.
      2. Interactive **"Run Live Empirical Benchmarks"** controls (dataset scale slider + expiry ratio slider).
      3. **Chart & Table 1 (Lookup Scaling):** Linear Search $O(n)$ vs. Binary Search $O(\log n)$ vs. `DealBST` $O(\log n)$ step counts and $\mu\text{s}$ latency across $N$.
      4. **Chart & Table 2 (Volatile Expiry Pruning):** `ActiveStoreDeals` SLL In-Place Pruning (`0` element shifts, $O(n)$) vs. Simulated Static Array Shifting ($O(k \cdot n)$ element shifts and execution time spike).

---

#### Automated Test & Purity Suite (`tests/`)

24. **`tests/test_academic_purity.py`**
    - **Purpose:** Parses every `.py` file inside `dsa/` using Python's built-in `ast` module and fails `pytest` if ANY forbidden construct appears:
      - Forbidden imports: `streamlit`, `bisect`, `heapq`, `networkx`, `collections`, `pandas`, `altair`, `plotly`, `numpy`.
      - Forbidden calls/attributes: `sorted(...)`, `.sort(...)`, `dict(...)`, `set(...)`.
      - Forbidden AST nodes: `ast.Dict`, `ast.DictComp`, `ast.Set`, `ast.SetComp`.
    - **Value:** Mathematically guarantees 100% rubric compliance inside `dsa/`.

25. **`tests/test_linked_lists.py`** — Tests SLL head/tail/middle insertion & multi-consecutive expiry pruning (including all-expired list and head/tail expiry), DLL `visit`/`go_back`/`go_forward`/mid-history forward truncation, and CLL 0-node/1-node/multi-node wrap-around & circular invariant `tail.next is head`.
26. **`tests/test_searching_sorting.py`** — Tests Linear & Binary search hits/misses/boundaries + Merge Sort & Quick Sort exact ordering equivalence across all 3 criteria, duplicates, empty/single-element inputs, and pre-sorted inputs.
27. **`tests/test_bst_and_graph.py`** — Tests BST insert, search comparison counts, all 3 deletion cases (leaf, 1-child, 2-children root deletion), in-order sorted invariant, custom `FIFOQueue`, and `StoreNetworkGraph` BFS hop distances & path reconstruction.
28. **`tests/test_engine_integration.py`** — Tests `RadarEngine` full lifecycle: seed load, multi-wave `+1.0h` expiry simulation, synchronized SLL/BST/CLL counts, adding a `< 1.0h` deal live, and benchmark runner outputs.

---

## 3. Step-by-Step Build Order (Phased Execution Roadmap)

Development is structured into **4 sequential phases** engineered to verify pure DSA correctness first, get an end-to-end interactive Streamlit "happy path" running early in Phase 3, and layer deep grading visualizations in Phase 4.

### Phase 1: Foundation, Domain Schema, Seed Dataset & Singly Linked List (Must-Have MVP)
1. Initialize `requirements.txt` and package directories (`dsa/`, `data/`, `services/`, `ui/`, `tests/`).
2. Implement `dsa/models.py` (`Deal` validation, `discount_percent` calculation, and all instrumented result dataclasses).
3. Implement `dsa/singly_linked_list.py` (`SLLNode`, `ActiveStoreDeals`, `StoreBucketNode`, `StoreDirectory`) with $O(1)$ insertion and single-pass in-place `decrement_and_prune_expired()`.
4. Implement `data/seed_deals.py` with 24 realistic deals across 8 stores & 3 malls arranged in 4 expiry waves (`<1h`, `1–2h`, `2–3h`, `3.5h+`) plus hyperlocal store/mall/category graph edges.
5. Write initial purity guard `tests/test_academic_purity.py` and SLL tests in `tests/test_linked_lists.py`.

### Phase 2: Complete Pure DSA Engine (CLO1–CLO5) & Full Unit Test Suite (Must-Have MVP)
1. **CLO4 Remaining Linked Lists:**
   - Implement `dsa/doubly_linked_list.py` (`DLLNode`, `BrowsingHistory` with $O(1)$ Back/Forward and forward-branch truncation).
   - Implement `dsa/circular_linked_list.py` (`CLLNode`, `UrgentAlertTicker` enforcing `tail.next is head`).
2. **CLO3 Sorting & Searching:**
   - Implement `dsa/sorting.py` (`merge_sort_deals` & `quick_sort_deals` with Median-of-Three pivot across all 3 criteria + `deal_id`).
   - Implement `dsa/searching.py` (`linear_search_by_id` & `binary_search_by_id` using `merge_sort_deals` for snapshot prep).
3. **CLO5 Trees & Graphs:**
   - Implement `dsa/bst.py` (`BSTNode`, `DealBST` with `insert`, `search`, 3-case `delete`, `inorder_traversal`, `height`).
   - Implement `dsa/graph.py` (`EdgeNode`, `GraphVertex`, custom `FIFOQueue`, `StoreNetworkGraph` + hop-grouped `bfs_discover`).
4. **CLO1 & CLO2 Benchmarks:**
   - Implement `dsa/benchmarks.py` (`run_lookup_benchmarks` and `run_pruning_benchmarks` with explicit static-array element-shifting simulation).
5. Expand `dsa/__init__.py` and complete `tests/test_linked_lists.py`, `tests/test_searching_sorting.py`, `tests/test_bst_and_graph.py`, confirming `pytest` passes 100% including `test_academic_purity.py`.

### Phase 3: Stateful `RadarEngine` Coordinator & Core Streamlit "Happy Path" MVP (Must-Have MVP)
1. Implement `services/radar_engine.py` coordinating synchronized mutations across SLL, DLL, CLL, BST, and Graph + live `telemetry_log` and `tests/test_engine_integration.py`.
2. Implement `ui/styles.py` and `ui/components.py` (Top `UrgentAlertTicker` CLL banner, `BrowsingHistory` DLL Back/Forward bar, Sidebar with **"Simulate 1 Hour Passing"**, **"Add New Deal"** form, and **"Reset Demo"**).
3. Implement `ui/tab_feed.py` (Live Feed with Merge Sort / Quick Sort toggle + 3 sort criteria + deal inspection cards).
4. Implement `ui/tab_search_bst.py` (3-way Deal ID Search race: Linear vs. Binary vs. BST + BST in-order table).
5. Implement `ui/tab_network_bfs.py` (Hyperlocal Store & Category BFS explorer grouped by Hop 1, Hop 2, Hop 3+).
6. Wire `app.py` so the full end-to-end interactive web application runs cleanly via `streamlit run app.py`.

### Phase 4: Benchmark Lab, Live Code & Complexity Inspector, Diagrams & Grading Polish
- **Must-Have Grading Tasks:**
  1. Implement `ui/tab_benchmarks.py` (CLO1/CLO2 justification + interactive Altair charts & tables comparing Linear/Binary/BST lookup and SLL vs. Array-Shifting expiry pruning).
  2. Implement `ui/inspector.py` (**"Code & Complexity Inspector"** live operation counter table, pointer-invariant status badges, and embedded `dsa/*.py` textbook code viewer).
  3. Implement `ui/visualizers.py` (Live SLL/DLL/CLL pointer chain strips, BST node-link diagram with search-path highlighting, and Graph topology viewer with pure-HTML fallback if OS Graphviz binary is unavailable).
  4. Write `README.md` including the 5-minute Professor Live Demo Script and CLO Verification Matrix.
- **Nice-to-Have Stretch Enhancements (Only After All Must-Haves Pass):**
  - *Stretch A:* Optional **"Simulate Rush-Hour Burst (+5 Random Flash Deals)"** button in sidebar to stress-test live SLL/BST/CLL growth visually.
  - *Stretch B:* Downloadable CSV/Markdown export of empirical benchmark tables in Tab 4 for pasting into a written lab report if required.
  - *Stretch C:* Step-by-step animated/slider replay of visited nodes on the BST & BFS diagrams.

---

## 4. Human-in-the-Loop (HITL) Checkpoints

The AI coding agent **MUST PAUSE** and wait for human review/approval at each of the following 4 checkpoints before proceeding to the next phase:

### 🛑 Human Checkpoint 1 — Post-Phase 1 (Data Schema & Seed Realism Sign-Off)
- **When:** Immediately after `dsa/models.py`, `dsa/singly_linked_list.py`, `data/seed_deals.py`, and initial unit tests are created.
- **What the Agent Presents:** Summary of the 24 seed deals, store/mall names, expiry wave distribution, and passing SLL test output.
- **What the Human Team Reviews / Decides:**
  1. Confirm store/mall names fit our preferred local geography (e.g., generic neighborhood names vs. city-specific names like Dubai/Campus area).
  2. Verify `Deal` fields cover any subtle course rubric specifics.
  3. Approve moving into Phase 2 full DSA implementation.

### 🛑 Human Checkpoint 2 — Post-Phase 2 (Pure DSA Engine & Academic Rubric Audit)
- **When:** Immediately after all `dsa/*.py` files and `tests/*` unit tests are written—**before writing any Streamlit UI code**.
- **What the Agent Presents:** `pytest -v` output (including `test_academic_purity.py` AST check) + sample CLI output of benchmarks and BFS hops.
- **What the Human Team Reviews / Decides:**
  1. Open 2–3 files inside `dsa/` (especially `bst.py`, `circular_linked_list.py`, `sorting.py`, `graph.py`) to confirm code readability, docstrings, and Big-O comments match professor expectations.
  2. Verify comparison-counting conventions in Linear Search, Binary Search, and BST Search make intuitive academic sense (e.g., 1 key comparison per loop/node step).
  3. Green-light Phase 3 UI wiring.

### 🛑 Human Checkpoint 3 — Post-Phase 3 (Interactive Web App & Core User Flows)
- **When:** Once `app.py` launches with Live Feed, Urgent Ticker, Back/Forward History, Search Arena, BFS Explorer, `+1h` Time Simulation, and Add Deal form working.
- **What the Agent Presents:** Instructions to open `http://localhost:8501` and a 60-second click-through checklist.
- **What the Human Team Tests / Decides:**
  1. Click **"Simulate 1 Hour Passing"** twice—verify expired deals vanish, pruning toast is clear, and new `< 1h` deals rotate into the top Urgent Ticker.
  2. Test `⬅ Back` and `Forward ➡` after inspecting 3 deals, then inspect a 4th deal mid-history to verify forward-branch truncation feels natural.
  3. Approve visual hierarchy/layout adjustments before Phase 4 polish, or cut Nice-to-Have stretch items if short on time.

### 🛑 Human Checkpoint 4 — Post-Phase 4 (Live Professor Demo Rehearsal & Final Sign-Off)
- **When:** After Benchmark Lab charts, Visualizers, Code & Complexity Inspector, and `README.md` are completed.
- **What the Human Team Reviews / Decides:**
  1. Run through the 5-minute live grading demo from cold start (`Reset Demo Dataset` $\rightarrow$ Urgent Ticker $\rightarrow$ Merge vs. Quick Sort $\rightarrow$ Inspect + Back/Forward $\rightarrow$ Search ID race $\rightarrow$ Simulate +1h $\rightarrow$ Add New Deal $\rightarrow$ Store BFS $\rightarrow$ Benchmark Lab + Code Inspector).
  2. Confirm whether any stretch features (CSV benchmark export for report, burst deal generator) are desired.

---

## 5. AI Coding Agent Handoff Prompts

Copy and paste these prompts sequentially into your AI coding agent (Cursor, Claude Code, Windsurf, Cline, or Antigravity). **Wait for each phase to finish and complete its HITL Checkpoint before sending the next prompt.**

---

### Prompt 1 — Execute Phase 1 (Setup, `Deal` Model, Seed Data & Singly Linked List)

```markdown
Read `PLAN.md` completely and execute **Phase 1 ONLY** of the ExpiryRadar project.

Strict Constraints:
1. Inside `dsa/`, write 100% pure, textbook Python 3.11+ from scratch. Do NOT import `streamlit`, `bisect`, `heapq`, `networkx`, `collections`, `pandas`, or `altair`, and do NOT use `.sort()`, `sorted()`, `dict` (`{}`), or `set` anywhere in `dsa/`.
2. Create:
   - `requirements.txt`
   - `dsa/__init__.py`
   - `dsa/models.py` (Core `Deal` dataclass with validation + all metric/result dataclasses specified in Section 2.2)
   - `dsa/singly_linked_list.py` (`SLLNode`, `ActiveStoreDeals` with O(1) head/tail insert, delete_by_id, single-pass in-place `decrement_and_prune_expired` and `prune_currently_expired` with zero array shifting, plus `StoreBucketNode` and `StoreDirectory`)
   - `data/__init__.py` and `data/seed_deals.py` (24 realistic deals across 8 supermarkets/bakeries/pharmacies and 3 malls, engineered in 4 expiry waves `<1h`, `1-2h`, `2-3h`, `3.5h+`, with non-sequential `deal_id`s for balanced BST insertion, plus graph vertices/edges spec)
   - `tests/__init__.py`, `tests/test_academic_purity.py` (AST static analyzer enforcing the zero-forbidden-imports/calls/dict rule across `dsa/`), and SLL unit tests in `tests/test_linked_lists.py`.
3. Set up or use Python to run `pytest -v` and confirm all tests pass.
4. STOP at **Human Checkpoint 1**, summarize the seed deals and test results, and wait for my approval before starting Phase 2.
```

---

### Prompt 2 — Execute Phase 2 (Complete Pure DSA Engine CLO1–CLO5 & Unit Tests)

```markdown
Phase 1 is approved. Re-read `PLAN.md` and execute **Phase 2 ONLY** to complete the entire pure `dsa/` engine and its test suite.

Strict Constraints:
1. Maintain 100% compliance with `tests/test_academic_purity.py`—zero `dict`, `set`, `sorted()`, `.sort()`, `bisect`, `heapq`, `collections`, `networkx`, or UI imports inside `dsa/`. Every class and method in `dsa/` must include clear docstrings stating Time and Space Complexity ($O(\cdot)$).
2. Implement:
   - `dsa/doubly_linked_list.py` (`DLLNode`, `BrowsingHistory` with `visit`, O(1) `go_back`, O(1) `go_forward`, and mid-history forward-branch truncation)
   - `dsa/circular_linked_list.py` (`CLLNode`, `UrgentAlertTicker` for `0 < hours_until_expiry <= 1.0`, enforcing `tail.next is head`, O(1) `advance_ticker`, `remove_by_id`, `sync_with_live_deals`, and `verify_circular_invariant`)
   - `dsa/sorting.py` (`merge_sort_deals` and `quick_sort_deals` with Median-of-Three pivot across `"discount_percent"`, `"hours_until_expiry"`, `"discounted_price"`, and `"deal_id"`, counting comparisons, swaps/writes, and recursive calls)
   - `dsa/searching.py` (`linear_search_by_id` and `binary_search_by_id` using `merge_sort_deals` when `is_presorted=False`, returning exact comparisons and visited ID traces)
   - `dsa/bst.py` (`BSTNode`, `DealBST` keyed by `deal_id` with `insert`, `search` with trace, full 3-case `delete`, `inorder_traversal`, `height`, and `iter_edges`)
   - `dsa/graph.py` (`EdgeNode`, `GraphVertex`, custom linked `FIFOQueue`, and `StoreNetworkGraph` with `bfs_discover` grouping nearby stores/malls/categories by hop distance + shortest-path reconstruction)
   - `dsa/benchmarks.py` (`generate_synthetic_deals`, `simulate_static_array_pruning` with explicit index-by-index element shifting, `run_lookup_benchmarks`, and `run_pruning_benchmarks`)
   - Update `dsa/__init__.py`
3. Complete unit tests in `tests/test_linked_lists.py`, `tests/test_searching_sorting.py`, and `tests/test_bst_and_graph.py` covering boundary and edge cases.
4. Run `pytest -v` and confirm 100% pass rate (especially `test_academic_purity.py`).
5. STOP at **Human Checkpoint 2** and report test coverage and sample benchmark/BFS outputs before touching any Streamlit UI code.
```

---

### Prompt 3 — Execute Phase 3 (`RadarEngine` Coordinator & Core Streamlit Web App)

```markdown
Phase 2 is approved. Re-read `PLAN.md` and execute **Phase 3 ONLY** to build the stateful `RadarEngine` bridge and core interactive Streamlit web platform.

Requirements:
1. Do NOT add any UI imports or forbidden built-ins into `dsa/`. Keep `dsa/` untouched except if a pure helper is strictly required (and keep `test_academic_purity.py` green).
2. Implement:
   - `services/__init__.py` and `services/radar_engine.py` (`RadarEngine` managing synchronized live instances of `StoreDirectory`, `DealBST`, `UrgentAlertTicker`, `BrowsingHistory`, and `StoreNetworkGraph` in `st.session_state`, plus `telemetry_log`)
   - `tests/test_engine_integration.py` verifying synchronized `+1.0h` expiry pruning, new deal insertion, urgent ticker promotion, and history navigation
   - `ui/__init__.py`, `ui/styles.py`, and `ui/components.py` (Top Urgent Alert Ticker CLL banner with `Next Urgent Deal` wrap-around, DLL `Back`/`Forward` Browsing History bar & inspected deal panel, and Sidebar with `Simulate 1 Hour Passing`, `Add Live Clearance Deal` form, `Code & Complexity Inspector` toggle, and `Reset Demo Dataset`)
   - `ui/tab_feed.py` (Tab 1: Live Clearance Feed with store/category filters, Merge Sort vs Quick Sort selector, 3 sort criteria, live sort step badges, and interactive Deal Cards)
   - `ui/tab_search_bst.py` (Tab 2: 3-way Deal ID Search race comparing Linear Search vs Binary Search vs `DealBST.search()` with visited-node path traces + BST in-order table)
   - `ui/tab_network_bfs.py` (Tab 3: Hyperlocal Store & Category Radar running `StoreNetworkGraph.bfs_discover()` and displaying Hop-1, Hop-2, and Hop-3+ outlets with active deal counts)
   - `app.py` wiring everything together cleanly (with graceful placeholder hooks for Tab 4 and Inspector if needed until Phase 4).
3. Run `pytest -v` and run a headless smoke check of `app.py` imports/execution to verify zero runtime exceptions.
4. STOP at **Human Checkpoint 3** and provide launch instructions so I can test the interactive UI flows.
```

---

### Prompt 4 — Execute Phase 4 (Benchmark Lab, Visualizers, Live Code Inspector & Grading Polish)

```markdown
Phase 3 is approved. Re-read `PLAN.md` and execute **Phase 4** to complete all Must-Have grading deliverables, live visualizers, and documentation.

Requirements:
1. Implement:
   - `ui/visualizers.py`: Live visual renderers for `SLL`/`DLL`/`CLL` pointer chains (`HEAD`, `->`, `<->`, `NULL`, `tail.next ↻ HEAD`), `DealBST` diagram (highlighting searched `visited_ids` path), and `StoreNetworkGraph` topology diagram. Include automatic pure-HTML/SVG fallback if the OS `dot` Graphviz executable is not installed so diagrams never crash on any grading machine!
   - `ui/tab_benchmarks.py`: Full **CLO1 & CLO2 Complexity & Benchmark Lab** featuring theoretical Linked-List-vs-Static-Array justification, interactive benchmark runner controls, Altair scaling charts + comparison tables for **Lookup (`Linear` vs `Binary` vs `BST`)** and **Expiry Pruning (`ActiveStoreDeals` SLL 0-shift unlinking vs Simulated Static Array $O(k \cdot n)$ shifting)**.
   - `ui/inspector.py`: **"Code & Complexity Inspector"** drawer/section showing live operation telemetry history, real-time invariant checks (`tail.next is head`, BST node count vs SLL active deal count), and an in-app pure `dsa/*.py` source-code viewer (`st.code`) for live professor defense.
   - Integrate `visualizers.py`, `tab_benchmarks.py`, and `inspector.py` into `app.py`, `tab_feed.py`, `tab_search_bst.py`, and `tab_network_bfs.py`.
   - Write a comprehensive `README.md` including quickstart commands, architecture summary, the **CLO1–CLO5 Verification Matrix**, and a step-by-step **5-Minute Live Grading Demo Script**.
2. Run the full `pytest -v` suite (confirming `test_academic_purity.py` still passes 100%) and verify `app.py` runs cleanly with zero warnings/errors.
3. STOP at **Human Checkpoint 4** and present final verification results.
```

---

## 6. Key Technical Assumptions & Defaults Chosen

To ensure maximum reliability during a live university grading demo without external points of failure, this blueprint adopts the following defaults:

1. **In-Memory Stateful Architecture (`st.session_state`) Over SQLite/Postgres:** Persisting live `SLLNode`, `DLLNode`, `CLLNode`, `BSTNode`, and `GraphVertex` instances directly in `st.session_state` ensures user clicks mutate the **actual pointer-based data structures in RAM** (rather than delegating queries to SQL `ORDER BY` or B-Tree indexes, which would undermine the DSA grading rubric). `data/seed_deals.py` + a 1-click **"Reset Demo Dataset"** button provides instant deterministic recovery.
2. **Zero-Exception `dict`/`set` Ban Inside `dsa/`:** Even though the prompt primarily forbids `dict` *as a substitute* for Linked Lists/BST/Sorting/Searching, banning `dict` and `set` completely inside `dsa/` (and enforcing it via `tests/test_academic_purity.py` while allowing normal Python dicts in `services/` and `ui/`) eliminates any ambiguity when a professor inspects `dsa/`.
3. **Custom Linked `FIFOQueue` for Graph BFS:** Instead of importing `collections.deque` or calling `list.pop(0)` (which secretly shifts elements in $O(V)$!), `dsa/graph.py` includes a tiny pointer-based `FIFOQueue` so BFS achieves textbook $O(V + E)$ purity.
4. **Resilient Diagram Rendering:** `ui/visualizers.py` generates Graphviz DOT graphs when Graphviz is available and automatically falls back to styled HTML/CSS pointer & tree views so the UI works out-of-the-box on Windows without requiring system-PATH installs.
5. **No Authentication Wall:** The app opens straight into the live hyperlocal dashboard + sidebar Admin/Simulator controls so neither you nor the professor wastes demo minutes logging in.
