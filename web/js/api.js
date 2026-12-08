/**
 * Typed REST JSON API client for ExpiryRadar's pure-Python server.py backend.
 */

async function requestJson(url, options = {}) {
  const resp = await fetch(url, {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  });
  const data = await resp.json();
  if (!resp.ok) {
    throw new Error(data.error || `Request failed (${resp.status})`);
  }
  return data;
}

export const api = {
  getState: () => requestJson("/api/state"),

  sortFeed: (payload) =>
    requestJson("/api/sort", { method: "POST", body: JSON.stringify(payload) }),

  searchDeal: (dealId) =>
    requestJson("/api/search", {
      method: "POST",
      body: JSON.stringify({ deal_id: Number(dealId) }),
    }),

  advanceTime: (hours = 1.0) =>
    requestJson("/api/advance-time", {
      method: "POST",
      body: JSON.stringify({ hours }),
    }),

  addDeal: (payload) =>
    requestJson("/api/add-deal", { method: "POST", body: JSON.stringify(payload) }),

  stepTicker: () =>
    requestJson("/api/ticker/next", { method: "POST", body: "{}" }),

  visitDeal: (dealId) =>
    requestJson("/api/history/visit", {
      method: "POST",
      body: JSON.stringify({ deal_id: Number(dealId) }),
    }),

  historyBack: () =>
    requestJson("/api/history/back", { method: "POST", body: "{}" }),

  historyForward: () =>
    requestJson("/api/history/forward", { method: "POST", body: "{}" }),

  historyClear: () =>
    requestJson("/api/history/clear", { method: "POST", body: "{}" }),

  runBfs: (payload) =>
    requestJson("/api/bfs", { method: "POST", body: JSON.stringify(payload) }),

  runBenchmarks: (payload) =>
    requestJson("/api/benchmarks", { method: "POST", body: JSON.stringify(payload) }),

  getSourceFile: (file) =>
    requestJson(`/api/source?file=${encodeURIComponent(file)}`),

  resetDemo: () =>
    requestJson("/api/reset", { method: "POST", body: "{}" }),

  scanLocation: (payload) =>
    requestJson("/api/scan-location", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  rebuildGraph: (walkingRadiusM) =>
    requestJson("/api/rebuild-graph", {
      method: "POST",
      body: JSON.stringify({ walking_radius_m: Number(walkingRadiusM) }),
    }),
};
