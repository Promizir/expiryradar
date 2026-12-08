# 📡 ExpiryRadar — Hyperlocal Near-Expiry & Clearance Deal Aggregator

> **University Data Structures & Algorithms (DSA) Project (Python 3.11+ & Streamlit)**  
> Strict Two-Layer Architecture: **100% Pure, From-Scratch Pointer-Based DSA Engine (`dsa/`)** + **Interactive Stateful Web Application (`app.py`, `services/`, `ui/`)**.

---

## 1. Quickstart (Windows & macOS/Linux)

### Install Dependencies
```powershell
python -m pip install -r requirements.txt
```

### Run the Automated Verification & Academic Purity Suite
```powershell
python -m pytest -v
```
> Includes `tests/test_academic_purity.py`, an AST static analyzer that parses every `.py` file inside `dsa/` to guarantee **zero** calls to `.sort()`, `sorted()`, `dict`, `set`, `bisect`, `heapq`, `collections`, `networkx`, or UI libraries.

### Launch the Interactive Web App
```powershell
python -m streamlit run app.py
```
*(If you have multiple Python versions on Windows, invoke the Python 3.11 interpreter explicitly, e.g. `& "C:\Program Files\Python311\python.exe" -m streamlit run app.py`.)*

---

## 2. Two-Layer Architecture

1. **Layer 1 — Pure Textbook DSA Engine (`dsa/`):**
   - Explicit pointer-based `Node` classes (`self.next`, `self.prev`, `self.left`, `self.right`, `self.adj_head`).
   - Zero UI imports, zero external DSA packages, zero built-in sort/hash shortcuts.
   - Every operation returns exact step counts (comparisons, pointer relinks, swaps/writes, BFS hops, and nanosecond latency).
2. **Layer 2 — Stateful Coordinator (`services/radar_engine.py`) & Streamlit UI (`app.py`, `ui/`):**
   - Persists live `StoreDirectory` (SLLs), `BrowsingHistory` (DLL), `UrgentAlertTicker` (CLL), `DealBST`, and `StoreNetworkGraph` in `st.session_state`.
   - Includes a live **"Code & Complexity Inspector"** showing real-time telemetry, pointer invariants, and an embedded `dsa/*.py` source viewer.

---

## 3. Master CLO1–CLO5 Verification Matrix

| CLO | Requirement | Pure `dsa/` File & Classes | Complexity (`Time` / `Space`) | Live UI Tab / Control |
| :--- | :--- | :--- | :--- | :--- |
| **CLO1** | Justify Linked Lists vs. Static Arrays for volatile deals | `dsa/singly_linked_list.py` & `dsa/benchmarks.py` | SLL Prune: `O(n)` pass, `O(1)` unlink, `0` shifts vs. Array Shift: `O(k · n)` | **Tab 4: Benchmark Lab** (Theory + Shift vs. Relink chart) |
| **CLO2** | Empirical & asymptotic complexity benchmarking | `dsa/benchmarks.py` (`run_lookup_benchmarks`, `run_pruning_benchmarks`) | Exact step counters + `perf_counter_ns` across `N = 25..2500` | **Tab 4: Benchmark Lab** + **Code & Complexity Inspector** |
| **CLO3 (Search)** | From-scratch Linear & Binary Search by `deal_id` | `dsa/searching.py` (`linear_search_by_id`, `binary_search_by_id`) | Linear: `O(n)` / `O(1)` · Binary: `O(log n)` / `O(1)` | **Tab 2: Deal ID Search Arena** |
| **CLO3 (Sort)** | Two custom sorts across 3 deal criteria | `dsa/sorting.py` (`merge_sort_deals`, `quick_sort_deals` Median-of-3) | Merge: `O(n log n)` / `O(n)` · Quick: `O(n log n)` avg / `O(log n)` | **Tab 1: Live Clearance Feed** |
| **CLO4 (SLL)** | Per-store Singly Linked Lists + shift-free pruning | `dsa/singly_linked_list.py` (`SLLNode`, `ActiveStoreDeals`, `StoreDirectory`) | Insert: `O(1)` · Expiry Prune Sweep: `O(n)` | **Tab 1: Feed** + **Sidebar: Simulate +1h & Add Deal** |
| **CLO4 (DLL)** | Doubly Linked List for Deal Browsing History | `dsa/doubly_linked_list.py` (`DLLNode`, `BrowsingHistory`) | `visit`, `go_back`, `go_forward`: **`O(1)`** | **Global History Bar** (`⬅ Back` / `Forward ➡`) |
| **CLO4 (CLL)** | Circular Linked List for `< 1h` Urgent Ticker | `dsa/circular_linked_list.py` (`CLLNode`, `UrgentAlertTicker`) | `advance_ticker` (`tail.next -> head`): **`O(1)`** | **Top Urgent Alert Ticker Banner** |
| **CLO5 (BST)** | Dynamic BST keyed by `deal_id` | `dsa/bst.py` (`BSTNode`, `DealBST`) | Avg Search/Insert/Delete: `O(log n)` · Inorder: `O(n)` | **Tab 2: Search Arena & BST Diagram** |
| **CLO5 (Graph)** | Adjacency-list Graph + BFS (`FIFOQueue`) | `dsa/graph.py` (`EdgeNode`, `GraphVertex`, `FIFOQueue`, `StoreNetworkGraph`) | BFS Traversal: **`O(V + E)`** / `O(V)` | **Tab 3: Store Network Radar** |

---

## 4. 5-Minute Live Professor Grading Demo Script

1. **Cold Start & Architecture Proof (0:30):**
   - Click **🔄 Reset Demo Dataset (24 Deals)** in the sidebar.
   - Show the **Code & Complexity Inspector** at the bottom: highlight `Active Deals (SLL) = 24`, `BST / SLL In-Sync = ✅ Yes`, and `CLL tail.next is head = ✅ True`.
2. **Circular Linked List — Urgent Flash Ticker (0:45):**
   - Click **⏭ Next Urgent Deal** in the top red banner 6 times to demonstrate `O(1)` wrap-around (`🔁 Wrapped tail.next → head!`).
3. **Custom Sorting & Doubly Linked List History (1:00):**
   - In **Tab 1**, switch between **Merge Sort** and **Quick Sort** across *Highest Discount %*, *Fewest Hours Until Expiry*, and *Lowest Discounted Price*, pointing out exact comparisons and swaps/writes.
   - Click **🔍 Inspect Deal** on 3 cards, click **⬅ Back** twice (`O(1)`), then inspect a 4th deal to show browser-style forward-branch truncation on the live DLL chain.
4. **3-Way Search Race & Live BST Diagram (1:00):**
   - Open **Tab 2**, click **Try Max ID (#198)** and **Try Missing ID (#999)** to contrast Linear `O(n)` vs. Binary `O(log n)` (+ custom Merge Sort prep) vs. `DealBST.search()` (`0` re-sort overhead). Show the highlighted search path on the live BST tree and the sorted `inorder_traversal()` table.
5. **Simulate Time Passing + Add Live Deal (1:00):**
   - Click **⏩ Simulate 1 Hour Passing (-1.0h)** twice in the sidebar: watch 6 deals prune per hour in `O(n)` with `0` array shifts while 6 newly `< 1h` deals auto-promote into the Circular Urgent Ticker and expired keys delete from `DealBST`.
   - Open **➕ Add Live Clearance Deal**, submit a `0.5h` deal, and show it immediately appear in the SLL feed, BST diagram, and Urgent CLL banner.
6. **Graph BFS & CLO1/CLO2 Benchmark Lab (0:45):**
   - Open **Tab 3** to show Hop-1 / Hop-2 nearby stores and toggle *Category Affinity Bridges*.
   - Open **Tab 4** to show the empirical Altair charts proving `ActiveStoreDeals` SLL (`0` shifts) beats Static Array Shifting (`O(k · n)` shifts) by >10× at scale, and open **Pure `dsa/` Source Code Viewer** in the Inspector to show textbook `Node` code live!
