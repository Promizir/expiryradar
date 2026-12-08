/**
 * Offline, theme-aware SVG multi-series line chart renderer for CLO1/CLO2 Benchmarks.
 */

import { escapeHtml } from "./diagrams.js";

export function renderLineChartSVG({ title, xLabel, yLabel, xValues, series }) {
  const width = 470;
  const height = 275;
  const pad = { top: 34, right: 20, bottom: 52, left: 62 };
  const plotW = width - pad.left - pad.right;
  const plotH = height - pad.top - pad.bottom;

  const allY = [];
  series.forEach((s) => s.values.forEach((v) => allY.push(Number(v) || 0)));
  const maxY = Math.max(1, ...allY) * 1.12;
  const minX = Math.min(...xValues);
  const maxX = Math.max(...xValues);
  const xSpan = Math.max(1, maxX - minX);

  const mapX = (x) => pad.left + ((x - minX) / xSpan) * plotW;
  const mapY = (y) => pad.top + plotH - (y / maxY) * plotH;

  // Horizontal gridlines & Y ticks
  let gridSvg = "";
  const yTicks = 4;
  for (let i = 0; i <= yTicks; i++) {
    const val = (maxY * i) / yTicks;
    const y = mapY(val);
    const label =
      val >= 1000 ? `${(val / 1000).toFixed(1)}k` : val >= 100 ? val.toFixed(0) : val.toFixed(1);
    gridSvg += `
      <line x1="${pad.left}" y1="${y.toFixed(1)}" x2="${width - pad.right}" y2="${y.toFixed(1)}"
            stroke="var(--svg-grid)" stroke-width="1" />
      <text x="${pad.left - 8}" y="${(y + 3).toFixed(1)}" text-anchor="end"
            fill="var(--text-muted)" font-size="9.5" font-family="monospace">${label}</text>
    `;
  }

  // X ticks
  xValues.forEach((xv) => {
    const x = mapX(xv);
    gridSvg += `
      <text x="${x.toFixed(1)}" y="${pad.top + plotH + 16}" text-anchor="middle"
            fill="var(--text-muted)" font-size="9.5" font-family="monospace">${xv}</text>
    `;
  });

  // Series polylines & data points
  let seriesSvg = "";
  series.forEach((s) => {
    const pts = s.values
      .map((yv, idx) => `${mapX(xValues[idx]).toFixed(1)},${mapY(yv).toFixed(1)}`)
      .join(" ");

    seriesSvg += `
      <polyline points="${pts}" fill="none" stroke="${s.color}" stroke-width="2.5"
                ${s.dashed ? 'stroke-dasharray="5 4"' : ""} />
    `;

    s.values.forEach((yv, idx) => {
      const cx = mapX(xValues[idx]);
      const cy = mapY(yv);
      seriesSvg += `
        <circle cx="${cx.toFixed(1)}" cy="${cy.toFixed(1)}" r="4.2"
                fill="${s.color}" stroke="var(--svg-bg)" stroke-width="1.5">
          <title>${escapeHtml(s.name)} | N=${xValues[idx]}: ${Number(yv).toLocaleString()}</title>
        </circle>
      `;
    });
  });

  // Bottom Legend
  let legendSvg = "";
  let lx = pad.left;
  series.forEach((s) => {
    legendSvg += `
      <g transform="translate(${lx}, ${height - 12})">
        <rect x="0" y="-8" width="11" height="4" rx="2" fill="${s.color}" />
        <text x="15" y="-3" fill="var(--text-secondary)" font-size="9.5" font-weight="600">
          ${escapeHtml(s.name)}
        </text>
      </g>
    `;
    lx += Math.max(105, s.name.length * 6.2 + 24);
  });

  return `
    <svg viewBox="0 0 ${width} ${height}" width="100%" height="${height}">
      <text x="${pad.left}" y="18" fill="var(--text-primary)" font-size="12" font-weight="800">
        ${escapeHtml(title)}
      </text>
      ${gridSvg}
      <line x1="${pad.left}" y1="${pad.top}" x2="${pad.left}" y2="${pad.top + plotH}" stroke="var(--svg-edge)" stroke-width="1.2" />
      <line x1="${pad.left}" y1="${pad.top + plotH}" x2="${width - pad.right}" y2="${pad.top + plotH}" stroke="var(--svg-edge)" stroke-width="1.2" />
      <text x="${pad.left + plotW / 2}" y="${pad.top + plotH + 31}" text-anchor="middle"
            fill="var(--text-secondary)" font-size="9.5" font-weight="700">${escapeHtml(xLabel)}</text>
      <text x="14" y="${pad.top + plotH / 2}" text-anchor="middle"
            transform="rotate(-90 14 ${pad.top + plotH / 2})"
            fill="var(--text-secondary)" font-size="9.5" font-weight="700">${escapeHtml(yLabel)}</text>
      ${seriesSvg}
      ${legendSvg}
    </svg>
  `;
}
