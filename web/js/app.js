/**
 * ExpiryRadar Single-Page Web Application Controller.
 * Connects the structured 3-zone HTML5/CSS3 UI to pure-Python server.py APIs.
 */

import { api } from "./api.js";
import { renderLineChartSVG } from "./charts.js";
import {
  escapeHtml,
  renderBSTSVG,
  renderCircularRingSVG,
  renderGraphSVG,
  renderPointerChainHTML,
} from "./diagrams.js";
import { destroyLiveMap, mountOrUpdateLiveMap } from "./map_view.js";

// ---------------------------------------------------------------------------
// Module Metadata (Professional Engineering Framing — Zero Meta Labels)
// ---------------------------------------------------------------------------

const VIEW_META = {
  overview: {
    title: "System Architecture & 10-Concept DSA Map",
    rationale:
      "Every feature in ExpiryRadar maps directly to a from-scratch pointer-based data structure or classic algorithm in dsa/ — populated live from real nearby stores via OpenStreetMap & OpenRouter AI.",
    file: "singly_linked_list.py",
    complexity: "CLO1 – CLO5 Full Coverage",
  },
  map: {
    title: "Live Hyperlocal Street Map — GPS, OpenStreetMap & Real-Geography BFS",
    rationale:
      "Click anywhere on the map (or enable GPS) to fetch real nearby stores within 1,500 m, generate simulated POS clearance deals via OpenRouter AI, and connect stores via Haversine walking edges.",
    file: "graph.py",
    complexity: "Haversine O(S²) · BFS O(V + E)",
  },
  feed: {
    title: "Live Store Clearance Feed — Singly Linked Lists & Custom Sorting",
    rationale:
      "Each store maintains volatile deals in an ActiveStoreDeals Singly Linked List (O(1) insert, O(n) shift-free expiry pruning), ranked on demand via custom Merge Sort or Quick Sort.",
    file: "sorting.py",
    complexity: "SLL O(n) Prune · Sort O(n log n)",
  },
  urgent: {
    title: "Urgent Flash Alert Ring — Circular Linked List (≤ 1.0h)",
    rationale:
      "UrgentAlertTicker links tail.next directly back to head so spotlighting the next expiring flash deal executes in O(1) with continuous wrap-around and zero modulo indexing.",
    file: "circular_linked_list.py",
    complexity: "CLL Advance: O(1)",
  },
  search: {
    title: "Deal ID Search Arena & Dynamic Binary Search Tree (DealBST)",
    rationale:
      "Compares O(n) Linear Search, O(log n) Binary Search (with custom Merge Sort snapshot prep), and dynamic O(log n) DealBST indexing without re-sorting on volatile writes.",
    file: "bst.py",
    complexity: "O(n) vs O(log n) vs BST O(log n)",
  },
  network: {
    title: "Neighborhood Store & Category Radar — Adjacency-List Graph & BFS",
    rationale:
      "Models nearby stores, malls, and clearance categories using explicit EdgeNode adjacency lists and runs O(V + E) Breadth-First Search with a custom pointer-based FIFOQueue.",
    file: "graph.py",
    complexity: "Graph BFS: O(V + E)",
  },
  benchmarks: {
    title: "Empirical Complexity Lab — Linked Lists vs. Static Arrays & Lookup Scaling",
    rationale:
      "Empirically measures SLL O(1) pointer unlinking (0 array shifts) against simulated static-array O(k·n) element shifting, alongside Linear vs. Binary vs. DealBST lookup scaling.",
    file: "benchmarks.py",
    complexity: "O(n) vs O(k·n) · O(n) vs O(log n)",
  },
};

const TEN_CONCEPTS = [
  {
    num: 1,
    name: "Singly Linked List",
    feature: "Per-store live deal feed + automatic expiry pruning when time advances",
    file: "singly_linked_list.py",
    complexity: "Insert O(1) · Prune O(n)",
    view: "feed",
    feedMode: "chains",
  },
  {
    num: 2,
    name: "Doubly Linked List",
    feature: "Deal-browsing history with O(1) Back (prev) and Forward (next) navigation",
    file: "doubly_linked_list.py",
    complexity: "Back / Forward O(1)",
    view: "feed",
    feedMode: "cards",
  },
  {
    num: 3,
    name: "Circular Linked List",
    feature: 'Rotating "Ending Within 1 Hour" flash-deal alert ticker looping tail.next → head',
    file: "circular_linked_list.py",
    complexity: "Advance O(1)",
    view: "urgent",
  },
  {
    num: 4,
    name: "Linear Search",
    feature: "Searching for a deal by deal_id across unsorted live deals (O(n) baseline)",
    file: "searching.py",
    complexity: "Time O(n) · Space O(1)",
    view: "search",
  },
  {
    num: 5,
    name: "Binary Search",
    feature: "Fast O(log n) lookup by deal_id on a custom-sorted array snapshot",
    file: "searching.py",
    complexity: "Search O(log n)",
    view: "search",
  },
  {
    num: 6,
    name: "Merge Sort",
    feature: "Stable sorting of active deals by discount %, hours until expiry, or price",
    file: "sorting.py",
    complexity: "Guaranteed O(n log n)",
    view: "feed",
    sortAlgo: "Merge Sort",
  },
  {
    num: 7,
    name: "Quick Sort",
    feature: "In-place Median-of-Three Quick Sort for side-by-side sorting comparison",
    file: "sorting.py",
    complexity: "Average O(n log n)",
    view: "feed",
    sortAlgo: "Compare Both",
  },
  {
    num: 8,
    name: "Binary Search Tree (BST)",
    feature: "Live deal_id index for dynamic retrieval, insertion, 3-case deletion & in-order traversal",
    file: "bst.py",
    complexity: "Average O(log n)",
    view: "search",
  },
  {
    num: 9,
    name: "Graph (Adjacency List)",
    feature: "Neighborhood network connecting nearby stores, malls, and clearance categories",
    file: "graph.py",
    complexity: "Space O(V + E)",
    view: "network",
  },
  {
    num: 10,
    name: "Breadth-First Search (BFS)",
    feature: "Discovering closest stores & malls grouped by exact hop distance (1 hop, 2 hops, etc.)",
    file: "graph.py",
    complexity: "Time O(V + E)",
    view: "network",
  },
];

// ---------------------------------------------------------------------------
// Application State
// ---------------------------------------------------------------------------

const store = {
  activeView: "overview",
  engineState: null,

  // Feed state
  feedViewMode: "cards", // "cards" | "chains"
  sortAlgo: "Merge Sort", // "Merge Sort" | "Quick Sort" | "Compare Both"
  sortCriterion: "discount_percent",
  storeFilter: "All Stores",
  categoryFilter: "All Categories",
  lastSortPayload: null,

  // Search state
  searchTargetId: 150,
  lastSearchPayload: null,

  // BFS state
  bfsOrigin: "Golden Crust Bakery",
  bfsMaxHops: 3,
  bfsIncludeCategory: true,
  bfsCategoryFilter: "All Categories",
  lastBfsPayload: null,

  // Benchmarks state
  benchMaxLookupN: 1500,
  benchMaxPruneN: 1200,
  benchExpiredPct: 30,
  benchOverlaySort: false,
  lastBenchPayload: null,

  // Live Map & GPS state
  isScanning: false,
  scanStatusText: "",
  mapShowEdges: true,

  // Ticker Auto-Cycle timer
  autoTickerTimer: null,
};

// ---------------------------------------------------------------------------
// Utilities & Theme Management
// ---------------------------------------------------------------------------

function showToast(message, type = "success") {
  const container = document.getElementById("toastContainer");
  const el = document.createElement("div");
  el.className = `toast ${type === "warn" ? "warn" : type === "error" ? "error" : ""}`;
  el.innerHTML = message;
  container.appendChild(el);
  setTimeout(() => el.remove(), 4200);
}

function initTheme() {
  const saved = localStorage.getItem("expiryradar_theme") || "dark";
  applyTheme(saved);
}

function applyTheme(theme) {
  document.documentElement.setAttribute("data-theme", theme);
  localStorage.setItem("expiryradar_theme", theme);
  const btn = document.getElementById("themeToggleBtn");
  if (btn) {
    btn.textContent = theme === "dark" ? "☀️ Light" : "🌙 Dark";
  }
}

function toggleTheme() {
  const current = document.documentElement.getAttribute("data-theme") || "dark";
  applyTheme(current === "dark" ? "light" : "dark");
}

// ---------------------------------------------------------------------------
// Global Chrome Renderers (Top Bar, Full-Width Urgent Banner, Right X-Ray)
// ---------------------------------------------------------------------------

function renderGlobalChrome() {
  const s = store.engineState;
  if (!s) return;

  // Top bar clock & sidebar counters
  document.getElementById("simClockDisplay").textContent = `T+${s.clock_hours.toFixed(1)}h`;
  document.getElementById("statSllCount").textContent = s.active_count;
  document.getElementById("statCllCount").textContent = s.urgent_ticker.size;
  document.getElementById("statBstHeight").textContent = `h=${s.bst.height}`;
  document.getElementById("statGraphSize").textContent = `${s.graph.vertex_count}/${s.graph.edge_count}`;

  // Full-Width Urgent Flash Ticker Banner (CLL <= 1.0h)
  const strip = document.getElementById("urgentStrip");
  const infoEl = document.getElementById("urgentDealInfo");
  const metaEl = document.getElementById("urgentRingMeta");
  const nextBtn = document.getElementById("tickerNextBtn");
  const inspBtn = document.getElementById("tickerInspectBtn");
  const ticker = s.urgent_ticker;

  if (!ticker.current) {
    strip.classList.add("empty");
    infoEl.innerHTML =
      "No deals currently expiring within 1.0 hour. Click <strong>⏩ +1 Hour</strong> or <strong>➕ Add Deal</strong> (&le; 1.0h) to populate the Circular Linked List.";
    metaEl.textContent = "Ring 0/0";
    nextBtn.disabled = true;
    inspBtn.disabled = true;
  } else {
    strip.classList.remove("empty");
    const d = ticker.current;
    const pos = Math.max(1, ticker.ring.findIndex((r) => r.is_current) + 1);
    const wrapTag = ticker.wrapped ? " · 🔁 Wrapped tail.next → head" : "";
    infoEl.innerHTML =
      `<strong>#${d.deal_id} ${escapeHtml(d.item_name)}</strong>` +
      `<span class="discount-chip-inline">${d.discount_percent.toFixed(0)}% OFF</span>` +
      `<strong>$${d.discounted_price.toFixed(2)}</strong>` +
      `<span class="price-strike">$${d.original_price.toFixed(2)}</span>` +
      ` &bull; 🏪 ${escapeHtml(d.store_name)} (${escapeHtml(d.category)}) &bull; ` +
      `<strong>⏳ ${d.hours_until_expiry.toFixed(1)}h left</strong>`;
    metaEl.textContent = `Ring ${pos}/${ticker.size} (tail.next ↻ head)${wrapTag}`;
    nextBtn.disabled = false;
    inspBtn.disabled = false;
  }

  // Right Panel: Doubly Linked List Browsing History
  const hist = s.history;
  document.getElementById("dllSizeBadge").textContent = `${hist.size} ${hist.size === 1 ? "node" : "nodes"}`;
  document.getElementById("dllBackBtn").disabled = !hist.can_back;
  document.getElementById("dllForwardBtn").disabled = !hist.can_forward;
  document.getElementById("dllClearBtn").disabled = hist.size === 0;

  const currBox = document.getElementById("dllCurrentDealBox");
  if (!hist.current) {
    currBox.innerHTML = `<div class="empty-hint">
      Click <strong>Inspect</strong> on any deal card (or the Urgent Banner) to push a
      <code>DLLNode</code> and step Back / Forward in <code>O(1)</code>.
    </div>`;
  } else {
    const c = hist.current;
    const badge = c.is_expired
      ? `<span class="badge badge-danger">EXPIRED</span>`
      : c.is_urgent
        ? `<span class="badge badge-warning">⚡ URGENT</span>`
        : `<span class="badge badge-success">ACTIVE</span>`;
    currBox.innerHTML = `
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:4px;">
        <strong>#${c.deal_id} ${escapeHtml(c.item_name)}</strong>
        ${badge}
      </div>
      <div style="color:var(--text-secondary);font-size:0.76rem;">
        <strong>${c.discount_percent.toFixed(0)}% OFF</strong> ($${c.discounted_price.toFixed(2)} from $${c.original_price.toFixed(2)})<br/>
        🏪 ${escapeHtml(c.store_name)} &bull; 🏷️ ${escapeHtml(c.category)} &bull; ⏳ ${c.hours_until_expiry.toFixed(1)}h
      </div>
    `;
  }

  document.getElementById("dllChainStrip").innerHTML = renderPointerChainHTML(hist.nodes, "DLL");

  // Right Panel: Live Invariants & Telemetry Stream
  const syncOk = s.active_count === s.bst.size;
  document.getElementById("invBstSync").textContent = `BST/SLL Sync: ${syncOk ? "✅" : "❌"}`;
  document.getElementById("invCllRing").textContent = `tail.next === head: ${s.urgent_ticker.valid ? "✅" : "❌"}`;

  const pruneMini = document.getElementById("pruningBannerMini");
  if (s.last_pruning) {
    const p = s.last_pruning;
    pruneMini.classList.remove("hidden");
    pruneMini.innerHTML =
      `<strong>Last +1h Sweep:</strong> Pruned <strong>${p.pruned_deals.length}</strong> expired deals ` +
      `(${p.pointer_relinks} SLL relinks, <strong>0 array shifts</strong>) · ` +
      `BST del: ${p.bst_deletions} · CLL +${p.newly_urgent_count}`;
  } else {
    pruneMini.classList.add("hidden");
  }

  const teleList = document.getElementById("telemetryList");
  teleList.innerHTML = s.telemetry
    .slice(0, 14)
    .map(
      (t) => `
      <div class="telemetry-item">
        <div class="telemetry-item-top">
          <span class="telemetry-item-action">#${t.seq} ${escapeHtml(t.action)}</span>
          <span class="badge badge-info">${escapeHtml(t.complexity)}</span>
        </div>
        <div class="telemetry-item-meta">${escapeHtml(t.metrics_summary)}</div>
        <div class="telemetry-item-meta" style="margin-top:2px;opacity:0.8;">
          ${escapeHtml(t.structure_or_algo)} &bull; ${t.elapsed_us} µs &bull; ${escapeHtml(t.clock_label)}
        </div>
      </div>`
    )
    .join("");
}

function renderConceptBanner() {
  const meta = VIEW_META[store.activeView];
  const banner = document.getElementById("conceptBanner");
  banner.innerHTML = `
    <div class="concept-banner-main">
      <h2>${escapeHtml(meta.title)}</h2>
      <p>${escapeHtml(meta.rationale)}</p>
    </div>
    <div class="concept-banner-meta">
      <span class="badge badge-purple">${escapeHtml(meta.complexity)}</span>
      <button class="btn btn-sm btn-primary-outline" id="bannerViewCodeBtn">
        📄 dsa/${escapeHtml(meta.file)}
      </button>
    </div>
  `;
  document.getElementById("bannerViewCodeBtn").addEventListener("click", () => {
    openCodeModal(meta.file);
  });
}

// ---------------------------------------------------------------------------
// View 0: System & DSA Overview (All 10 Concepts Map)
// ---------------------------------------------------------------------------

function renderSourceStripHTML(s) {
  const geo = s.live_geo;
  const mapBadgeCls = geo.map_source.includes("OpenStreetMap") ? "badge-success" : "badge-info";
  const aiBadgeCls = geo.ai_source.includes("OpenRouter") ? "badge-purple" : "badge-warning";
  return `
    <div class="source-strip">
      <div class="source-badges">
        <span class="badge ${mapBadgeCls}">🗺️ Map: ${escapeHtml(geo.map_source)}</span>
        <span class="badge ${aiBadgeCls}">🤖 Inventory: ${escapeHtml(geo.ai_source)}</span>
        <span style="color:var(--text-secondary);font-family:monospace;font-size:0.74rem;">
          📍 (${geo.user_lat.toFixed(4)}, ${geo.user_lon.toFixed(4)}) &bull; Scan: ${geo.scan_radius_m}m &bull; Walk Edge: ${Math.round(geo.walking_radius_m)}m
        </span>
      </div>
      <div style="display:flex;gap:6px;">
        <button class="btn btn-sm btn-emerald trigger-gps-inline">📍 Scan My GPS</button>
        <button class="btn btn-sm btn-primary-outline open-map-inline">🗺️ Open Map</button>
      </div>
    </div>
  `;
}

function renderOverviewView(container) {
  const s = store.engineState;
  const scanBanner = store.isScanning
    ? `<div class="scan-status-bar">⏳ <strong>${escapeHtml(store.scanStatusText)}</strong></div>`
    : "";
  container.innerHTML = `
    ${scanBanner}
    ${renderSourceStripHTML(s)}
    <div class="metrics-strip">
      <div class="metric-box">
        <div class="metric-box-label">Active Deals (SLL)</div>
        <div class="metric-box-val">${s.active_count}</div>
      </div>
      <div class="metric-box">
        <div class="metric-box-label">Urgent ≤ 1h (CLL)</div>
        <div class="metric-box-val">${s.urgent_ticker.size}</div>
      </div>
      <div class="metric-box">
        <div class="metric-box-label">DealBST Index</div>
        <div class="metric-box-val">${s.bst.size} (h=${s.bst.height})</div>
      </div>
      <div class="metric-box">
        <div class="metric-box-label">Network Graph</div>
        <div class="metric-box-val">${s.graph.vertex_count}V / ${s.graph.edge_count}E</div>
      </div>
      <div class="metric-box">
        <div class="metric-box-label">Browsing DLL</div>
        <div class="metric-box-val">${s.history.size} visited</div>
      </div>
    </div>

    <div class="panel-card">
      <div class="panel-header">
        <h3>🏛️ 10 Core Data Structures &amp; Algorithms — Interactive Module Map</h3>
        <span class="badge badge-success">Click any concept to jump straight to its live implementation</span>
      </div>
      <div class="overview-grid">
        ${TEN_CONCEPTS.map(
          (c) => `
          <div class="concept-card" data-jump-idx="${c.num - 1}">
            <div class="concept-card-top">
              <span class="concept-card-title">${c.num}. ${escapeHtml(c.name)}</span>
              <span class="badge badge-info">${escapeHtml(c.complexity)}</span>
            </div>
            <p class="concept-card-desc">${escapeHtml(c.feature)}</p>
            <div class="concept-card-foot">
              <code>dsa/${escapeHtml(c.file)}</code>
              <span style="color:var(--accent-blue);font-weight:700;">Open Live Module →</span>
            </div>
          </div>`
        ).join("")}
      </div>
    </div>
  `;

  container.querySelectorAll(".concept-card").forEach((card) => {
    card.addEventListener("click", () => {
      const concept = TEN_CONCEPTS[Number(card.dataset.jumpIdx)];
      if (concept.feedMode) store.feedViewMode = concept.feedMode;
      if (concept.sortAlgo) store.sortAlgo = concept.sortAlgo;
      switchView(concept.view);
    });
  });

  container.querySelectorAll(".trigger-gps-inline").forEach((b) =>
    b.addEventListener("click", () => requestBrowserGpsAndScan({ switchToMap: true }))
  );
  container.querySelectorAll(".open-map-inline").forEach((b) =>
    b.addEventListener("click", () => switchView("map"))
  );
}

// ---------------------------------------------------------------------------
// View 1: Live Hyperlocal Street Map (Leaflet + GPS + Click-to-Scan + BFS Hops)
// ---------------------------------------------------------------------------

async function renderMapView(container) {
  const s = store.engineState;
  const geo = s.live_geo;
  const stores = geo.stores || [];
  const validOrigins = [...s.stores, ...s.malls];

  if (validOrigins.length > 0 && !validOrigins.includes(store.bfsOrigin)) {
    store.bfsOrigin = validOrigins[0];
  }

  // Ensure BFS result is fresh for current origin so markers show 1/2/3+ hop colors
  if (
    validOrigins.length > 0 &&
    (!store.lastBfsPayload || store.lastBfsPayload.origin_name !== store.bfsOrigin)
  ) {
    try {
      const res = await api.runBfs({
        origin_name: store.bfsOrigin,
        max_hops: store.bfsMaxHops,
        include_category_bridges: false,
        category_filter: "All Categories",
      });
      store.lastBfsPayload = res.bfs;
      store.engineState = res.state;
      renderGlobalChrome();
    } catch (_err) {
      store.lastBfsPayload = null;
    }
  }

  const latest = store.engineState;
  const latestGeo = latest.live_geo;
  const bfs = store.lastBfsPayload;
  const scanBanner = store.isScanning
    ? `<div class="scan-status-bar">⏳ <strong>${escapeHtml(store.scanStatusText)}</strong></div>`
    : "";

  container.innerHTML = `
    ${scanBanner}
    <div class="source-strip">
      <div class="source-badges">
        <span class="badge ${latestGeo.map_source.includes("OpenStreetMap") ? "badge-success" : "badge-info"}">
          🗺️ Map Source: ${escapeHtml(latestGeo.map_source)}
        </span>
        <span class="badge ${latestGeo.ai_source.includes("OpenRouter") ? "badge-purple" : "badge-warning"}">
          🤖 Inventory Feed: ${escapeHtml(latestGeo.ai_source)}
        </span>
      </div>
      <div style="display:flex;gap:6px;">
        <button id="mapUseGpsBtn" class="btn btn-sm btn-emerald">📍 Use My Live GPS</button>
        <button id="mapForceRescanBtn" class="btn btn-sm btn-secondary">🔄 Re-Scan Pin (No Cache)</button>
      </div>
    </div>

    <div class="panel-card" style="display:flex;flex-direction:column;gap:12px;">
      <div class="toolbar-row" style="justify-content:space-between;">
        <div class="toolbar-row">
          <div class="toolbar-group">
            <label>Walking Edge Radius: <strong id="walkRadiusValLabel">${Math.round(latestGeo.walking_radius_m)} m</strong></label>
            <input id="mapWalkRadiusSlider" type="range" min="200" max="1000" step="50" value="${Math.round(latestGeo.walking_radius_m)}" style="width:190px;" />
          </div>

          <div class="toolbar-group">
            <label>BFS Origin Store (Map Hop Highlight)</label>
            <select id="mapBfsOriginSelect">
              ${validOrigins
                .map(
                  (o) =>
                    `<option value="${escapeHtml(o)}" ${store.bfsOrigin === o ? "selected" : ""}>${escapeHtml(o)}</option>`
                )
                .join("")}
            </select>
          </div>

          <label style="display:flex;align-items:center;gap:6px;margin-top:16px;font-size:0.80rem;cursor:pointer;">
            <input id="mapShowEdgesCheck" type="checkbox" ${store.mapShowEdges ? "checked" : ""} />
            Show Walking Graph Edges (&le; ${Math.round(latestGeo.walking_radius_m)}m)
          </label>
        </div>
        <span class="badge badge-info" style="margin-top:14px;">💡 Click anywhere on the map to relocate &amp; scan</span>
      </div>

      <div id="liveLeafletMap" class="live-map-container"></div>

      <div class="map-legend-row">
        <span><span class="legend-dot" style="background:#2563eb;"></span>Your Live Pin</span>
        <span><span class="legend-dot" style="background:#ef4444;"></span>BFS Origin Store</span>
        <span><span class="legend-dot" style="background:#10b981;"></span>1 Hop Away</span>
        <span><span class="legend-dot" style="background:#f59e0b;"></span>2 Hops Away</span>
        <span><span class="legend-dot" style="background:#8b5cf6;"></span>3+ Hops Away</span>
        <span><span class="legend-dot" style="background:#64748b;"></span>Beyond Walk Radius</span>
      </div>
    </div>

    <div class="panel-card">
      <div class="panel-header">
        <h3>🏪 Discovered Neighborhood Venues (${stores.length} within ${latestGeo.scan_radius_m}m)</h3>
        <span class="badge badge-success">Active Graph: ${latest.graph.vertex_count}V / ${latest.graph.edge_count}E</span>
      </div>
      <div class="data-table-wrap">
        <table class="data-table">
          <thead>
            <tr><th>Store / Venue</th><th>Type</th><th>Distance</th><th>Address</th><th>Live Deals (SLL)</th><th>Actions</th></tr>
          </thead>
          <tbody>
            ${stores
              .map(
                (st) => `
                <tr>
                  <td><strong>${escapeHtml(st.name)}</strong></td>
                  <td><span class="badge badge-info">${escapeHtml(st.venue_type)}</span></td>
                  <td><code>${Math.round(st.distance_from_user_m)} m</code></td>
                  <td style="color:var(--text-secondary);">${escapeHtml(st.address || "Neighborhood")}</td>
                  <td><strong>${latest.store_counts[st.name] ?? 0}</strong></td>
                  <td style="display:flex;gap:5px;">
                    <button class="btn btn-sm btn-primary-outline map-tbl-bfs" data-store="${escapeHtml(st.name)}">🗺️ BFS</button>
                    <button class="btn btn-sm btn-secondary map-tbl-deals" data-store="${escapeHtml(st.name)}">🛒 Deals</button>
                  </td>
                </tr>`
              )
              .join("")}
          </tbody>
        </table>
      </div>
    </div>
  `;

  // Mount interactive Leaflet street map
  mountOrUpdateLiveMap("liveLeafletMap", {
    engineState: latest,
    bfsResult: bfs,
    showEdges: store.mapShowEdges,
    onMapClick: (lat, lon) => scanNeighborhoodAt(lat, lon, false, false),
    onSelectOrigin: async (storeName) => {
      store.bfsOrigin = storeName;
      store.lastBfsPayload = null;
      await renderMapView(container);
    },
    onFilterStore: (storeName) => {
      store.storeFilter = storeName;
      store.lastSortPayload = null;
      switchView("feed");
    },
  });

  // Wire map toolbar controls
  document.getElementById("mapUseGpsBtn").addEventListener("click", () => {
    requestBrowserGpsAndScan({ switchToMap: false });
  });
  document.getElementById("mapForceRescanBtn").addEventListener("click", () => {
    scanNeighborhoodAt(latestGeo.user_lat, latestGeo.user_lon, true, false);
  });

  const slider = document.getElementById("mapWalkRadiusSlider");
  const sliderLabel = document.getElementById("walkRadiusValLabel");
  slider.addEventListener("input", () => {
    sliderLabel.textContent = `${slider.value} m`;
  });
  slider.addEventListener("change", async () => {
    try {
      const radiusVal = Number(slider.value);
      const res = await api.rebuildGraph(radiusVal);
      store.engineState = res.state;
      store.lastBfsPayload = null;
      renderGlobalChrome();
      showToast(
        `🕸️ Rebuilt <code>StoreNetworkGraph</code> at <strong>${radiusVal}m</strong>: ` +
          `${res.walking_edges} walking edges, ${res.category_edges} category edges.`
      );
      await renderMapView(container);
    } catch (err) {
      showToast(err.message, "error");
    }
  });

  document.getElementById("mapBfsOriginSelect").addEventListener("change", async (e) => {
    store.bfsOrigin = e.target.value;
    store.lastBfsPayload = null;
    await renderMapView(container);
  });

  document.getElementById("mapShowEdgesCheck").addEventListener("change", (e) => {
    store.mapShowEdges = e.target.checked;
    renderMapView(container);
  });

  container.querySelectorAll(".map-tbl-bfs").forEach((b) =>
    b.addEventListener("click", async () => {
      store.bfsOrigin = b.dataset.store;
      store.lastBfsPayload = null;
      await renderMapView(container);
    })
  );
  container.querySelectorAll(".map-tbl-deals").forEach((b) =>
    b.addEventListener("click", () => {
      store.storeFilter = b.dataset.store;
      store.lastSortPayload = null;
      switchView("feed");
    })
  );
}

// ---------------------------------------------------------------------------
// View 1: Live Store Feed (SLL + Merge Sort + Quick Sort)
// ---------------------------------------------------------------------------

async function fetchAndRenderFeed(container, recordTelemetry = true) {
  const payload = await api.sortFeed({
    algorithm: store.sortAlgo,
    criterion: store.sortCriterion,
    store_filter: store.storeFilter,
    category_filter: store.categoryFilter,
    record_telemetry: recordTelemetry,
  });
  store.lastSortPayload = payload;
  store.engineState = payload.state;
  renderGlobalChrome();
  drawFeedView(container);
}

function drawFeedView(container) {
  const s = store.engineState;
  const p = store.lastSortPayload;
  if (!p) return;

  const primary = p.primary;
  const deals = primary.deals;

  let compareHtml = "";
  if (p.mode === "compare") {
    compareHtml = `
      <div class="panel-card">
        <div class="panel-header">
          <h3>⚖️ Side-by-Side Sort Comparison (Same ${deals.length}-Deal Snapshot)</h3>
          <span class="badge badge-success">Identical Output Verified</span>
        </div>
        <div class="charts-grid-2">
          <div class="race-card">
            <h4>Merge Sort <span class="badge badge-info">O(n log n) guaranteed · Stable</span></h4>
            <div class="metrics-strip">
              <div class="metric-box"><div class="metric-box-label">Comparisons</div><div class="metric-box-val">${p.merge.comparisons}</div></div>
              <div class="metric-box"><div class="metric-box-label">Aux Writes</div><div class="metric-box-val">${p.merge.swaps_or_writes}</div></div>
              <div class="metric-box"><div class="metric-box-label">Latency</div><div class="metric-box-val">${p.merge.elapsed_us} µs</div></div>
            </div>
          </div>
          <div class="race-card">
            <h4>Quick Sort (Median-of-3) <span class="badge badge-purple">O(n log n) avg · In-Place</span></h4>
            <div class="metrics-strip">
              <div class="metric-box"><div class="metric-box-label">Comparisons</div><div class="metric-box-val">${p.quick.comparisons}</div></div>
              <div class="metric-box"><div class="metric-box-label">In-Place Swaps</div><div class="metric-box-val">${p.quick.swaps_or_writes}</div></div>
              <div class="metric-box"><div class="metric-box-label">Latency</div><div class="metric-box-val">${p.quick.elapsed_us} µs</div></div>
            </div>
          </div>
        </div>
      </div>
    `;
  }

  let bodyHtml = "";
  if (store.feedViewMode === "chains") {
    bodyHtml = `
      <div class="panel-card">
        <div class="panel-header">
          <h3>🔗 Per-Store Singly Linked Lists (<code>ActiveStoreDeals</code>)</h3>
          <span class="badge badge-warning">Click ⏩ +1 Hour above to watch expired nodes unlink with 0 shifts</span>
        </div>
        <div style="display:flex;flex-direction:column;gap:10px;">
          ${s.store_chains
            .map(
              (sc) => `
              <div>
                <div style="display:flex;justify-content:space-between;margin-bottom:4px;font-size:0.82rem;">
                  <strong>🏪 ${escapeHtml(sc.store_name)}</strong>
                  <span class="badge badge-info">size = ${sc.size}</span>
                </div>
                <div class="pointer-strip">${renderPointerChainHTML(sc.deals, "SLL")}</div>
              </div>`
            )
            .join("")}
        </div>
      </div>
    `;
  } else {
    bodyHtml =
      deals.length === 0
        ? `<div class="panel-card empty-hint">No active deals match the current filters. Try clearing filters or clicking 🔄 Reset.</div>`
        : `<div class="deals-grid">
            ${deals
              .map((d) => {
                const expCls =
                  d.hours_until_expiry <= 1.0
                    ? "urgent"
                    : d.hours_until_expiry <= 2.5
                      ? "soon"
                      : "safe";
                const expIcon = expCls === "urgent" ? "🔥" : expCls === "soon" ? "⏳" : "🕒";
                return `
                  <article class="deal-card">
                    <div class="deal-card-top">
                      <span class="deal-id-tag">ID #${d.deal_id}</span>
                      <span class="deal-discount-tag">${d.discount_percent.toFixed(0)}% OFF</span>
                    </div>
                    <div class="deal-title">${escapeHtml(d.item_name)}</div>
                    <div class="deal-price-row">
                      <span class="deal-price-now">$${d.discounted_price.toFixed(2)}</span>
                      <span class="deal-price-orig">$${d.original_price.toFixed(2)}</span>
                    </div>
                    <div class="deal-meta">🏪 ${escapeHtml(d.store_name)} &bull; 🏷️ ${escapeHtml(d.category)}</div>
                    <div class="deal-card-footer">
                      <span class="expiry-text ${expCls}">${expIcon} ${d.hours_until_expiry.toFixed(1)}h left</span>
                      <button class="btn btn-sm btn-primary-outline inspect-deal-btn" data-deal-id="${d.deal_id}">
                        🔍 Inspect
                      </button>
                    </div>
                  </article>`;
              })
              .join("")}
          </div>`;
  }

  container.innerHTML = `
    <div class="panel-card">
      <div class="toolbar-row">
        <div class="toolbar-group">
          <label>View Mode</label>
          <div class="segmented">
            <button data-feed-mode="cards" class="${store.feedViewMode === "cards" ? "active" : ""}">🛒 Deal Cards</button>
            <button data-feed-mode="chains" class="${store.feedViewMode === "chains" ? "active" : ""}">🔗 Store SLL Chains</button>
          </div>
        </div>

        <div class="toolbar-group">
          <label>Sorting Algorithm</label>
          <div class="segmented">
            <button data-sort-algo="Merge Sort" class="${store.sortAlgo === "Merge Sort" ? "active" : ""}">Merge Sort</button>
            <button data-sort-algo="Quick Sort" class="${store.sortAlgo === "Quick Sort" ? "active" : ""}">Quick Sort</button>
            <button data-sort-algo="Compare Both" class="${store.sortAlgo === "Compare Both" ? "active" : ""}">⚖️ Compare Both</button>
          </div>
        </div>

        <div class="toolbar-group">
          <label>Sort By</label>
          <select id="feedCriterionSelect">
            <option value="discount_percent" ${store.sortCriterion === "discount_percent" ? "selected" : ""}>Highest Discount %</option>
            <option value="hours_until_expiry" ${store.sortCriterion === "hours_until_expiry" ? "selected" : ""}>Fewest Hours Left</option>
            <option value="discounted_price" ${store.sortCriterion === "discounted_price" ? "selected" : ""}>Lowest Price ($)</option>
          </select>
        </div>

        <div class="toolbar-group">
          <label>Store</label>
          <select id="feedStoreSelect">
            <option value="All Stores">All Stores</option>
            ${s.stores
              .map(
                (stName) =>
                  `<option value="${escapeHtml(stName)}" ${store.storeFilter === stName ? "selected" : ""}>${escapeHtml(stName)}</option>`
              )
              .join("")}
          </select>
        </div>

        <div class="toolbar-group">
          <label>Category</label>
          <select id="feedCategorySelect">
            <option value="All Categories">All Categories</option>
            ${s.categories
              .map(
                (cat) =>
                  `<option value="${escapeHtml(cat)}" ${store.categoryFilter === cat ? "selected" : ""}>${escapeHtml(cat)}</option>`
              )
              .join("")}
          </select>
        </div>
      </div>

      ${
        p.mode === "single"
          ? `<div class="metrics-strip" style="margin-top:12px;">
              <div class="metric-box"><div class="metric-box-label">Algorithm</div><div class="metric-box-val" style="font-size:0.95rem;">${escapeHtml(primary.algorithm)}</div></div>
              <div class="metric-box"><div class="metric-box-label">Deals Ranked</div><div class="metric-box-val">${deals.length}</div></div>
              <div class="metric-box"><div class="metric-box-label">Comparisons</div><div class="metric-box-val">${primary.comparisons}</div></div>
              <div class="metric-box"><div class="metric-box-label">${store.sortAlgo === "Quick Sort" ? "In-Place Swaps" : "Merge Writes"}</div><div class="metric-box-val">${primary.swaps_or_writes}</div></div>
              <div class="metric-box"><div class="metric-box-label">Execution Time</div><div class="metric-box-val">${primary.elapsed_us} µs</div></div>
            </div>`
          : ""
      }
    </div>

    ${compareHtml}
    ${bodyHtml}
  `;

  // Wire controls
  container.querySelectorAll("[data-feed-mode]").forEach((btn) => {
    btn.addEventListener("click", () => {
      store.feedViewMode = btn.dataset.feedMode;
      drawFeedView(container);
    });
  });

  container.querySelectorAll("[data-sort-algo]").forEach((btn) => {
    btn.addEventListener("click", () => {
      store.sortAlgo = btn.dataset.sortAlgo;
      fetchAndRenderFeed(container, true);
    });
  });

  document.getElementById("feedCriterionSelect").addEventListener("change", (e) => {
    store.sortCriterion = e.target.value;
    fetchAndRenderFeed(container, true);
  });
  document.getElementById("feedStoreSelect").addEventListener("change", (e) => {
    store.storeFilter = e.target.value;
    fetchAndRenderFeed(container, true);
  });
  document.getElementById("feedCategorySelect").addEventListener("change", (e) => {
    store.categoryFilter = e.target.value;
    fetchAndRenderFeed(container, true);
  });

  container.querySelectorAll(".inspect-deal-btn").forEach((btn) => {
    btn.addEventListener("click", () => inspectDealById(Number(btn.dataset.dealId)));
  });
}

// ---------------------------------------------------------------------------
// View 2: Urgent Flash Ring (Circular Linked List)
// ---------------------------------------------------------------------------

function renderUrgentRingView(container) {
  const ticker = store.engineState.urgent_ticker;
  const ring = ticker.ring;

  container.innerHTML = `
    <div class="panel-card">
      <div class="panel-header">
        <h3>🔁 Live Circular Linked List Ring (<code>UrgentAlertTicker</code>)</h3>
        <div style="display:flex;gap:8px;align-items:center;">
          <span class="badge badge-success">tail.next === head: ${ticker.valid}</span>
          <button class="btn btn-sm btn-primary" id="ringStepNextBtn" ${ring.length === 0 ? "disabled" : ""}>
            ⏭ Step current = current.next (O(1))
          </button>
        </div>
      </div>
      <div class="svg-stage">${renderCircularRingSVG(ring)}</div>
      <p style="margin:8px 0 0;font-size:0.78rem;color:var(--text-secondary);">
        Click any node on the ring to push it onto <code>BrowsingHistory</code> (DLL), or click <strong>Step</strong> repeatedly to watch the cursor cross the red dashed <code>tail.next ↻ head</code> pointer seamlessly.
      </p>
    </div>

    <div class="panel-card">
      <div class="panel-header">
        <h3>📋 Urgent Ring Membership Table (${ring.length} Deals &le; 1.0h)</h3>
      </div>
      <div class="data-table-wrap">
        <table class="data-table">
          <thead>
            <tr><th>Position</th><th>Deal ID</th><th>Item</th><th>Store</th><th>Discount</th><th>Price</th><th>Expires</th><th>Action</th></tr>
          </thead>
          <tbody>
            ${
              ring.length === 0
                ? `<tr><td colspan="8" style="text-align:center;color:var(--text-muted);">No urgent deals currently in the ring.</td></tr>`
                : ring
                    .map((r, i) => {
                      const d = r.deal;
                      const role =
                        i === 0 && i === ring.length - 1
                          ? "HEAD / TAIL"
                          : i === 0
                            ? "HEAD"
                            : i === ring.length - 1
                              ? "TAIL"
                              : `Node ${i + 1}`;
                      return `
                        <tr style="${r.is_current ? "background:var(--accent-blue-soft);" : ""}">
                          <td><strong>${r.is_current ? "★ " : ""}${role}</strong></td>
                          <td><code>#${d.deal_id}</code></td>
                          <td>${escapeHtml(d.item_name)}</td>
                          <td>${escapeHtml(d.store_name)}</td>
                          <td><span class="badge badge-success">${d.discount_percent.toFixed(0)}% OFF</span></td>
                          <td><strong>$${d.discounted_price.toFixed(2)}</strong></td>
                          <td class="expiry-text urgent">🔥 ${d.hours_until_expiry.toFixed(1)}h</td>
                          <td><button class="btn btn-sm btn-primary-outline ring-inspect-btn" data-deal-id="${d.deal_id}">🔍 Inspect</button></td>
                        </tr>`;
                    })
                    .join("")
            }
          </tbody>
        </table>
      </div>
    </div>
  `;

  const stepBtn = document.getElementById("ringStepNextBtn");
  if (stepBtn) {
    stepBtn.addEventListener("click", handleTickerNext);
  }
  container.querySelectorAll(".cll-node-g, .ring-inspect-btn").forEach((el) => {
    el.addEventListener("click", () => inspectDealById(Number(el.dataset.dealId)));
  });
}

// ---------------------------------------------------------------------------
// View 3: Deal ID Search Arena & DealBST Tree (Linear + Binary + BST)
// ---------------------------------------------------------------------------

async function runSearchAndRender(container, dealId) {
  store.searchTargetId = Number(dealId);
  const res = await api.searchDeal(store.searchTargetId);
  store.lastSearchPayload = res;
  store.engineState = res.state;
  renderGlobalChrome();
  drawSearchView(container);
}

function drawSearchView(container) {
  const s = store.engineState;
  const bst = s.bst;
  const res = store.lastSearchPayload;
  const inorder = bst.inorder;
  const minId = inorder.length ? inorder[0].deal_id : 104;
  const maxId = inorder.length ? inorder[inorder.length - 1].deal_id : 198;
  const rootId = bst.root_id || 150;

  const renderTrace = (ids, hitId) =>
    ids.length === 0
      ? `<span class="empty-hint">(none)</span>`
      : ids
          .slice(0, 14)
          .map(
            (id) => `<span class="trace-pill ${id === hitId ? "hit" : ""}">#${id}</span>`
          )
          .join("") +
        (ids.length > 14 ? `<span class="trace-pill">+${ids.length - 14} more</span>` : "");

  let raceHtml = "";
  if (res) {
    const found = res.bst.found_deal;
    const hitId = found ? found.deal_id : null;
    const statusBar = found
      ? `<div style="display:flex;justify-content:space-between;align-items:center;gap:10px;background:var(--accent-emerald-soft);border:1px solid var(--accent-emerald);padding:10px 14px;border-radius:9px;">
          <div>✅ Found <strong>#${found.deal_id} ${escapeHtml(found.item_name)}</strong> — <strong>${found.discount_percent.toFixed(0)}% OFF</strong> ($${found.discounted_price.toFixed(2)}) at ${escapeHtml(found.store_name)} (${found.hours_until_expiry.toFixed(1)}h left)</div>
          <button class="btn btn-sm btn-primary" id="searchFoundInspectBtn">🔍 Inspect (DLL)</button>
        </div>`
      : `<div style="background:var(--accent-amber-soft);border:1px solid var(--accent-amber);padding:10px 14px;border-radius:9px;">
          ❌ Deal ID <code>#${res.target_id}</code> not found across active deals (expired or nonexistent).
        </div>`;

    raceHtml = `
      ${statusBar}
      <div class="race-grid-3">
        <div class="race-card">
          <h4>1. Linear Search <span class="badge badge-warning">O(n)</span></h4>
          <div class="metric-box"><div class="metric-box-label">Comparisons</div><div class="metric-box-val">${res.linear.comparisons}</div></div>
          <div style="font-size:0.75rem;color:var(--text-secondary);">Latency: ${res.linear.elapsed_us} µs · Prep Sort: 0</div>
          <div class="mini-label">Visited IDs</div>
          <div class="trace-pills">${renderTrace(res.linear.visited_ids, hitId)}</div>
        </div>
        <div class="race-card">
          <h4>2. Binary Search <span class="badge badge-info">O(log n)</span></h4>
          <div class="metric-box"><div class="metric-box-label">Search Comps (+${res.binary.prep_comparisons} sort prep)</div><div class="metric-box-val">${res.binary.comparisons}</div></div>
          <div style="font-size:0.75rem;color:var(--text-secondary);">Latency: ${res.binary.elapsed_us} µs · Custom Merge Sort Prep</div>
          <div class="mini-label">Midpoint Probes</div>
          <div class="trace-pills">${renderTrace(res.binary.visited_ids, hitId)}</div>
        </div>
        <div class="race-card">
          <h4>3. DealBST Search <span class="badge badge-success">O(log n) avg</span></h4>
          <div class="metric-box"><div class="metric-box-label">Tree Comps (0 re-sort)</div><div class="metric-box-val">${res.bst.comparisons}</div></div>
          <div style="font-size:0.75rem;color:var(--text-secondary);">Latency: ${res.bst.elapsed_us} µs · Tree Height: h=${bst.height}</div>
          <div class="mini-label">Root → Target Path</div>
          <div class="trace-pills">${renderTrace(res.bst.visited_ids, hitId)}</div>
        </div>
      </div>
    `;
  }

  const highlightIds = res ? res.bst.visited_ids : [];

  container.innerHTML = `
    <div class="panel-card" style="display:flex;flex-direction:column;gap:12px;">
      <div class="toolbar-row" style="justify-content:space-between;">
        <div class="toolbar-row">
          <div class="toolbar-group">
            <label>Target Deal ID</label>
            <input id="searchIdInput" type="number" min="1" value="${store.searchTargetId}" style="width:130px;" />
          </div>
          <button id="runSearchBtn" class="btn btn-primary" style="margin-top:16px;">🚀 Run 3-Way Search Race</button>
        </div>
        <div style="display:flex;gap:6px;flex-wrap:wrap;margin-top:16px;">
          <button class="btn btn-sm btn-secondary quick-id-btn" data-id="${rootId}">Root #${rootId}</button>
          <button class="btn btn-sm btn-secondary quick-id-btn" data-id="${minId}">Min #${minId}</button>
          <button class="btn btn-sm btn-secondary quick-id-btn" data-id="${maxId}">Max #${maxId}</button>
          <button class="btn btn-sm btn-secondary quick-id-btn" data-id="999">Miss #999</button>
        </div>
      </div>
      ${raceHtml}
    </div>

    <div class="panel-card">
      <div class="panel-header">
        <h3>🌳 Live Interactive <code>DealBST</code> Diagram (Click any node to search it)</h3>
        <div style="display:flex;gap:8px;">
          <span class="badge badge-info">Nodes: ${bst.size}</span>
          <span class="badge badge-purple">Height: h=${bst.height}</span>
          <span class="badge badge-success">Root: #${bst.root_id ?? "None"}</span>
        </div>
      </div>
      <div class="svg-stage">${renderBSTSVG(bst, highlightIds)}</div>
    </div>

    <div class="panel-card">
      <div class="panel-header">
        <h3>📑 <code>DealBST.inorder_traversal()</code> — Naturally Sorted by <code>deal_id</code> Ascending</h3>
      </div>
      <div class="data-table-wrap">
        <table class="data-table">
          <thead>
            <tr><th>BST Key (ID)</th><th>Item Name</th><th>Store</th><th>Category</th><th>Discount</th><th>Clearance</th><th>Expires</th></tr>
          </thead>
          <tbody>
            ${inorder
              .map(
                (d) => `
                <tr>
                  <td><code>#${d.deal_id}</code></td>
                  <td>${escapeHtml(d.item_name)}</td>
                  <td>${escapeHtml(d.store_name)}</td>
                  <td>${escapeHtml(d.category)}</td>
                  <td>${d.discount_percent.toFixed(1)}%</td>
                  <td><strong>$${d.discounted_price.toFixed(2)}</strong></td>
                  <td>${d.hours_until_expiry.toFixed(1)}h</td>
                </tr>`
              )
              .join("")}
          </tbody>
        </table>
      </div>
    </div>
  `;

  document.getElementById("runSearchBtn").addEventListener("click", () => {
    const val = Number(document.getElementById("searchIdInput").value);
    if (val > 0) runSearchAndRender(container, val);
  });
  container.querySelectorAll(".quick-id-btn").forEach((btn) => {
    btn.addEventListener("click", () => runSearchAndRender(container, Number(btn.dataset.id)));
  });
  container.querySelectorAll(".bst-node-g").forEach((node) => {
    node.addEventListener("click", () => runSearchAndRender(container, Number(node.dataset.dealId)));
  });
  const inspBtn = document.getElementById("searchFoundInspectBtn");
  if (inspBtn && res && res.bst.found_deal) {
    inspBtn.addEventListener("click", () => inspectDealById(res.bst.found_deal.deal_id));
  }
}

// ---------------------------------------------------------------------------
// View 4: Nearby Store Network (Adjacency-List Graph + BFS Hops)
// ---------------------------------------------------------------------------

async function runBfsAndRender(container) {
  const validOrigins = [...store.engineState.stores, ...store.engineState.malls];
  if (validOrigins.length > 0 && !validOrigins.includes(store.bfsOrigin)) {
    store.bfsOrigin = validOrigins[0];
  }
  const res = await api.runBfs({
    origin_name: store.bfsOrigin,
    max_hops: store.bfsMaxHops,
    include_category_bridges: store.bfsIncludeCategory,
    category_filter: store.bfsCategoryFilter,
  });
  store.lastBfsPayload = res.bfs;
  store.engineState = res.state;
  renderGlobalChrome();
  drawNetworkView(container);
}

function drawNetworkView(container) {
  const s = store.engineState;
  const bfs = store.lastBfsPayload;
  const origins = [...s.stores, ...s.malls];

  container.innerHTML = `
    <div class="panel-card">
      <div class="toolbar-row">
        <div class="toolbar-group">
          <label>Starting Store or Mall</label>
          <select id="bfsOriginSelect">
            ${origins
              .map(
                (o) =>
                  `<option value="${escapeHtml(o)}" ${store.bfsOrigin === o ? "selected" : ""}>${escapeHtml(o)}</option>`
              )
              .join("")}
          </select>
        </div>

        <div class="toolbar-group">
          <label>Max BFS Hops: <strong>${store.bfsMaxHops}</strong></label>
          <input id="bfsHopsInput" type="range" min="1" max="4" value="${store.bfsMaxHops}" />
        </div>

        <div class="toolbar-group">
          <label>Filter Stores by Category</label>
          <select id="bfsCatSelect">
            <option value="All Categories">All Categories</option>
            ${s.categories
              .map(
                (c) =>
                  `<option value="${escapeHtml(c)}" ${store.bfsCategoryFilter === c ? "selected" : ""}>${escapeHtml(c)}</option>`
              )
              .join("")}
          </select>
        </div>

        <label style="display:flex;align-items:center;gap:6px;margin-top:16px;font-size:0.80rem;cursor:pointer;">
          <input id="bfsCatBridgeCheck" type="checkbox" ${store.bfsIncludeCategory ? "checked" : ""} />
          Include Category Affinity Bridges (Store ↔ Category ↔ Store)
        </label>
      </div>

      ${
        bfs
          ? `<div class="metrics-strip" style="margin-top:12px;">
              <div class="metric-box"><div class="metric-box-label">Vertices Visited</div><div class="metric-box-val">${bfs.vertices_visited} / ${s.graph.vertex_count}</div></div>
              <div class="metric-box"><div class="metric-box-label">Edges Explored</div><div class="metric-box-val">${bfs.edges_explored}</div></div>
              <div class="metric-box"><div class="metric-box-label">Max Hop Reached</div><div class="metric-box-val">${bfs.max_hop_reached}</div></div>
              <div class="metric-box"><div class="metric-box-label">BFS Latency</div><div class="metric-box-val">${bfs.elapsed_us} µs</div></div>
            </div>`
          : ""
      }
    </div>

    <div class="panel-card">
      <div class="panel-header">
        <h3>🕸️ Hyperlocal Store-Mall-Category Graph (Live BFS Hop Overlay)</h3>
        <span class="badge badge-purple">Custom EdgeNode Adjacency Lists + FIFOQueue</span>
      </div>
      <div class="svg-stage">${renderGraphSVG(s.graph, bfs)}</div>
    </div>

    ${
      bfs && bfs.hop_groups.length > 0
        ? bfs.hop_groups
            .map(
              (group) => `
              <div class="panel-card">
                <div class="panel-header">
                  <h3>📍 ${group.hop === 1 ? "1 Hop Away" : `${group.hop} Hops Away`}</h3>
                  <span class="badge badge-info">${group.nodes.length} discovered</span>
                </div>
                <div class="hop-grid">
                  ${group.nodes
                    .map((n) => {
                      const icon =
                        n.vertex_type === "STORE" ? "🏪" : n.vertex_type === "MALL" ? "🏬" : "🏷️";
                      const dealInfo =
                        n.vertex_type === "STORE"
                          ? `<span class="badge badge-success">${s.store_counts[n.name] ?? 0} live deals</span>`
                          : `<span class="badge badge-purple">${n.vertex_type}</span>`;
                      return `
                        <div class="hop-node-card">
                          <div style="display:flex;justify-content:space-between;align-items:center;gap:6px;">
                            <strong>${icon} ${escapeHtml(n.name)}</strong>
                            ${dealInfo}
                          </div>
                          <div style="font-size:0.75rem;color:var(--text-secondary);">
                            ${escapeHtml(n.zone)} &bull; Via <code>${escapeHtml(n.via_edge_label)}</code>
                          </div>
                          <div class="breadcrumb-box">${n.path_names.map(escapeHtml).join(" → ")}</div>
                        </div>`;
                    })
                    .join("")}
                </div>
              </div>`
            )
            .join("")
        : `<div class="panel-card empty-hint">No outlets discovered for this filter within ${store.bfsMaxHops} hop(s).</div>`
    }

    <div class="panel-card">
      <div class="panel-header">
        <h3>📜 Explicit Adjacency-List Representation (<code>vertex.adj_head → EdgeNode → NULL</code>)</h3>
      </div>
      <div style="display:flex;flex-direction:column;gap:6px;">
        ${s.graph.vertices
          .map((v) => {
            const chain =
              v.neighbors.length === 0
                ? "NULL"
                : v.neighbors
                    .map(
                      (nb) =>
                        `<span class="ptr-node">${escapeHtml(nb.name)} <small>(${nb.edge_type})</small></span>`
                    )
                    .join(" ⟶ ") + " ⟶ NULL";
            return `<div class="pointer-strip"><strong>[${v.vertex_type}] ${escapeHtml(v.name)}</strong> ⟶ ${chain}</div>`;
          })
          .join("")}
      </div>
    </div>
  `;

  document.getElementById("bfsOriginSelect").addEventListener("change", (e) => {
    store.bfsOrigin = e.target.value;
    runBfsAndRender(container);
  });
  document.getElementById("bfsHopsInput").addEventListener("change", (e) => {
    store.bfsMaxHops = Number(e.target.value);
    runBfsAndRender(container);
  });
  document.getElementById("bfsCatSelect").addEventListener("change", (e) => {
    store.bfsCategoryFilter = e.target.value;
    runBfsAndRender(container);
  });
  document.getElementById("bfsCatBridgeCheck").addEventListener("change", (e) => {
    store.bfsIncludeCategory = e.target.checked;
    runBfsAndRender(container);
  });
}

// ---------------------------------------------------------------------------
// View 5: CLO1 & CLO2 Complexity & Benchmark Lab
// ---------------------------------------------------------------------------

async function runBenchmarksAndRender(container) {
  container.innerHTML = `<div class="panel-card empty-hint" style="padding:28px;text-align:center;">Running pure-Python empirical benchmarks from <code>dsa/benchmarks.py</code>...</div>`;
  const res = await api.runBenchmarks({
    max_lookup_n: store.benchMaxLookupN,
    max_prune_n: store.benchMaxPruneN,
    expired_ratio: store.benchExpiredPct / 100.0,
  });
  store.lastBenchPayload = res;
  drawBenchmarksView(container);
}

function drawBenchmarksView(container) {
  const b = store.lastBenchPayload;
  if (!b) return;

  const lookupX = b.lookup.map((p) => p.n);
  const lookupSeries = [
    { name: "Linear O(n)", color: "var(--accent-red)", values: b.lookup.map((p) => p.linear_comps) },
    { name: "Binary O(log n)", color: "var(--accent-blue)", values: b.lookup.map((p) => p.binary_comps) },
    { name: "DealBST O(log n)", color: "var(--accent-emerald)", values: b.lookup.map((p) => p.bst_comps) },
  ];
  if (store.benchOverlaySort) {
    lookupSeries.push({
      name: "Binary+Sort O(n log n)",
      color: "var(--accent-amber)",
      dashed: true,
      values: b.lookup.map((p) => p.binary_sort_comps),
    });
  }

  const lookupTimeSeries = [
    { name: "Linear (µs)", color: "var(--accent-red)", values: b.lookup.map((p) => p.linear_us) },
    { name: "Binary (µs)", color: "var(--accent-blue)", values: b.lookup.map((p) => p.binary_us) },
    { name: "DealBST (µs)", color: "var(--accent-emerald)", values: b.lookup.map((p) => p.bst_us) },
  ];

  const pruneX = b.pruning.map((p) => p.n);
  const lastP = b.pruning[b.pruning.length - 1];
  const speedup = lastP.sll_us > 0 ? (lastP.array_us / lastP.sll_us).toFixed(1) : "1.0";

  container.innerHTML = `
    <div class="panel-card">
      <div class="panel-header">
        <h3>🧠 CLO1 Justification: Why Linked Lists Outperform Static Arrays for Volatile Deals</h3>
      </div>
      <div class="charts-grid-2">
        <div class="race-card">
          <h4>Static Contiguous Array <span class="badge badge-danger">O(k·n) Shifts</span></h4>
          <p style="margin:0;font-size:0.80rem;color:var(--text-secondary);">
            Deleting each expired deal at index <code>i</code> requires shifting every trailing element left (<code>arr[j] = arr[j+1]</code>). Sweeping <code>k</code> expired items degrades to <code>O(k·n)</code> and sorted arrays require <code>O(n log n)</code> re-sorting on volatile writes.
          </p>
        </div>
        <div class="race-card">
          <h4>ExpiryRadar Pointer Engine <span class="badge badge-success">O(n) · 0 Shifts</span></h4>
          <p style="margin:0;font-size:0.80rem;color:var(--text-secondary);">
            <code>ActiveStoreDeals</code> (SLL) unlinks expired nodes in-place via <code>prev.next = curr.next</code> in <code>O(1)</code> with <strong>0 element shifts</strong>, while <code>DealBST</code> maintains dynamic <code>O(log n)</code> lookup without re-sorting.
          </p>
        </div>
      </div>
    </div>

    <div class="panel-card">
      <div class="toolbar-row">
        <div class="toolbar-group">
          <label>Max Lookup Scale (N)</label>
          <select id="benchLookupSelect">
            <option value="1000" ${store.benchMaxLookupN === 1000 ? "selected" : ""}>1,000 deals</option>
            <option value="1500" ${store.benchMaxLookupN === 1500 ? "selected" : ""}>1,500 deals</option>
            <option value="2500" ${store.benchMaxLookupN === 2500 ? "selected" : ""}>2,500 deals</option>
          </select>
        </div>
        <div class="toolbar-group">
          <label>Max Pruning Scale (N)</label>
          <select id="benchPruneSelect">
            <option value="800" ${store.benchMaxPruneN === 800 ? "selected" : ""}>800 deals</option>
            <option value="1200" ${store.benchMaxPruneN === 1200 ? "selected" : ""}>1,200 deals</option>
            <option value="2000" ${store.benchMaxPruneN === 2000 ? "selected" : ""}>2,000 deals</option>
          </select>
        </div>
        <div class="toolbar-group">
          <label>Expired Ratio: <strong>${store.benchExpiredPct}%</strong></label>
          <input id="benchRatioInput" type="range" min="10" max="50" step="5" value="${store.benchExpiredPct}" />
        </div>
        <label style="display:flex;align-items:center;gap:6px;margin-top:16px;font-size:0.80rem;cursor:pointer;">
          <input id="benchOverlaySortCheck" type="checkbox" ${store.benchOverlaySort ? "checked" : ""} />
          Overlay Binary+Sort Prep Cost
        </label>
        <button id="rerunBenchBtn" class="btn btn-primary" style="margin-top:16px;">▶ Re-Run Benchmarks</button>
      </div>
    </div>

    <div class="panel-card" style="display:flex;flex-direction:column;gap:12px;">
      <div class="panel-header">
        <h3>1️⃣ Lookup Scaling — Linear vs. Binary vs. <code>DealBST</code></h3>
      </div>
      <div class="charts-grid-2">
        <div class="svg-stage">${renderLineChartSVG({
          title: "Average Key Comparisons vs. N",
          xLabel: "Dataset Size (N)",
          yLabel: "Avg Comparisons",
          xValues: lookupX,
          series: lookupSeries,
        })}</div>
        <div class="svg-stage">${renderLineChartSVG({
          title: "Average Lookup Latency (µs) vs. N",
          xLabel: "Dataset Size (N)",
          yLabel: "Latency (µs)",
          xValues: lookupX,
          series: lookupTimeSeries,
        })}</div>
      </div>
      <div class="data-table-wrap">
        <table class="data-table">
          <thead>
            <tr><th>N</th><th>Linear Comps</th><th>Binary Comps</th><th>BST Comps</th><th>Binary+Sort Comps</th><th>Linear (µs)</th><th>Binary (µs)</th><th>BST (µs)</th></tr>
          </thead>
          <tbody>
            ${b.lookup
              .map(
                (p) => `
                <tr>
                  <td><strong>${p.n}</strong></td>
                  <td>${p.linear_comps}</td>
                  <td>${p.binary_comps}</td>
                  <td>${p.bst_comps}</td>
                  <td>${p.binary_sort_comps}</td>
                  <td>${p.linear_us}</td>
                  <td>${p.binary_us}</td>
                  <td>${p.bst_us}</td>
                </tr>`
              )
              .join("")}
          </tbody>
        </table>
      </div>
    </div>

    <div class="panel-card" style="display:flex;flex-direction:column;gap:12px;">
      <div class="panel-header">
        <h3>2️⃣ Expiry Pruning (${store.benchExpiredPct}% Expired) — SLL Unlinking vs. Static Array Shifting</h3>
      </div>
      <div style="background:var(--accent-emerald-soft);border:1px solid var(--accent-emerald);padding:10px 14px;border-radius:9px;font-size:0.83rem;">
        ⚡ At <strong>N = ${lastP.n.toLocaleString()}</strong> (${lastP.expired_count} expired):
        <strong>SLL</strong> performed <strong>${lastP.sll_relinks.toLocaleString()} pointer relinks (0 shifts)</strong> in <code>${lastP.sll_us} µs</code>,
        while <strong>Static Array Shifting</strong> incurred <strong>${lastP.array_shifts.toLocaleString()} element shifts</strong> in <code>${lastP.array_us} µs</code>
        (<strong>~${speedup}× faster</strong> with SLL).
      </div>
      <div class="charts-grid-2">
        <div class="svg-stage">${renderLineChartSVG({
          title: "SLL Relinks O(k) vs. Array Shifts O(k·n)",
          xLabel: "Dataset Size (N)",
          yLabel: "Operations",
          xValues: pruneX,
          series: [
            { name: "Array Shifts", color: "var(--accent-red)", values: b.pruning.map((p) => p.array_shifts) },
            { name: "SLL Relinks", color: "var(--accent-emerald)", values: b.pruning.map((p) => p.sll_relinks) },
          ],
        })}</div>
        <div class="svg-stage">${renderLineChartSVG({
          title: "Expiry Sweep Execution Time (µs)",
          xLabel: "Dataset Size (N)",
          yLabel: "Time (µs)",
          xValues: pruneX,
          series: [
            { name: "Array Shift (µs)", color: "var(--accent-red)", values: b.pruning.map((p) => p.array_us) },
            { name: "SLL Prune (µs)", color: "var(--accent-emerald)", values: b.pruning.map((p) => p.sll_us) },
          ],
        })}</div>
      </div>
      <div class="data-table-wrap">
        <table class="data-table">
          <thead>
            <tr><th>N</th><th>Expired (k)</th><th>SLL Pointer Relinks</th><th>Array Element Shifts</th><th>SLL Time (µs)</th><th>Array Time (µs)</th></tr>
          </thead>
          <tbody>
            ${b.pruning
              .map(
                (p) => `
                <tr>
                  <td><strong>${p.n}</strong></td>
                  <td>${p.expired_count}</td>
                  <td><strong>${p.sll_relinks.toLocaleString()}</strong></td>
                  <td style="color:var(--accent-red);font-weight:700;">${p.array_shifts.toLocaleString()}</td>
                  <td>${p.sll_us}</td>
                  <td>${p.array_us}</td>
                </tr>`
              )
              .join("")}
          </tbody>
        </table>
      </div>
    </div>
  `;

  document.getElementById("benchLookupSelect").addEventListener("change", (e) => {
    store.benchMaxLookupN = Number(e.target.value);
  });
  document.getElementById("benchPruneSelect").addEventListener("change", (e) => {
    store.benchMaxPruneN = Number(e.target.value);
  });
  document.getElementById("benchRatioInput").addEventListener("input", (e) => {
    store.benchExpiredPct = Number(e.target.value);
  });
  document.getElementById("benchOverlaySortCheck").addEventListener("change", (e) => {
    store.benchOverlaySort = e.target.checked;
    drawBenchmarksView(container);
  });
  document.getElementById("rerunBenchBtn").addEventListener("click", () => {
    runBenchmarksAndRender(container);
  });
}

// ---------------------------------------------------------------------------
// View Routing & Global Actions
// ---------------------------------------------------------------------------

async function renderActiveView() {
  renderConceptBanner();
  const container = document.getElementById("viewContainer");

  if (store.activeView !== "map") {
    destroyLiveMap();
  }

  if (store.activeView === "overview") {
    renderOverviewView(container);
  } else if (store.activeView === "map") {
    await renderMapView(container);
  } else if (store.activeView === "feed") {
    await fetchAndRenderFeed(container, !store.lastSortPayload);
  } else if (store.activeView === "urgent") {
    renderUrgentRingView(container);
  } else if (store.activeView === "search") {
    if (!store.lastSearchPayload) {
      await runSearchAndRender(container, store.engineState.bst.root_id || 150);
    } else {
      drawSearchView(container);
    }
  } else if (store.activeView === "network") {
    if (!store.lastBfsPayload) {
      await runBfsAndRender(container);
    } else {
      drawNetworkView(container);
    }
  } else if (store.activeView === "benchmarks") {
    if (!store.lastBenchPayload) {
      await runBenchmarksAndRender(container);
    } else {
      drawBenchmarksView(container);
    }
  }
}

async function scanNeighborhoodAt(lat, lon, forceRefresh = false, jumpToMap = false) {
  if (store.isScanning) return;
  store.isScanning = true;
  store.scanStatusText = `Scanning real stores within 1,500m of (${lat.toFixed(4)}, ${lon.toFixed(4)}) via OpenStreetMap & generating clearance deals via OpenRouter AI...`;
  if (jumpToMap && store.activeView !== "map") {
    switchView("map");
  } else {
    renderActiveView();
  }

  try {
    const walkingRadius = store.engineState?.live_geo?.walking_radius_m || 450;
    const res = await api.scanLocation({
      lat,
      lon,
      radius_m: 1500,
      walking_radius_m: walkingRadius,
      force_refresh: forceRefresh,
    });
    store.engineState = res.state;
    store.lastSortPayload = null;
    store.lastSearchPayload = null;
    store.lastBfsPayload = null;
    store.storeFilter = "All Stores";
    store.categoryFilter = "All Categories";
    if (res.state.stores.length > 0) {
      store.bfsOrigin = res.state.stores[0];
    }
    store.isScanning = false;
    store.scanStatusText = "";
    renderGlobalChrome();
    await renderActiveView();
    showToast(
      `📍 <strong>Live Scan Complete:</strong> ${res.summary.stores_loaded} venues (${escapeHtml(res.summary.map_source)}) · ` +
        `${res.summary.deals_loaded} deals (${escapeHtml(res.summary.ai_source)}) · ${res.summary.urgent_count} urgent ≤ 1h`
    );
  } catch (err) {
    store.isScanning = false;
    store.scanStatusText = "";
    renderActiveView();
    showToast(`Live scan error: ${err.message}`, "error");
  }
}

function requestBrowserGpsAndScan({ switchToMap = true, silentIfDenied = false } = {}) {
  if (!("geolocation" in navigator)) {
    if (!silentIfDenied) {
      showToast("Browser GPS unavailable — click anywhere on the Live Street Map to scan a neighborhood.", "warn");
    }
    return;
  }

  showToast("📍 Requesting your browser location to scan real nearby stores...", "warn");
  navigator.geolocation.getCurrentPosition(
    (pos) => {
      scanNeighborhoodAt(pos.coords.latitude, pos.coords.longitude, false, switchToMap);
    },
    (err) => {
      if (!silentIfDenied) {
        showToast(
          `Location permission skipped (${err.message}). Open <strong>Live Street Map</strong> and click anywhere to scan!`,
          "warn"
        );
      }
    },
    { enableHighAccuracy: true, timeout: 10000, maximumAge: 60000 }
  );
}

function switchView(viewName) {
  store.activeView = viewName;
  document.querySelectorAll("#mainNav .nav-item").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.view === viewName);
  });
  renderActiveView();
}

async function inspectDealById(dealId) {
  try {
    const res = await api.visitDeal(dealId);
    store.engineState = res.state;
    renderGlobalChrome();
    const truncNote = res.truncated > 0 ? ` (severed ${res.truncated} forward node(s))` : "";
    showToast(`🧭 Pushed <strong>#${dealId}</strong> onto Browsing History DLL in O(1)${truncNote}`);
  } catch (err) {
    showToast(err.message, "error");
  }
}

async function handleTickerNext() {
  try {
    const res = await api.stepTicker();
    store.engineState = res.state;
    renderGlobalChrome();
    if (store.activeView === "urgent") {
      renderUrgentRingView(document.getElementById("viewContainer"));
    }
    if (res.wrapped) {
      showToast("🔁 Circular Linked List wrapped cleanly via <code>tail.next → head</code>!");
    }
  } catch (err) {
    showToast(err.message, "error");
  }
}

function toggleAutoTicker() {
  const btn = document.getElementById("tickerAutoBtn");
  if (store.autoTickerTimer) {
    clearInterval(store.autoTickerTimer);
    store.autoTickerTimer = null;
    btn.textContent = "▶ Auto";
    btn.classList.remove("active-auto");
  } else {
    store.autoTickerTimer = setInterval(() => {
      if (store.engineState?.urgent_ticker?.size > 0) {
        handleTickerNext();
      }
    }, 3000);
    btn.textContent = "⏸ Auto";
    btn.classList.add("active-auto");
  }
}

async function handleAdvanceHour() {
  try {
    const res = await api.advanceTime(1.0);
    store.engineState = res.state;
    store.lastSortPayload = null;
    const rep = res.report;
    renderGlobalChrome();
    await renderActiveView();
    showToast(
      `⏩ <strong>+1.0h Simulated:</strong> Pruned <strong>${rep.pruned_deals.length}</strong> expired deals ` +
        `(${rep.pointer_relinks} SLL relinks, <strong>0 array shifts</strong>) · ` +
        `BST deletions: ${rep.bst_deletions} · Promoted +${rep.newly_urgent_count} to Urgent CLL`,
      "warn"
    );
  } catch (err) {
    showToast(err.message, "error");
  }
}

async function handleResetDemo() {
  try {
    const res = await api.resetDemo();
    store.engineState = res.state;
    store.lastSortPayload = null;
    store.lastSearchPayload = null;
    store.lastBfsPayload = null;
    renderGlobalChrome();
    await renderActiveView();
    showToast("🔄 Reset all 5 DSA structures to the 24-deal multi-wave seed dataset.");
  } catch (err) {
    showToast(err.message, "error");
  }
}

// ---------------------------------------------------------------------------
// Modals (Add Deal + Pure dsa/ Source Code Viewer)
// ---------------------------------------------------------------------------

function openAddDealModal() {
  const s = store.engineState;
  const storeSel = document.getElementById("inputStoreName");
  const catSel = document.getElementById("inputCategory");
  storeSel.innerHTML = s.stores
    .map((stName) => `<option value="${escapeHtml(stName)}">${escapeHtml(stName)}</option>`)
    .join("");
  catSel.innerHTML = s.categories
    .map((c) => `<option value="${escapeHtml(c)}">${escapeHtml(c)}</option>`)
    .join("");
  document.getElementById("addDealError").classList.add("hidden");
  document.getElementById("addDealModal").classList.remove("hidden");
}

async function openCodeModal(defaultFile) {
  const s = store.engineState;
  const sel = document.getElementById("codeFileSelect");
  sel.innerHTML = s.dsa_files
    .map(
      (f) =>
        `<option value="${escapeHtml(f.file)}" ${f.file === defaultFile ? "selected" : ""}>${escapeHtml(f.label)}</option>`
    )
    .join("");
  document.getElementById("codeModal").classList.remove("hidden");
  await loadSourceIntoModal(defaultFile || s.dsa_files[0].file);
}

async function loadSourceIntoModal(fname) {
  const pre = document.getElementById("codeViewerPre");
  const meta = document.getElementById("codeFileMeta");
  pre.textContent = "Loading pure Python source...";
  try {
    const data = await api.getSourceFile(fname);
    meta.textContent = `dsa/${data.file} • ${data.line_count} lines`;
    const numbered = data.code
      .split("\n")
      .map((line, i) => `${String(i + 1).padStart(3, " ")} │ ${line}`)
      .join("\n");
    pre.textContent = numbered;
  } catch (err) {
    pre.textContent = `Error: ${err.message}`;
  }
}

// ---------------------------------------------------------------------------
// Bootstrap
// ---------------------------------------------------------------------------

async function bootstrap() {
  initTheme();

  // Top bar & Urgent banner listeners
  document.getElementById("brandHomeBtn").addEventListener("click", () => switchView("overview"));
  document.getElementById("useGpsBtn").addEventListener("click", () =>
    requestBrowserGpsAndScan({ switchToMap: true })
  );
  document.getElementById("themeToggleBtn").addEventListener("click", toggleTheme);
  document.getElementById("advanceHourBtn").addEventListener("click", handleAdvanceHour);
  document.getElementById("openAddDealBtn").addEventListener("click", openAddDealModal);
  document.getElementById("resetDemoBtn").addEventListener("click", handleResetDemo);

  document.getElementById("tickerNextBtn").addEventListener("click", handleTickerNext);
  document.getElementById("tickerAutoBtn").addEventListener("click", toggleAutoTicker);
  document.getElementById("tickerInspectBtn").addEventListener("click", () => {
    const curr = store.engineState?.urgent_ticker?.current;
    if (curr) inspectDealById(curr.deal_id);
  });
  document.getElementById("tickerViewRingBtn").addEventListener("click", () => switchView("urgent"));

  // Sidebar navigation
  document.querySelectorAll("#mainNav .nav-item").forEach((btn) => {
    btn.addEventListener("click", () => switchView(btn.dataset.view));
  });

  // Right panel DLL history controls
  document.getElementById("dllBackBtn").addEventListener("click", async () => {
    const res = await api.historyBack();
    store.engineState = res.state;
    renderGlobalChrome();
  });
  document.getElementById("dllForwardBtn").addEventListener("click", async () => {
    const res = await api.historyForward();
    store.engineState = res.state;
    renderGlobalChrome();
  });
  document.getElementById("dllClearBtn").addEventListener("click", async () => {
    const res = await api.historyClear();
    store.engineState = res.state;
    renderGlobalChrome();
  });

  document.getElementById("openCodeModalBtn").addEventListener("click", () => {
    openCodeModal(VIEW_META[store.activeView].file);
  });

  // Modal close buttons & backdrop clicks
  document.querySelectorAll(".modal-close").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.getElementById(btn.dataset.close).classList.add("hidden");
    });
  });
  document.querySelectorAll(".modal-backdrop").forEach((bd) => {
    bd.addEventListener("click", (e) => {
      if (e.target === bd) bd.classList.add("hidden");
    });
  });

  document.getElementById("codeFileSelect").addEventListener("change", (e) => {
    loadSourceIntoModal(e.target.value);
  });

  // Add Deal Form
  const hoursInput = document.getElementById("inputHoursLeft");
  hoursInput.addEventListener("input", () => {
    document.getElementById("hoursRangeLabel").textContent = `${Number(hoursInput.value).toFixed(1)}h`;
  });

  document.getElementById("addDealForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const errBox = document.getElementById("addDealError");
    errBox.classList.add("hidden");

    const orig = Number(document.getElementById("inputOrigPrice").value);
    const disc = Number(document.getElementById("inputDiscPrice").value);
    if (disc > orig) {
      errBox.textContent = "Clearance price cannot exceed original price.";
      errBox.classList.remove("hidden");
      return;
    }

    try {
      const res = await api.addDeal({
        item_name: document.getElementById("inputItemName").value.trim(),
        store_name: document.getElementById("inputStoreName").value,
        category: document.getElementById("inputCategory").value,
        original_price: orig,
        discounted_price: disc,
        hours_until_expiry: Number(hoursInput.value),
      });
      store.engineState = res.state;
      store.lastSortPayload = null;
      document.getElementById("addDealModal").classList.add("hidden");
      document.getElementById("addDealForm").reset();
      document.getElementById("hoursRangeLabel").textContent = "0.6h";
      renderGlobalChrome();
      await renderActiveView();
      showToast(`✅ ${escapeHtml(res.summary)}`);
    } catch (err) {
      errBox.textContent = err.message;
      errBox.classList.remove("hidden");
    }
  });

  // Initial state hydration + automatic live GPS prompt on startup
  try {
    store.engineState = await api.getState();
    renderGlobalChrome();
    await renderActiveView();
    if (!store.engineState.live_geo.is_live_mode) {
      // Prompt user's browser to share their live GPS location on startup
      setTimeout(() => {
        requestBrowserGpsAndScan({ switchToMap: true, silentIfDenied: false });
      }, 350);
    }
  } catch (err) {
    showToast(`Failed to connect to server.py: ${err.message}`, "error");
  }
}

bootstrap();
