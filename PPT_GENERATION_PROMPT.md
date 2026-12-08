# Master AI Prompt: Generate University Project Defense PowerPoint (`ExpiryRadar`)

> **How to use this file:** Copy the entire prompt below (everything from `--- START OF PROMPT ---` to `--- END OF PROMPT ---`) or upload this `.md` file directly into any AI presentation generator (ChatGPT with Python/PPTX generation, Claude, Microsoft Copilot in PowerPoint, Gamma.app, Canva Magic Design, or Genspark Slides). It contains 100% of your project facts, architecture, all 10 DSA implementations, real measured benchmark numbers, diagram instructions, and speaker notes.

---

--- START OF PROMPT ---

## ROLE & OBJECTIVE
You are an Expert Academic Technical Presentation Designer and Computer Science Storyteller. Create a **complete, visually polished, 12-slide university project defense PowerPoint presentation (`.pptx`)** for our Data Structures & Algorithms (DSA) software engineering project:

**Project Title:** **ExpiryRadar — Hyperlocal Near-Expiry & Clearance Deal Aggregator**  
**Subtitle:** *A Real-Time, Pointer-Based Data Structures & Algorithms Web Platform*

If your environment supports generating a downloadable `.pptx` file (e.g., via `python-pptx`), generate the actual `.pptx` file now using clean slide layouts, visual diagrams/tables, high-contrast cards, and embedded speaker notes. Also output the full slide-by-slide preview cleanly.

---

## VISUAL DESIGN & FORMATTING GUIDELINES
- **Aesthetic Theme:** Modern Tech-Retail meets Rigorous Computer Science Engineering.
  - **Color Palette:** Deep Slate Navy (`#0F172A`) or Crisp White (`#F8FAFC`) slide backgrounds; Emerald Green (`#10B981`) for savings/O(1)/O(log n) wins; Urgent Crimson/Amber (`#EF4444` / `#F59E0B`) for `< 1 hour` flash-expiry alerts & static-array bottlenecks; Electric Blue (`#3B82F6`) for structural accents.
  - **Typography:** Bold sans-serif headings (`Inter` / `Segoe UI` / `Calibri Bold`), clean concise bullets (**never walls of paragraph text** — max 4–5 crisp bullets per column), and monospace styling (`Consolas` / `Fira Code`) for `Node` pointers, `.py` filenames, and Big-O notation (`O(1)`, `O(n)`, `O(log n)`, `O(n log n)`, `O(V + E)`).
- **Visual Richness:** Every slide MUST include a structured visual anchor (comparison table, pointer diagram, two-column architecture split, or benchmark chart) rather than plain bullet lists alone.
- **Speaker Notes:** Include concise, natural **30–45 second presenter speaker notes** on every single slide so the presenter can explain both the real-world product value and the exact DSA mechanics smoothly to the professor.

---

## EXACT SLIDE-BY-SLIDE CONTENT & ORDER (12 SLIDES)

---

### SLIDE 1: Project Title & Team Introduction
- **Slide Layout:** Hero Title Slide with subtle radar/node-network visual motif.
- **Main Title:** **ExpiryRadar**
- **Subtitle:** **Hyperlocal Near-Expiry & Clearance Deal Aggregator**  
  *Powered by a 100% From-Scratch Pointer-Based Data Structures & Algorithms Engine*
- **Key Metadata Block (Editable Placeholders):**
  - **Course:** Data Structures & Algorithms (Course Project Defense)
  - **Presented By:** `[Student Name(s) & Student ID(s)]`
  - **Instructor / Professor:** `[Professor Name]`
  - **Tech Stack:** Pure Python `3.11+` DSA Engine (`dsa/`) · Custom REST API (`server.py`) · HTML5 / CSS3 / Modular JS + Interactive SVG Web Platform
- **Visual Element:** Three crisp pill badges across the bottom:
  - `10 From-Scratch DSA Implementations`
  - `Zero Built-in Sort / Hash-Map Shortcuts`
  - `33/33 Automated Pytest + AST Purity Checks`
- **Speaker Notes:** Introduce ExpiryRadar — a live hyperlocal web platform aggregating steep near-expiry clearance markdowns across neighborhood stores, built entirely on top of our own from-scratch pointer-based Python Data Structures and Algorithms engine.

---

### SLIDE 2: Problem Statement & Why We Built ExpiryRadar
- **Slide Title:** **The Dual Problem: Trapped Retail Markdowns & Volatile Data Bottlenecks**
- **Layout:** Split Two-Column Problem Framing (**Left: Real-World Retail & Waste Problem** | **Right: Computational & DSA Problem**).
- **Left Column — The Real-World Problem (Why This Matters):**
  - Every evening, local **supermarkets, bakeries, pharmacies, produce grocers, and ready-to-eat restaurants/delis** slash prices (`40%–70% OFF`) on near-expiry inventory to avoid throwing it away.
  - **Invisible to Shoppers:** Today, those flash markdowns are trapped on physical yellow/red stickers inside individual aisles — no single live platform aggregates them across a neighborhood.
  - **Result:** Consumers miss huge everyday savings while perfectly safe food, bakery items, and pharmacy stock go to waste hours later.
- **Right Column — The Computational & DSA Problem (Why Static Arrays Fail):**
  - Clearance inventory is **hyper-volatile**: deals spawn suddenly, get claimed, cross into `< 1 hour` urgent windows, and expire every single hour.
  - **Static Contiguous Array Bottleneck:**
    1. Deleting an expired deal at index `i` forces **shifting every trailing element left** (`O(n)` shifts per deletion $\rightarrow$ **`O(k · n)`** during batch hourly expiry sweeps).
    2. Fixed buffers suffer resizing/reallocation overhead during evening rush-hour bursts.
    3. Keeping a static array sorted for fast ID lookup requires `O(n log n)` re-sorting or `O(n)` shifted insertion on every new markdown.
- **Bottom Takeaway Banner:** *"We needed a dynamic, pointer-driven DSA architecture engineered specifically for continuous hourly mutations and instant hyperlocal discovery."*
- **Speaker Notes:** Explain both sides of why we built ExpiryRadar: first, solving the real-world gap where 40–70% off evening clearance stickers sit hidden inside separate stores; second, why a naive static array degrades to `O(k * n)` element shifting when dozens of deals expire every hour.

---

### SLIDE 3: What Makes ExpiryRadar Innovative (Our Live All-in-One Solution)
- **Slide Title:** **Our Innovation: A Live, Self-Pruning Hyperlocal Clearance Ecosystem**
- **Layout:** 4 High-Impact Innovation Pillars (2×2 Feature Grid with Icons).
- **Pillar 1 — Unified Cross-Sector Live Feed (All Outlets in One Place):**
  - Aggregates **Supermarkets, Bakeries, Pharmacies, Produce Markets, and Ready-to-Eat Deli/Restaurant items** into one unified, filterable live dashboard (seeded with 24 multi-wave deals across 8 outlets & 3 neighborhood malls).
- **Pillar 2 — Live Self-Updating Clock & Zero-Shift Auto-Pruning:**
  - Not a static catalog: as time advances (`+1 Hour` live simulation), the engine decrements shelf life in real time, **automatically unlinks expired items (`<= 0h`) in-place with `0` array shifts**, and removes expired keys from the live search tree.
- **Pillar 3 — Continuous `"Ending Within 1 Hour"` Urgent Flash Ticker:**
  - Automatically promotes deals entering the final `(0.0h, 1.0h]` window into a high-contrast, continuously looping circular alert banner at the top of the platform so customers catch flash deals before they vanish.
- **Pillar 4 — Multi-Hop Neighborhood Discovery & Live DSA X-Ray:**
  - Connects stores, malls, and product categories as a live network so shoppers discover alternative nearby outlets `1 hop` or `2 hops` away, while a side-by-side **Live DSA X-Ray Panel** exposes real-time pointer chains and exact operation counts on every click.
- **Speaker Notes:** Highlight what makes our solution innovative compared to static coupon sites: ExpiryRadar is a living system that unifies groceries, bakeries, pharmacies, and ready-to-eat items in one feed, continuously prunes expired stock without shifting memory, rotates urgent `< 1h` deals automatically, and guides shoppers to nearby stores by hop distance.

---

### SLIDE 4: Strict Two-Layer Architecture & Core `Deal` Data Model
- **Slide Title:** **Engineering Architecture: 100% Pure Python DSA Core + Modern Web UI**
- **Layout:** Left-to-Right Architecture Diagram + Core `Deal` Schema Card.
- **Layer 1 — Pure From-Scratch DSA Engine (`dsa/` folder, Python 3.11+):**
  - Built using explicit custom `Node` classes (`self.next`, `self.prev`, `self.left`, `self.right`, `self.adj_head`).
  - **Strict Academic Purity:** Zero `.sort()`, `sorted()`, `bisect`, `heapq`, `networkx`, `collections.deque`, `dict`, `set`, or UI imports anywhere in `dsa/` — enforced automatically on every test run via Python `ast` static analysis (`test_academic_purity.py`).
- **Stateful Coordinator (`services/radar_engine.py`) & Shared-Reference Sync:**
  - Each live `Deal` object (`deal_id`, `item_name`, `store_name`, `category`, `original_price`, `discounted_price`, `discount_percent`, `hours_until_expiry`) is shared by reference across SLL, BST, and CLL.
  - Advancing `+1.0h` decrements `hours_until_expiry` **exactly once**, unlinks expired SLL nodes, executes 3-case BST deletions, and syncs the Circular Urgent Ticker atomically.
- **Layer 2 — Zero-Reload Structured Web Platform (`server.py` + `web/`):**
  - Pure standard-library Python REST server + 3-Zone HTML5/CSS3/ES6 JS Single-Page App with custom theme-aware **SVG Tree, Circular Ring, Network Graph, and Benchmark Charts** (plus preserved Streamlit backup).
- **Speaker Notes:** Walk through the strict separation of concerns: the professor can open any file in `dsa/` and read clean textbook pointer code with zero external libraries, while `RadarEngine` and `server.py` expose live state to our 3-zone interactive web UI.

---

### SLIDE 5: Master Map — Where All 10 DSA Concepts Power ExpiryRadar
- **Slide Title:** **Complete DSA Mapping: 10 Core Structures & Algorithms in Production**
- **Layout:** Clean, Color-Coded 10-Row Master Engineering Table.

| # | Data Structure / Algorithm | Exact Function in ExpiryRadar | `dsa/` Module | Time Complexity |
| :- | :--- | :--- | :--- | :--- |
| **1** | **Singly Linked List** | Each store's live deal feed + shift-free expiry pruning | `singly_linked_list.py` | Insert `O(1)` · Prune `O(n)` |
| **2** | **Doubly Linked List** | Deal-browsing history with **Back (`prev`)** & **Forward (`next`)** | `doubly_linked_list.py` | Visit / Back / Fwd **`O(1)`** |
| **3** | **Circular Linked List** | Rotating **"Ending <= 1 Hour"** flash-deal ticker (`tail.next -> head`) | `circular_linked_list.py` | Advance Cursor **`O(1)`** |
| **4** | **Linear Search** | Sequential `deal_id` lookup across unsorted deals (`O(n)` baseline) | `searching.py` | `O(n)` |
| **5** | **Binary Search** | Fast `deal_id` lookup on a custom-sorted array snapshot | `searching.py` | `O(log n)` search |
| **6** | **Merge Sort** | Guaranteed stable ranking by Discount %, Expiry Hours, or Price | `sorting.py` | `O(n log n)` worst-case |
| **7** | **Quick Sort** | In-place Median-of-Three ranking to compare swaps vs. merge writes | `sorting.py` | `O(n log n)` average |
| **8** | **Binary Search Tree (BST)** | Dynamic `deal_id` index (search, insert, 3-case delete, in-order traversal) | `bst.py` | `O(log n)` average |
| **9** | **Graph (Adjacency List)** | Models neighborhood Malls, Stores, and Clearance Categories (`EdgeNode`s) | `graph.py` | Space `O(V + E)` |
| **10** | **Breadth-First Search (BFS)** | Discovers closest outlets grouped by hop distance (`1 hop`, `2 hops`, …) | `graph.py` | **`O(V + E)`** via `FIFOQueue` |

- **Speaker Notes:** Use this slide as the anchor roadmap of the presentation — every single data structure and algorithm from the course syllabus solves a concrete operational problem inside ExpiryRadar.

---

### SLIDE 6: All Three Linked List Variants in Action (`CLO4`)
- **Slide Title:** **Purpose-Built Pointer Lists: Singly, Doubly, and Circular (`CLO4`)**
- **Layout:** Three Visual Horizontal Pointer Strips / Cards Stacked Cleanly.
- **1. Singly Linked List (`ActiveStoreDeals` & `StoreDirectory`):**
  - `HEAD -> [#150 | 0.4h] -> [#181 | 1.2h] -> NULL`
  - Flash arrivals insert at `head` or `tail` in **`O(1)`**. Hourly sweeps unlink expired nodes (`hours <= 0`) via `prev.next = curr.next` in **`O(1)` per removal with `0` element shifts**. Even per-store bucketing uses `StoreBucketNode` linked lists instead of Python `dict`s.
- **2. Doubly Linked List (`BrowsingHistory`):**
  - `NULL <- [#104] <-> [★ #150 (current)] <-> [#144] -> NULL`
  - Every clicked deal pushes a `DLLNode`. **Back** (`current = current.prev`) and **Forward** (`current = current.next`) run in **`O(1)`** (`1` pointer hop). Visiting a new deal from mid-history severs the forward branch in `O(1)` just like a real web browser.
- **3. Circular Linked List (`UrgentAlertTicker`):**
  - `HEAD [#150] -> [#112] -> [#138] -> TAIL [#144] --(tail.next)--> HEAD [#150]`
  - Maintains strict invariant `self.tail.next is self.head` (even for a 1-node self-loop). Stepping to the next `< 1.0h` urgent flash deal executes `current = current.next` in **`O(1)`** with seamless wrap-around and zero modulo arithmetic.
- **Speaker Notes:** Contrast why we needed all three variants rather than forcing one list everywhere: unidirectional SLL minimizes per-node memory for store feeds, bidirectional DLL enables `O(1)` Back/Forward history, and closed-ring CLL gives endless `O(1)` flash-alert cycling.

---

### SLIDE 7: Custom Sorting Engine — Merge Sort vs. Quick Sort (`CLO3`)
- **Slide Title:** **From-Scratch Deal Ranking: Merge Sort vs. Median-of-Three Quick Sort (`CLO3`)**
- **Layout:** Top Ranking Criteria Strip + Two-Column Algorithm Showdown Table.
- **Three Customer Ranking Criteria (Shared Deterministic Comparator `comes_before`):**
  1. **Highest Discount %** (descending — biggest bargain first)
  2. **Fewest Hours Until Expiry** (ascending — rescue most urgent items first)
  3. **Lowest Discounted Price** (ascending — most budget-friendly items first)
  *(Tie-broken deterministically down to `deal_id` so both algorithms always produce identical orderings.)*
- **Side-by-Side Algorithmic Comparison (Built into the UI's "Compare Both" Mode):**
  - **Merge Sort (`merge_sort_deals`):**
    - Top-down recursive divide-and-conquer with explicit `_merge(left, right)`.
    - **Guaranteed `O(n log n)`** best/average/worst time; **stable**; `O(n)` auxiliary buffer writes (`82` comparisons, `112` writes on the 24-deal live feed).
  - **Quick Sort (`quick_sort_deals`):**
    - In-place partitioning on a snapshot copy using **Median-of-Three pivot selection** (`low`, `mid`, `high`) to prevent `O(n^2)` worst-case degradation on already-sorted feeds.
    - **`O(n log n)` average time**, `O(log n)` auxiliary stack space, tracks exact **in-place swaps** vs. Merge Sort's auxiliary writes.
- **Speaker Notes:** Explain how shoppers can rank deals by discount, expiry urgency, or price, and flip on "Compare Both" in our UI to see Merge Sort's guaranteed `O(n log n)` auxiliary writes directly alongside Median-of-Three Quick Sort's in-place swaps.

---

### SLIDE 8: Deal ID Lookup Race & Dynamic `DealBST` (`CLO3` & `CLO5`)
- **Slide Title:** **Fast Deal Retrieval: Linear vs. Binary Search vs. Dynamic `DealBST`**
- **Layout:** Left 3-Way Search Comparison + Right Visual BST Tree Diagram (`Root #150`).
- **3-Way Search Arena (Live on Every `deal_id` Query):**
  1. **Linear Search (`O(n)`):** Scans unsorted live deals sequentially (`up to 24` comparisons on seed data) — zero prep cost, `O(n)` scaling baseline.
  2. **Binary Search (`O(log n)` search):** Halves `low / mid / high` in `<= 5` comparisons on `N = 24`, **but** requires sorting an unsorted snapshot first (performed via our custom `merge_sort_deals(criterion="deal_id")`, explicitly reporting `prep_comparisons` separately!).
  3. **`DealBST` (`O(log n)` avg dynamic index):**
     - Keyed by `deal_id` (`left < node < right`); seeded in median-first order (`#150` root, height `h = 5` for 24 deals).
     - Searches, inserts new deals, and deletes expired deals in **`O(log n)` average time with `0` re-sort overhead**.
     - Implements all **3 textbook BST deletion cases** (leaf, single child, and two children via in-order successor `_find_min_node(node.right)`) plus **`O(n)` `inorder_traversal()`** yielding deals sorted by ID naturally.
- **Speaker Notes:** Point out the core architectural insight: Binary Search is `O(log n)` once sorted, but re-sorting an array every time deals arrive or expire costs `O(n log n)`. `DealBST` gives us `O(log n)` searches, insertions, and 3-case deletions dynamically with zero re-sorting.

---

### SLIDE 9: Hyperlocal Store Network — Adjacency-List Graph & BFS (`CLO5`)
- **Slide Title:** **Neighborhood Discovery: Adjacency-List Graph & Hop-Grouped BFS (`CLO5`)**
- **Layout:** Left Graph Topology Visual (`Malls` $\leftrightarrow$ `Stores` $\leftrightarrow$ `Categories`) + Right BFS Hop Output Example.
- **Custom Adjacency-List Graph (`StoreNetworkGraph` — `16` Vertices, `28` Undirected Edges):**
  - **Vertices (`GraphVertex`):** `3` Neighborhood Malls (*Downtown Galleria*, *Metro Walk Plaza*, *Creekside Commons*), `8` Stores (supermarkets, bakeries, pharmacies), and `5` Clearance Categories (`Bakery`, `Dairy`, `Pharmacy`, `Produce`, `Ready-to-Eat`).
  - **Explicit Linked Adjacency Lists (`EdgeNode`):** Each vertex owns `self.adj_head -> EdgeNode -> NULL` supporting two edge types: **`WALKING`** (physical pedestrian links) and **`CATEGORY`** (shared product-category affinity bridges).
- **Textbook `O(V + E)` Breadth-First Search (`bfs_discover`):**
  - Uses a custom pointer-based **`FIFOQueue` (`QueueNode` with `O(1)` `enqueue` at tail & `O(1)` `dequeue` at head)** — avoiding both `collections.deque` and `list.pop(0)`'s hidden `O(V)` shifting penalty!
  - Tracks integer-indexed `visited`, `hop_dist`, and `parent_idx` arrays to reconstruct shortest-hop breadcrumbs and group nearby stores by exact distance:
    - *Example from `Golden Crust Bakery`:* **Hop 1:** *Downtown Galleria*, *GreenLeaf Supermarket*, *Bakery* $\rightarrow$ **Hop 2:** *Sunrise Boulangerie*, *Artisan Loaf Co.*, *CarePlus Pharmacy*, *Metro Walk Plaza*.
- **Speaker Notes:** Explain how our graph models both physical walking proximity and category affinity, and why we wrote a pointer-based `FIFOQueue` so BFS runs in true `O(V + E)` time, grouping nearby stores into 1 Hop Away, 2 Hops Away, and 3+ Hops Away.

---

### SLIDE 10: Empirical Complexity Benchmarks (`CLO1` & `CLO2` Measured Data)
- **Slide Title:** **Empirical Proof (`CLO1` & `CLO2`): Measured Step Counts & Microsecond Latency**
- **Layout:** Two Data-Driven Benchmark Visual Cards / Charts Side-by-Side (Using Real Measured Project Data).
- **Benchmark 1 — Volatile Expiry Pruning (`30%` Expired Deals across Scaling `N`):**

| Dataset Size (`N`) | Expired (`k`) | SLL Pointer Relinks (`0` Shifts) | Static Array Element Shifts | SLL Time (`µs`) | Array Shift Time (`µs`) |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **100** | 30 | **30** | 1,230 | 54.8 µs | 53.2 µs |
| **500** | 150 | **151** | 35,270 | 261.2 µs | 1,573.6 µs |
| **1,000** | 300 | **301** | **153,156** | **558.6 µs** | **6,535.0 µs (~11.7× slower)** |

- **Benchmark 2 — Deal ID Lookup Scaling (`20` Query Trials per `N`, Hits + Misses):**

| Dataset Size (`N`) | Linear Search `O(n)` | Binary Search (Pre-Sorted) | Binary + Custom Re-Sort `O(n log n)` | `DealBST` Dynamic `O(log n)` |
| :---: | :---: | :---: | :---: | :---: |
| **25** | 15.4 comps (`4.6 µs`) | 4.0 comps (`2.9 µs`) | 92.0 comps (`139.3 µs`) | **4.2 comps (`2.3 µs`)** |
| **250** | 124.0 comps (`8.3 µs`) | 7.1 comps (`1.0 µs`) | 1,685.1 comps (`462.6 µs`) | **7.9 comps (`0.8 µs`)** |
| **1,000** | 599.4 comps (`36.5 µs`) | 9.2 comps (`1.4 µs`) | 8,719.2 comps (`1,846.7 µs`) | **11.7 comps (`1.0 µs`)** |

- **Key Conclusion Banner:** *"At N = 1,000, Singly Linked Lists eliminate 153,156 array shifts (~11.7× faster pruning), while DealBST delivers ~1.0 µs lookups without Binary Search's 1,846 µs re-sort penalty!"*
- **Speaker Notes:** Walk the professor through the hard empirical evidence from `dsa/benchmarks.py`: at 1,000 deals with 30% expiring, static arrays execute over 153,000 element shifts taking 6.5 milliseconds, while our SLL does 301 pointer relinks in 0.55 milliseconds — an 11.7x speedup.

---

### SLIDE 11: Academic Verification, AST Purity Guard & Structured Web UI
- **Slide Title:** **Verification Rigor & Structured 3-Zone Web Platform**
- **Layout:** Left Testing & Purity Proof + Right 3-Zone UI Layout Diagram.
- **Automated Verification (`33 / 33` Pytest Suite Passing in `0.26s`):**
  - **`test_academic_purity.py` (Python `ast` Static Analyzer):** Parses the Abstract Syntax Tree of every `.py` file in `dsa/` to mathematically guarantee **zero** calls to `.sort()`, `sorted()`, `dict`, `set`, `bisect`, `heapq`, `collections`, `networkx`, or UI packages.
  - **Full Edge-Case Coverage:** Consecutive head/middle/tail SLL expiry, 1-node CLL self-loop deletion, DLL mid-history branch truncation, all 3 BST deletion cases (including root), Merge/Quick Sort equivalence, BFS hop accuracy, and full REST API lifecycle tests.
- **Purpose-Built 3-Zone Web UI (`server.py` + `web/`):**
  - **Top Global Bar + Full-Width Urgent Flash Strip:** Live simulated clock (`T+0.0h`), `+1 Hour` sweep trigger, `Add Deal` modal, `Light/Dark` theme toggle, and high-contrast `< 1.0h` Circular Linked List ticker.
  - **Left DSA Module Sidebar & Center Interactive Stage:** Instant switching across all 10 DSA concepts with custom interactive SVG Circular Rings, BST Trees, BFS Network Maps, and Benchmark Line Charts.
  - **Right Persistent Live DSA X-Ray:** Always-visible DLL Back/Forward History, real-time invariant checks (`BST/SLL Sync`, `tail.next === head`), step-count telemetry, and an in-app **Pure `dsa/` Python Source Viewer**.
- **Speaker Notes:** Emphasize that we didn't just claim from-scratch purity — we wrote an automated AST static analyzer that parses `dsa/` to enforce it, and wrapped the engine in a 3-zone web UI designed so every pointer mutation is visible live alongside the user action.

---

### SLIDE 12: Course Learning Outcomes (`CLO1–CLO5`) Fulfillment & Live Demo
- **Slide Title:** **Conclusion, Full `CLO1–CLO5` Rubric Fulfillment & Live System Demo**
- **Layout:** Clean `CLO1–CLO5` Checkmark Summary + Live Demo Walkthrough Roadmap.
- **Complete Course Learning Outcome Coverage:**
  - ✅ **CLO1 (Data Structure Justification):** Theoretical & empirical proof of SLL dynamic pointer unlinking (`0` shifts) over static contiguous array shifting (`O(k · n)`).
  - ✅ **CLO2 (Complexity Analysis):** Nanosecond timing & exact step counters across all operations + interactive multi-scale Benchmark Lab.
  - ✅ **CLO3 (Searching & Sorting):** From-scratch Linear Search, Binary Search, Merge Sort, and Median-of-Three Quick Sort across 3 retail ranking criteria.
  - ✅ **CLO4 (Linked List Variants):** Explicit pointer-based Singly (`ActiveStoreDeals`), Doubly (`BrowsingHistory`), and Circular (`UrgentAlertTicker`) Linked Lists.
  - ✅ **CLO5 (Trees & Graphs):** Dynamic `DealBST` (with 3-case deletion & in-order traversal) and `StoreNetworkGraph` Adjacency List + `O(V + E)` BFS via custom `FIFOQueue`.
- **Transition to Live Demo (`http://127.0.0.1:8000`):**
  1. Rotate Urgent `< 1h` Circular Ring (`tail.next ↻ head`) & inspect deals into DLL Back/Forward History
  2. Compare Merge Sort vs. Quick Sort & race Linear vs. Binary vs. `DealBST` on the interactive SVG tree
  3. Trigger **`⏩ +1 Hour`** to watch live zero-shift expiry pruning + add a new `< 1h` flash deal live
  4. Explore Hop-1 / Hop-2 stores via Graph BFS & inspect empirical scaling charts
- **Speaker Notes:** Conclude by summarizing full CLO1–CLO5 fulfillment and invite the professor into the live interactive demonstration of ExpiryRadar.

--- END OF PROMPT ---
