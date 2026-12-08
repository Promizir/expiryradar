"""Visual renderers for Linked Lists (SLL/DLL/CLL), DealBST, and StoreNetworkGraph.

Uses Streamlit's built-in Graphviz renderer (pure DOT strings) with an automatic
pure-HTML/CSS fallback so diagrams render cleanly on every machine even without
a local Graphviz OS binary.
"""

from __future__ import annotations

import html
from typing import Literal

import streamlit as st

from dsa.bst import BSTNode, DealBST
from dsa.graph import StoreNetworkGraph
from dsa.models import BFSDiscoveryResult, Deal


def render_linked_list_chain(
    nodes_info: list[tuple[Deal, bool]],
    variant: Literal["SLL", "DLL", "CLL"],
    title: str | None = None,
) -> None:
    """Render an explicit HTML node-and-pointer chain for SLL, DLL, or CLL."""
    if title:
        st.markdown(f"**{title}**")

    if not nodes_info:
        st.markdown(
            '<div class="chain-strip">HEAD ⟶ <em>None (empty list)</em></div>',
            unsafe_allow_html=True,
        )
        return

    tokens: list[str] = []
    if variant == "SLL":
        tokens.append("<span style='opacity:0.75;font-weight:700;'>HEAD</span> ⟶")
    elif variant == "DLL":
        tokens.append("<span style='opacity:0.75;'>NULL</span> ⟵")
    else:
        tokens.append("<span style='color:#dc2626;font-weight:700;'>HEAD</span> ⟶")

    for idx, (deal, is_curr) in enumerate(nodes_info):
        if is_curr:
            pill = (
                f"<span style='display:inline-block;padding:3px 8px;border-radius:6px;"
                f"background:#2563eb;color:#ffffff;font-weight:700;'>"
                f"★ #{deal.deal_id} ({deal.hours_until_expiry:.1f}h)</span>"
            )
        else:
            pill = (
                f"<span style='display:inline-block;padding:3px 8px;border-radius:6px;"
                f"border:1px solid rgba(148,163,184,0.45);'>"
                f"#{deal.deal_id} ({deal.hours_until_expiry:.1f}h)</span>"
            )
        tokens.append(pill)

        if idx < len(nodes_info) - 1:
            tokens.append("⇄" if variant == "DLL" else "⟶")

    if variant == "CLL":
        tokens.append(
            "<span style='color:#dc2626;font-weight:700;'>↻ HEAD (tail.next)</span>"
        )
    else:
        tokens.append("⟶ <span style='opacity:0.75;'>NULL</span>")

    st.markdown(
        f'<div class="chain-strip">{" ".join(tokens)}</div>',
        unsafe_allow_html=True,
    )


def _build_bst_dot(bst: DealBST, highlight_ids: list[int] | None = None) -> str:
    highlight_set = set(highlight_ids or [])
    target_id = highlight_ids[-1] if highlight_ids else None

    lines: list[str] = [
        "digraph DealBST {",
        '  graph [rankdir=TB, bgcolor="transparent", nodesep=0.35, ranksep=0.45];',
        '  node [shape=box, style="rounded,filled", fontname="Helvetica", fontsize=10];',
        '  edge [fontname="Helvetica", fontsize=9, color="#64748b"];',
    ]

    for deal in bst.iter_nodes_preorder():
        safe_item = deal.item_name[:18].replace('"', "'")
        label = f"#{deal.deal_id}\\n{safe_item}\\n{deal.discount_percent:.0f}% OFF ({deal.hours_until_expiry:.1f}h)"
        if deal.deal_id == target_id and bst.search(target_id).found_deal is not None:
            fill = "#16a34a"
            font = "#ffffff"
            border = "#14532d"
        elif deal.deal_id in highlight_set:
            fill = "#f59e0b"
            font = "#111827"
            border = "#b45309"
        else:
            fill = "#f8fafc"
            font = "#0f172a"
            border = "#475569"
        lines.append(
            f'  n{deal.deal_id} [label="{label}", fillcolor="{fill}", fontcolor="{font}", color="{border}"];'
        )

    for parent_id, child_id, side in bst.iter_edges():
        edge_color = (
            "#d97706"
            if (parent_id in highlight_set and child_id in highlight_set)
            else "#94a3b8"
        )
        penwidth = "2.2" if edge_color == "#d97706" else "1.1"
        lines.append(
            f'  n{parent_id} -> n{child_id} [label="{side}", color="{edge_color}", penwidth={penwidth}];'
        )

    lines.append("}")
    return "\n".join(lines)


def _render_bst_html_tree(bst: DealBST, highlight_ids: list[int] | None = None) -> None:
    """Pure HTML indented tree fallback showing explicit Left/Right branches."""
    highlight_set = set(highlight_ids or [])
    lines: list[str] = []

    def _walk(node: BSTNode | None, prefix: str, branch: str) -> None:
        if node is None:
            return
        mark = "★ " if node.deal.deal_id in highlight_set else ""
        safe_name = html.escape(node.deal.item_name)
        lines.append(
            f"{prefix}{branch} {mark}#{node.deal.deal_id} — {safe_name} "
            f"({node.deal.discount_percent:.0f}% OFF, {node.deal.hours_until_expiry:.1f}h)"
        )
        child_prefix = prefix + "    "
        if node.left is not None or node.right is not None:
            if node.left is not None:
                _walk(node.left, child_prefix, "├── [L]")
            else:
                lines.append(f"{child_prefix}├── [L] None")
            if node.right is not None:
                _walk(node.right, child_prefix, "└── [R]")
            else:
                lines.append(f"{child_prefix}└── [R] None")

    _walk(bst.root, "", "[ROOT]")
    st.code("\n".join(lines) if lines else "(empty BST)", language="text")


def render_bst_diagram(
    bst: DealBST,
    highlight_ids: list[int] | None = None,
    use_text_fallback: bool = False,
) -> None:
    """Render live DealBST diagram with optional search-path highlighting."""
    if bst.is_empty():
        st.info("`DealBST` is currently empty.")
        return

    if use_text_fallback:
        _render_bst_html_tree(bst, highlight_ids)
        return

    try:
        dot_src = _build_bst_dot(bst, highlight_ids)
        st.graphviz_chart(dot_src, width="stretch")
    except Exception:
        st.caption("Graphviz renderer unavailable — showing pure text tree fallback:")
        _render_bst_html_tree(bst, highlight_ids)


def _build_graph_dot(
    graph: StoreNetworkGraph, bfs_result: BFSDiscoveryResult | None = None
) -> str:
    hop_by_name: dict[str, int] = {}
    origin_name = bfs_result.origin_name if bfs_result is not None else None
    if bfs_result is not None:
        hop_by_name[bfs_result.origin_name] = 0
        for group in bfs_result.hop_groups:
            for node in group.nodes:
                hop_by_name[node.name] = group.hop

    lines: list[str] = [
        "graph StoreNetwork {",
        '  graph [layout=neato, overlap=false, splines=true, bgcolor="transparent"];',
        '  node [style="filled", fontname="Helvetica", fontsize=9];',
        '  edge [fontname="Helvetica", fontsize=8];',
    ]

    for v in graph.vertices:
        hop = hop_by_name.get(v.name)
        hop_tag = f"\\n[Hop {hop}]" if hop is not None and hop > 0 else (
            "\\n[ORIGIN]" if v.name == origin_name else ""
        )
        safe_name = v.name.replace('"', "'")

        if v.name == origin_name:
            shape, fill, font, border = "doubleoctagon", "#dc2626", "#ffffff", "#7f1d1d"
        elif v.vertex_type == "MALL":
            shape, fill, font, border = "box", "#2563eb", "#ffffff", "#1e3a8a"
        elif v.vertex_type == "STORE":
            fill = "#16a34a" if hop is not None else "#e2e8f0"
            font = "#ffffff" if hop is not None else "#0f172a"
            shape, border = "box", "#14532d" if hop is not None else "#64748b"
        else:
            shape, fill, font, border = "ellipse", "#7c3aed", "#ffffff", "#4c1d95"

        lines.append(
            f'  v{v.vertex_id} [label="{safe_name}{hop_tag}", shape={shape}, '
            f'fillcolor="{fill}", fontcolor="{font}", color="{border}"];'
        )

    for name_a, name_b, etype, _label in graph.get_all_edges():
        idx_a = graph.find_vertex_id(name_a)
        idx_b = graph.find_vertex_id(name_b)
        style = "solid" if etype == "WALKING" else "dashed"
        color = "#334155" if etype == "WALKING" else "#a855f7"
        lines.append(f'  v{idx_a} -- v{idx_b} [style={style}, color="{color}"];')

    lines.append("}")
    return "\n".join(lines)


def _render_graph_html_fallback(graph: StoreNetworkGraph) -> None:
    """Pure text adjacency-list fallback showing explicit EdgeNode neighbors."""
    lines: list[str] = []
    for v in graph.vertices:
        neighbors: list[str] = []
        edge = v.adj_head
        while edge is not None:
            nb = graph.vertices[edge.target_idx]
            neighbors.append(f"{nb.name} ({edge.edge_type})")
            edge = edge.next
        lines.append(f"[{v.vertex_type}] {v.name} -> " + (", ".join(neighbors) or "None"))
    st.code("\n".join(lines), language="text")


def render_graph_diagram(
    graph: StoreNetworkGraph,
    bfs_result: BFSDiscoveryResult | None = None,
    use_text_fallback: bool = False,
) -> None:
    """Render live StoreNetworkGraph topology with BFS hop highlighting."""
    if graph.vertex_count() == 0:
        st.info("`StoreNetworkGraph` has no vertices.")
        return

    if use_text_fallback:
        _render_graph_html_fallback(graph)
        return

    try:
        dot_src = _build_graph_dot(graph, bfs_result)
        st.graphviz_chart(dot_src, width="stretch")
    except Exception:
        st.caption("Graphviz renderer unavailable — showing raw adjacency-list fallback:")
        _render_graph_html_fallback(graph)
