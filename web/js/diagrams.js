/**
 * Interactive, theme-aware SVG visualizers for ExpiryRadar DSA structures:
 *  - Circular Linked List Ring (UrgentAlertTicker)
 *  - Binary Search Tree (DealBST) with search-path highlighting
 *  - Store-Mall-Category Adjacency-List Graph with BFS Hop rings
 *  - Explicit SLL / DLL HTML pointer chains
 */

export function escapeHtml(str) {
  return String(str)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

/**
 * Render an explicit HTML pointer strip for SLL or DLL chains.
 */
export function renderPointerChainHTML(items, variant = "SLL") {
  if (!items || items.length === 0) {
    return variant === "DLL"
      ? `NULL ⟵ <em>empty</em> ⟶ NULL`
      : `HEAD ⟶ <em>empty</em> ⟶ NULL`;
  }

  const parts = [];
  parts.push(variant === "DLL" ? `<span>NULL</span> ⟵` : `<strong>HEAD</strong> ⟶`);

  items.forEach((entry, idx) => {
    const deal = entry.deal || entry;
    const isCurrent = Boolean(entry.is_current);
    const cls = isCurrent
      ? "ptr-node active"
      : deal.is_urgent
        ? "ptr-node urgent"
        : "ptr-node";
    const star = isCurrent ? "★ " : "";
    parts.push(
      `<span class="${cls}" title="${escapeHtml(deal.item_name)} (${deal.hours_until_expiry.toFixed(1)}h)">` +
        `${star}#${deal.deal_id} (${deal.hours_until_expiry.toFixed(1)}h)</span>`
    );
    if (idx < items.length - 1) {
      parts.push(variant === "DLL" ? "⇄" : "⟶");
    }
  });

  parts.push(`⟶ <span>NULL</span>`);
  return parts.join(" ");
}

/**
 * Render an interactive SVG Circular Linked List Ring showing tail.next -> head.
 */
export function renderCircularRingSVG(ringItems) {
  if (!ringItems || ringItems.length === 0) {
    return `<div class="empty-hint" style="padding:24px;text-align:center;">
      No deals currently in the <code>0 &lt; hours &le; 1.0</code> urgent window.
      Click <strong>⏩ +1 Hour</strong> or add a <code>&le; 1.0h</code> deal to populate the ring.
    </div>`;
  }

  const width = 680;
  const height = 340;
  const cx = width / 2;
  const cy = height / 2;
  const n = ringItems.length;
  const radius = n === 1 ? 0 : Math.min(126, 86 + n * 7);

  const coords = ringItems.map((item, i) => {
    const angle = (2 * Math.PI * i) / n - Math.PI / 2;
    return {
      x: cx + radius * Math.cos(angle),
      y: cy + radius * Math.sin(angle),
      item,
      index: i,
    };
  });

  let edgesSvg = "";
  if (n === 1) {
    // Self-loop arrow for single-node circular linked list
    edgesSvg += `
      <path d="M ${cx + 52} ${cy - 14} C ${cx + 125} ${cy - 75}, ${cx + 125} ${cy + 75}, ${cx + 52} ${cy + 14}"
            fill="none" stroke="var(--accent-red)" stroke-width="2.6" stroke-dasharray="6 4"
            marker-end="url(#arrowRed)" />
      <text x="${cx + 115}" y="${cy + 4}" fill="var(--accent-red)" font-size="11" font-weight="700">
        tail.next ↻ head
      </text>
    `;
  } else {
    for (let i = 0; i < n; i++) {
      const a = coords[i];
      const b = coords[(i + 1) % n];
      const isWrap = i === n - 1;
      const dx = b.x - a.x;
      const dy = b.y - a.y;
      const dist = Math.hypot(dx, dy) || 1;
      const pad = 42;
      const sx = a.x + (dx / dist) * pad;
      const sy = a.y + (dy / dist) * pad;
      const ex = b.x - (dx / dist) * pad;
      const ey = b.y - (dy / dist) * pad;

      // Slight outward curve for visual clarity
      const mx = (sx + ex) / 2 + ((a.y - b.y) / dist) * (isWrap ? 26 : 12);
      const my = (sy + ey) / 2 + ((b.x - a.x) / dist) * (isWrap ? 26 : 12);

      const stroke = isWrap ? "var(--accent-red)" : "var(--accent-blue)";
      const dash = isWrap ? 'stroke-dasharray="6 4"' : "";
      const marker = isWrap ? "url(#arrowRed)" : "url(#arrowBlue)";

      edgesSvg += `<path d="M ${sx.toFixed(1)} ${sy.toFixed(1)} Q ${mx.toFixed(1)} ${my.toFixed(1)} ${ex.toFixed(1)} ${ey.toFixed(1)}"
        fill="none" stroke="${stroke}" stroke-width="${isWrap ? 2.6 : 2}" ${dash} marker-end="${marker}" />`;

      if (isWrap) {
        edgesSvg += `<text x="${(mx - 38).toFixed(1)}" y="${(my - 8).toFixed(1)}"
          fill="var(--accent-red)" font-size="11" font-weight="800">tail.next ↻ head</text>`;
      }
    }
  }

  let nodesSvg = "";
  coords.forEach(({ x, y, item, index }) => {
    const deal = item.deal;
    const isCurr = item.is_current;
    const roleTag =
      index === 0 && index === n - 1
        ? "HEAD / TAIL"
        : index === 0
          ? "HEAD"
          : index === n - 1
            ? "TAIL"
            : `NODE ${index + 1}`;

    const fill = isCurr ? "var(--accent-red)" : "var(--svg-node-fill)";
    const stroke = isCurr ? "#fde047" : "var(--svg-node-stroke)";
    const textFill = isCurr ? "#ffffff" : "var(--svg-node-text)";
    const subFill = isCurr ? "#fef2f2" : "var(--text-secondary)";

    nodesSvg += `
      <g class="cll-node-g" data-deal-id="${deal.deal_id}" style="cursor:pointer;">
        <rect x="${(x - 56).toFixed(1)}" y="${(y - 26).toFixed(1)}" width="112" height="52" rx="10"
              fill="${fill}" stroke="${stroke}" stroke-width="${isCurr ? 3 : 1.5}" />
        <text x="${x.toFixed(1)}" y="${(y - 9).toFixed(1)}" text-anchor="middle"
              fill="${textFill}" font-size="11.5" font-weight="800">
          ${isCurr ? "★ " : ""}#${deal.deal_id} (${deal.hours_until_expiry.toFixed(1)}h)
        </text>
        <text x="${x.toFixed(1)}" y="${(y + 6).toFixed(1)}" text-anchor="middle"
              fill="${subFill}" font-size="9.5">
          ${escapeHtml(deal.item_name.slice(0, 15))}${deal.item_name.length > 15 ? "…" : ""}
        </text>
        <text x="${x.toFixed(1)}" y="${(y + 20).toFixed(1)}" text-anchor="middle"
              fill="${isCurr ? "#fde047" : "var(--accent-blue)"}" font-size="8.5" font-weight="800">
          ${roleTag}
        </text>
        <title>#${deal.deal_id} ${escapeHtml(deal.item_name)} — ${deal.discount_percent}% OFF at ${escapeHtml(deal.store_name)}</title>
      </g>
    `;
  });

  const centerBadge =
    n > 1
      ? `<text x="${cx}" y="${cy - 4}" text-anchor="middle" fill="var(--text-secondary)" font-size="11" font-weight="800">Circular Ring</text>
         <text x="${cx}" y="${cy + 13}" text-anchor="middle" fill="var(--accent-emerald)" font-size="10.5" font-family="monospace">tail.next === head</text>`
      : "";

  return `
    <svg viewBox="0 0 ${width} ${height}" width="100%" height="${height}">
      <defs>
        <marker id="arrowBlue" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
          <path d="M 0 1 L 10 5 L 0 9 z" fill="var(--accent-blue)" />
        </marker>
        <marker id="arrowRed" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
          <path d="M 0 1 L 10 5 L 0 9 z" fill="var(--accent-red)" />
        </marker>
      </defs>
      ${centerBadge}
      ${edgesSvg}
      ${nodesSvg}
    </svg>
  `;
}

/**
 * Render a clean, overlap-free SVG Binary Search Tree (DealBST).
 */
export function renderBSTSVG(bstData, highlightIds = []) {
  if (!bstData || !bstData.root_id || bstData.size === 0) {
    return `<div class="empty-hint" style="padding:24px;text-align:center;">DealBST is currently empty.</div>`;
  }

  // Reconstruct child pointers from edges list for exact tree layout
  const leftChild = new Map();
  const rightChild = new Map();
  const dealById = new Map();
  bstData.nodes_preorder.forEach((d) => dealById.set(d.deal_id, d));
  bstData.edges.forEach((e) => {
    if (e.side === "L") leftChild.set(e.parent, e.child);
    else rightChild.set(e.parent, e.child);
  });

  // Assign in-order X index and depth Y so zero nodes overlap
  const positions = new Map();
  let xCounter = 0;
  let maxDepth = 0;

  function layout(id, depth) {
    if (!id) return;
    if (depth > maxDepth) maxDepth = depth;
    layout(leftChild.get(id), depth + 1);
    positions.set(id, { slot: xCounter++, depth });
    layout(rightChild.get(id), depth + 1);
  }
  layout(bstData.root_id, 0);

  const slotSpacing = Math.max(40, Math.min(54, 820 / Math.max(1, xCounter)));
  const levelHeight = 64;
  const padX = 36;
  const padY = 36;
  const width = Math.max(660, xCounter * slotSpacing + padX * 2);
  const height = Math.max(220, (maxDepth + 1) * levelHeight + padY * 2);

  const highlightSet = new Set(highlightIds || []);
  const targetId =
    highlightIds && highlightIds.length > 0 ? highlightIds[highlightIds.length - 1] : null;

  const coord = (id) => {
    const p = positions.get(id);
    return {
      x: padX + p.slot * slotSpacing + slotSpacing / 2,
      y: padY + p.depth * levelHeight,
    };
  };

  let edgesSvg = "";
  bstData.edges.forEach((e) => {
    const a = coord(e.parent);
    const b = coord(e.child);
    const onPath = highlightSet.has(e.parent) && highlightSet.has(e.child);
    const stroke = onPath ? "var(--accent-amber)" : "var(--svg-edge)";
    const sw = onPath ? 2.8 : 1.4;
    const lx = (a.x + b.x) / 2 + (e.side === "L" ? -8 : 8);
    const ly = (a.y + b.y) / 2 - 2;
    edgesSvg += `
      <line x1="${a.x.toFixed(1)}" y1="${a.y.toFixed(1)}" x2="${b.x.toFixed(1)}" y2="${b.y.toFixed(1)}"
            stroke="${stroke}" stroke-width="${sw}" />
      <text x="${lx.toFixed(1)}" y="${ly.toFixed(1)}" text-anchor="middle"
            fill="${onPath ? "var(--accent-amber)" : "var(--text-muted)"}" font-size="9" font-weight="700">
        ${e.side}
      </text>
    `;
  });

  let nodesSvg = "";
  bstData.nodes_preorder.forEach((deal) => {
    const { x, y } = coord(deal.deal_id);
    const isTarget = deal.deal_id === targetId && dealById.has(targetId);
    const isPath = highlightSet.has(deal.deal_id);
    const isRoot = deal.deal_id === bstData.root_id;

    let fill = "var(--svg-node-fill)";
    let stroke = isRoot ? "var(--accent-blue)" : "var(--svg-node-stroke)";
    let textFill = "var(--svg-node-text)";

    if (isTarget) {
      fill = "var(--accent-emerald)";
      stroke = "#ffffff";
      textFill = "#ffffff";
    } else if (isPath) {
      fill = "var(--accent-amber)";
      stroke = "#ffffff";
      textFill = "#0f172a";
    }

    nodesSvg += `
      <g class="bst-node-g" data-deal-id="${deal.deal_id}" style="cursor:pointer;">
        <circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="19"
                fill="${fill}" stroke="${stroke}" stroke-width="${isTarget || isPath || isRoot ? 2.5 : 1.5}" />
        <text x="${x.toFixed(1)}" y="${(y + 4).toFixed(1)}" text-anchor="middle"
              fill="${textFill}" font-size="10.5" font-weight="800" font-family="monospace">
          ${deal.deal_id}
        </text>
        <title>#${deal.deal_id} ${escapeHtml(deal.item_name)} | ${deal.discount_percent}% OFF ($${deal.discounted_price.toFixed(2)}) | ${deal.hours_until_expiry.toFixed(1)}h left</title>
      </g>
    `;
  });

  return `
    <svg viewBox="0 0 ${width} ${height}" width="100%" height="${height}">
      ${edgesSvg}
      ${nodesSvg}
    </svg>
  `;
}

/**
 * Render a structured 3-tier SVG Store-Mall-Category Graph with BFS Hop badges.
 */
export function renderGraphSVG(graphData, bfsResult = null) {
  if (!graphData || !graphData.vertices || graphData.vertices.length === 0) {
    return `<div class="empty-hint" style="padding:24px;text-align:center;">Graph is empty.</div>`;
  }

  const width = 820;
  const height = 390;

  const malls = graphData.vertices.filter((v) => v.vertex_type === "MALL");
  const stores = graphData.vertices.filter((v) => v.vertex_type === "STORE");
  const categories = graphData.vertices.filter((v) => v.vertex_type === "CATEGORY");

  const pos = new Map();
  const placeRow = (list, y, margin = 75) => {
    const span = width - margin * 2;
    list.forEach((v, idx) => {
      const x = list.length === 1 ? width / 2 : margin + (span * idx) / (list.length - 1);
      pos.set(v.name, { x, y, v });
    });
  };

  placeRow(malls, 64, 150);
  // Stagger stores across two clean sub-rows so names never collide
  const storesTop = stores.filter((_, i) => i % 2 === 0);
  const storesBot = stores.filter((_, i) => i % 2 === 1);
  placeRow(storesTop, 162, 105);
  placeRow(storesBot, 232, 145);
  placeRow(categories, 336, 95);

  const hopMap = new Map();
  const originName = bfsResult ? bfsResult.origin_name : null;
  if (bfsResult) {
    hopMap.set(bfsResult.origin_name, 0);
    bfsResult.hop_groups.forEach((g) => {
      g.nodes.forEach((n) => hopMap.set(n.name, g.hop));
    });
  }

  let edgesSvg = "";
  graphData.edges.forEach((e) => {
    const a = pos.get(e.a);
    const b = pos.get(e.b);
    if (!a || !b) return;
    const isCat = e.edge_type === "CATEGORY";
    const bothVisited = hopMap.has(e.a) && hopMap.has(e.b);
    const stroke = isCat
      ? bothVisited
        ? "var(--accent-purple)"
        : "rgba(139, 92, 246, 0.28)"
      : bothVisited
        ? "var(--accent-blue)"
        : "var(--svg-edge)";
    edgesSvg += `
      <line x1="${a.x.toFixed(1)}" y1="${a.y.toFixed(1)}" x2="${b.x.toFixed(1)}" y2="${b.y.toFixed(1)}"
            stroke="${stroke}" stroke-width="${bothVisited ? 2.1 : 1.1}"
            ${isCat ? 'stroke-dasharray="4 4"' : ""} opacity="${bothVisited ? 0.95 : 0.45}">
        <title>${escapeHtml(e.a)} ↔ ${escapeHtml(e.b)} (${escapeHtml(e.label || e.edge_type)})</title>
      </line>
    `;
  });

  let nodesSvg = "";
  pos.forEach(({ x, y, v }) => {
    const hop = hopMap.get(v.name);
    const isOrigin = v.name === originName;

    let fill = "var(--svg-node-fill)";
    let stroke = "var(--svg-node-stroke)";
    let textFill = "var(--svg-node-text)";

    if (isOrigin) {
      fill = "var(--accent-red)";
      stroke = "#fde047";
      textFill = "#ffffff";
    } else if (v.vertex_type === "MALL") {
      fill = hop !== undefined ? "var(--accent-blue)" : "var(--svg-node-fill)";
      stroke = "var(--accent-blue)";
      textFill = hop !== undefined ? "#ffffff" : "var(--svg-node-text)";
    } else if (v.vertex_type === "STORE") {
      fill = hop !== undefined ? "var(--accent-emerald)" : "var(--svg-node-fill)";
      stroke = "var(--accent-emerald)";
      textFill = hop !== undefined ? "#ffffff" : "var(--svg-node-text)";
    } else {
      fill = hop !== undefined ? "var(--accent-purple)" : "var(--svg-node-fill)";
      stroke = "var(--accent-purple)";
      textFill = hop !== undefined ? "#ffffff" : "var(--svg-node-text)";
    }

    const shortName = v.name.length > 17 ? v.name.slice(0, 16) + "…" : v.name;
    const badge = isOrigin ? "ORIGIN" : hop !== undefined ? `Hop ${hop}` : v.vertex_type;
    const w = v.vertex_type === "CATEGORY" ? 104 : 132;
    const rx = v.vertex_type === "CATEGORY" ? 18 : 8;

    nodesSvg += `
      <g>
        <rect x="${(x - w / 2).toFixed(1)}" y="${(y - 19).toFixed(1)}" width="${w}" height="38" rx="${rx}"
              fill="${fill}" stroke="${stroke}" stroke-width="${isOrigin ? 2.8 : 1.6}" />
        <text x="${x.toFixed(1)}" y="${(y - 2).toFixed(1)}" text-anchor="middle"
              fill="${textFill}" font-size="10" font-weight="800">${escapeHtml(shortName)}</text>
        <text x="${x.toFixed(1)}" y="${(y + 12).toFixed(1)}" text-anchor="middle"
              fill="${isOrigin ? "#fde047" : textFill}" opacity="0.85" font-size="8.5" font-family="monospace">
          ${badge}
        </text>
        <title>${escapeHtml(v.name)} (${v.vertex_type} • ${escapeHtml(v.zone)})</title>
      </g>
    `;
  });

  // Compact Legend
  const legend = `
    <g transform="translate(14, 14)" font-size="10" fill="var(--text-secondary)">
      <rect x="0" y="-9" width="10" height="10" rx="2" fill="var(--accent-blue)" />
      <text x="15" y="0">Mall</text>
      <rect x="52" y="-9" width="10" height="10" rx="2" fill="var(--accent-emerald)" />
      <text x="67" y="0">Store</text>
      <rect x="112" y="-9" width="10" height="10" rx="5" fill="var(--accent-purple)" />
      <text x="127" y="0">Category</text>
      <rect x="188" y="-9" width="10" height="10" rx="2" fill="var(--accent-red)" />
      <text x="203" y="0">BFS Origin</text>
    </g>
  `;

  return `
    <svg viewBox="0 0 ${width} ${height}" width="100%" height="${height}">
      ${legend}
      ${edgesSvg}
      ${nodesSvg}
    </svg>
  `;
}
