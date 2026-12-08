/**
 * Interactive Live Street Map renderer using Leaflet.js + OpenStreetMap tiles
 * (with automatic offline SVG coordinate fallback if CDN tiles are unavailable).
 *
 * Features:
 * - Blue live user GPS pin + 1,500 m scan radius circle
 * - Click anywhere on the street map to relocate pin and re-scan that neighborhood
 * - Color-coded BFS Hop markers:
 *     Red = BFS Origin | Green = 1 Hop | Orange = 2 Hops | Purple = 3+ Hops | Slate = Beyond Walk Radius
 * - Optional street-overlay polylines showing active StoreNetworkGraph walking edges (<= walking_radius_m)
 * - Popup buttons to run BFS from any store or inspect its deals
 */

import { escapeHtml } from "./diagrams.js";

let leafletMap = null;
let leafletLayers = null;

export function destroyLiveMap() {
  if (leafletMap) {
    leafletMap.remove();
    leafletMap = null;
    leafletLayers = null;
  }
}

function getMarkerColor(storeName, bfsResult) {
  if (!bfsResult) return "#10b981";
  if (storeName === bfsResult.origin_name) return "#ef4444";
  for (const grp of bfsResult.hop_groups || []) {
    for (const n of grp.nodes || []) {
      if (n.name === storeName) {
        if (grp.hop === 1) return "#10b981";
        if (grp.hop === 2) return "#f59e0b";
        return "#8b5cf6";
      }
    }
  }
  return "#64748b";
}

function getHopLabel(storeName, bfsResult) {
  if (!bfsResult) return "Active Store";
  if (storeName === bfsResult.origin_name) return "BFS Origin";
  for (const grp of bfsResult.hop_groups || []) {
    for (const n of grp.nodes || []) {
      if (n.name === storeName) {
        return grp.hop === 1 ? "1 Hop Away" : `${grp.hop} Hops Away`;
      }
    }
  }
  return "Outside Current Walking Graph";
}

function renderOfflineCoordMapFallback(container, engineState, bfsResult) {
  const geo = engineState.live_geo;
  const stores = geo.stores || [];
  const width = 760;
  const height = 380;

  const allLats = [geo.user_lat, ...stores.map((s) => s.lat)];
  const allLons = [geo.user_lon, ...stores.map((s) => s.lon)];
  const minLat = Math.min(...allLats) - 0.002;
  const maxLat = Math.max(...allLats) + 0.002;
  const minLon = Math.min(...allLons) - 0.002;
  const maxLon = Math.max(...allLons) + 0.002;

  const mapX = (lon) => 45 + ((lon - minLon) / Math.max(0.0001, maxLon - minLon)) * (width - 90);
  const mapY = (lat) => height - 45 - ((lat - minLat) / Math.max(0.0001, maxLat - minLat)) * (height - 90);

  const byName = new Map();
  stores.forEach((s) => byName.set(s.name, s));

  let lines = "";
  (engineState.graph.edges || []).forEach((e) => {
    if (e.edge_type !== "WALKING") return;
    const a = byName.get(e.a);
    const b = byName.get(e.b);
    if (!a || !b) return;
    lines += `<line x1="${mapX(a.lon).toFixed(1)}" y1="${mapY(a.lat).toFixed(1)}"
                    x2="${mapX(b.lon).toFixed(1)}" y2="${mapY(b.lat).toFixed(1)}"
                    stroke="var(--accent-blue)" stroke-width="2" stroke-dasharray="4 3" opacity="0.7" />`;
  });

  const ux = mapX(geo.user_lon);
  const uy = mapY(geo.user_lat);
  let pins = `
    <circle cx="${ux.toFixed(1)}" cy="${uy.toFixed(1)}" r="9" fill="#2563eb" stroke="#ffffff" stroke-width="2.5" />
    <text x="${ux.toFixed(1)}" y="${(uy - 13).toFixed(1)}" text-anchor="middle" fill="var(--text-primary)" font-size="10" font-weight="800">YOU</text>
  `;

  stores.forEach((st) => {
    const x = mapX(st.lon);
    const y = mapY(st.lat);
    const color = getMarkerColor(st.name, bfsResult);
    pins += `
      <circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="7" fill="${color}" stroke="#ffffff" stroke-width="1.8">
        <title>${escapeHtml(st.name)} (${Math.round(st.distance_from_user_m)}m)</title>
      </circle>
      <text x="${x.toFixed(1)}" y="${(y + 18).toFixed(1)}" text-anchor="middle" fill="var(--text-secondary)" font-size="9">
        ${escapeHtml(st.name.slice(0, 14))}
      </text>
    `;
  });

  container.innerHTML = `
    <div style="padding:10px;text-align:center;">
      <div style="font-size:0.78rem;color:var(--text-secondary);margin-bottom:6px;">
        Offline Coordinate Map Preview (Leaflet street tiles unavailable without internet)
      </div>
      <svg viewBox="0 0 ${width} ${height}" width="100%" height="${height}">
        ${lines}
        ${pins}
      </svg>
    </div>
  `;
}

export function mountOrUpdateLiveMap(containerId, {
  engineState,
  bfsResult,
  showEdges = true,
  onMapClick,
  onSelectOrigin,
  onFilterStore,
}) {
  const container = document.getElementById(containerId);
  if (!container) return;

  if (typeof window.L === "undefined") {
    destroyLiveMap();
    renderOfflineCoordMapFallback(container, engineState, bfsResult);
    return;
  }

  const L = window.L;
  const geo = engineState.live_geo;
  const stores = geo.stores || [];

  // Re-initialize Leaflet instance cleanly when container DOM was replaced
  destroyLiveMap();
  leafletMap = L.map(container, {
    center: [geo.user_lat, geo.user_lon],
    zoom: 15,
    zoomControl: true,
  });

  L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
    maxZoom: 19,
    attribution: "&copy; OpenStreetMap contributors",
  }).addTo(leafletMap);

  leafletLayers = L.layerGroup().addTo(leafletMap);

  // 1. Scan radius circle (1,500 m)
  L.circle([geo.user_lat, geo.user_lon], {
    radius: geo.scan_radius_m || 1500,
    color: "#3b82f6",
    weight: 1.5,
    dashArray: "6 6",
    fillColor: "#3b82f6",
    fillOpacity: 0.05,
  }).addTo(leafletLayers);

  // 2. Walking-edge polylines from live StoreNetworkGraph
  const storeByName = new Map();
  stores.forEach((s) => storeByName.set(s.name, s));

  if (showEdges) {
    (engineState.graph.edges || []).forEach((edge) => {
      if (edge.edge_type !== "WALKING") return;
      const a = storeByName.get(edge.a);
      const b = storeByName.get(edge.b);
      if (!a || !b) return;
      L.polyline(
        [
          [a.lat, a.lon],
          [b.lat, b.lon],
        ],
        {
          color: "#3b82f6",
          weight: 2.2,
          opacity: 0.65,
          dashArray: "5 5",
        }
      )
        .bindTooltip(`${edge.a} ↔ ${edge.b} (${edge.label})`, { sticky: true })
        .addTo(leafletLayers);
    });
  }

  // 3. User live GPS pin (Blue)
  const userMarker = L.circleMarker([geo.user_lat, geo.user_lon], {
    radius: 10,
    fillColor: "#2563eb",
    color: "#ffffff",
    weight: 3,
    fillOpacity: 1.0,
  }).addTo(leafletLayers);
  userMarker.bindPopup(
    `<strong>📍 Your Active Location</strong><br/>` +
      `<code>${geo.user_lat.toFixed(5)}, ${geo.user_lon.toFixed(5)}</code><br/>` +
      `<small>Click anywhere on the map to move pin &amp; scan a new neighborhood.</small>`
  );

  // 4. Discovered store markers color-coded by BFS hop distance
  const storeCounts = engineState.store_counts || {};
  stores.forEach((st) => {
    const color = getMarkerColor(st.name, bfsResult);
    const hopLabel = getHopLabel(st.name, bfsResult);
    const dealCount = storeCounts[st.name] ?? 0;

    const marker = L.circleMarker([st.lat, st.lon], {
      radius: st.name === bfsResult?.origin_name ? 11 : 8.5,
      fillColor: color,
      color: "#ffffff",
      weight: 2.2,
      fillOpacity: 0.95,
    }).addTo(leafletLayers);

    const popupDiv = document.createElement("div");
    popupDiv.className = "map-popup-card";
    popupDiv.innerHTML = `
      <div style="font-weight:800;font-size:0.9rem;margin-bottom:3px;">🏪 ${escapeHtml(st.name)}</div>
      <div style="font-size:0.76rem;color:#475569;margin-bottom:4px;">
        Type: <strong>${escapeHtml(st.venue_type)}</strong> &bull; ${Math.round(st.distance_from_user_m)}m away<br/>
        BFS Status: <strong>${escapeHtml(hopLabel)}</strong> &bull; Live Deals: <strong>${dealCount}</strong>
      </div>
      <div style="display:flex;gap:6px;margin-top:6px;">
        <button class="map-pop-btn" data-act="bfs" style="padding:4px 8px;border:none;border-radius:5px;background:#2563eb;color:#fff;font-weight:700;font-size:0.74rem;cursor:pointer;">
          🗺️ BFS From Here
        </button>
        <button class="map-pop-btn" data-act="deals" style="padding:4px 8px;border:1px solid #cbd5e1;border-radius:5px;background:#f8fafc;color:#0f172a;font-weight:700;font-size:0.74rem;cursor:pointer;">
          🛒 View Deals
        </button>
      </div>
    `;

    popupDiv.querySelector('[data-act="bfs"]').addEventListener("click", () => {
      if (onSelectOrigin) onSelectOrigin(st.name);
    });
    popupDiv.querySelector('[data-act="deals"]').addEventListener("click", () => {
      if (onFilterStore) onFilterStore(st.name);
    });

    marker.bindPopup(popupDiv);
    marker.bindTooltip(`${st.name} (${hopLabel} • ${dealCount} deals)`);
  });

  // Fit bounds gently to include user + discovered stores
  if (stores.length > 0) {
    const bounds = L.latLngBounds([[geo.user_lat, geo.user_lon]]);
    stores.forEach((st) => bounds.extend([st.lat, st.lon]));
    leafletMap.fitBounds(bounds.pad(0.14), { maxZoom: 16 });
  }

  // Click anywhere on map to relocate user pin and re-scan
  leafletMap.on("click", (evt) => {
    if (onMapClick) {
      onMapClick(evt.latlng.lat, evt.latlng.lng);
    }
  });

  // Ensure proper tile sizing inside CSS Grid container
  setTimeout(() => {
    if (leafletMap) leafletMap.invalidateSize();
  }, 120);
}
