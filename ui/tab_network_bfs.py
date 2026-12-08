"""Tab 3: Hyperlocal Store & Category Radar (StoreNetworkGraph + BFS — CLO5)."""

from __future__ import annotations

import streamlit as st

from services.radar_engine import RadarEngine
from ui.visualizers import render_graph_diagram


def render_network_bfs_tab(engine: RadarEngine) -> None:
    """Render hop-grouped Breadth-First Search store & category discovery."""
    st.subheader("🗺️ Hyperlocal Store & Category Radar (Graph + BFS)")
    st.caption(
        "Explores our custom adjacency-list `StoreNetworkGraph` using a pointer-based "
        "`FIFOQueue` (`O(V + E)` BFS) to discover nearby outlets and malls grouped by exact hop distance."
    )

    graph = engine.network_graph
    malls = [v.name for v in graph.get_vertices_by_type("MALL")]
    stores = [v.name for v in graph.get_vertices_by_type("STORE")]
    origins = stores + malls

    c_orig, c_hops, c_cat = st.columns([2.6, 1.6, 2.0])
    with c_orig:
        origin_name = st.selectbox(
            "Starting Store or Mall",
            options=origins,
            index=0,
            key="bfs_origin_select",
        )
    with c_hops:
        max_hops = st.slider(
            "Max BFS Hops", min_value=1, max_value=4, value=3, key="bfs_max_hops"
        )
    with c_cat:
        cat_option = st.selectbox(
            "Filter Stores by Category",
            options=["All Categories"] + engine.get_category_names(),
            key="bfs_cat_filter",
        )

    include_category_bridges = st.checkbox(
        "Include Category Affinity Bridges (Store ↔ Category ↔ Store)",
        value=True,
        key="bfs_include_cat_bridges",
        help="Uncheck for pure physical walking-distance hops only.",
    )

    cat_filter = None if cat_option == "All Categories" else cat_option
    bfs_res = engine.discover_nearby_outlets(
        origin_name=origin_name,
        max_hops=max_hops,
        include_category_bridges=include_category_bridges,
        category_filter=cat_filter,
    )

    # BFS Telemetry Strip
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Vertices Visited", f"{bfs_res.vertices_visited} / {graph.vertex_count()}")
    m2.metric("Edges Explored", bfs_res.edges_explored)
    m3.metric("Max Hop Reached", bfs_res.max_hop_reached)
    m4.metric("BFS Latency", f"{bfs_res.elapsed_ns / 1000.0:.1f} µs")

    st.divider()

    store_counts = engine.get_store_deal_counts()

    if not bfs_res.hop_groups:
        st.info("No matching outlets or hubs found within the selected hop radius.")
        return

    for group in bfs_res.hop_groups:
        hop_label = "1 Hop Away" if group.hop == 1 else f"{group.hop} Hops Away"
        st.markdown(f"### 📍 {hop_label} (`{len(group.nodes)}` discovered)")

        cols = st.columns(min(3, max(1, len(group.nodes))))
        for idx, node in enumerate(group.nodes):
            with cols[idx % len(cols)]:
                with st.container(border=True):
                    if node.vertex_type == "STORE":
                        live_count = store_counts.get(node.name, 0)
                        st.markdown(f"**🏪 {node.name}**")
                        st.caption(f"Zone: {node.zone} | **Live Deals: `{live_count}`**")
                    elif node.vertex_type == "MALL":
                        st.markdown(f"**🏬 {node.name}** *(Mall Hub)*")
                        st.caption(f"Zone: {node.zone}")
                    else:
                        st.markdown(f"**🏷️ {node.name}** *(Category Bridge)*")
                        st.caption("Connects outlets stocking this category")

                    breadcrumb = " → ".join(node.path_names)
                    st.caption(f"Via `{node.via_edge_label}`")
                    st.code(breadcrumb, language="text")

    st.divider()
    with st.expander("🕸️ Visual Store-Mall-Category Graph Topology (BFS Hop Highlighting)", expanded=True):
        use_text_graph = st.checkbox(
            "Raw Adjacency-List Fallback",
            value=False,
            key="graph_text_fallback_toggle",
        )
        render_graph_diagram(
            graph,
            bfs_result=bfs_res,
            use_text_fallback=use_text_graph,
        )
