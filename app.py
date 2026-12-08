"""ExpiryRadar — Hyperlocal Near-Expiry & Clearance Deal Aggregator.

Streamlit Web Application entry point (Layer 2). Persists all pure from-scratch
DSA structures in st.session_state via RadarEngine.
"""

from __future__ import annotations

import streamlit as st

from services.radar_engine import RadarEngine
from ui.components import (
    render_browsing_history_bar,
    render_sidebar_controls,
    render_urgent_ticker_banner,
)
from ui.inspector import render_complexity_inspector
from ui.styles import apply_custom_styles
from ui.tab_benchmarks import render_benchmarks_tab
from ui.tab_feed import render_feed_tab
from ui.tab_network_bfs import render_network_bfs_tab
from ui.tab_search_bst import render_search_bst_tab


def init_session_state() -> RadarEngine:
    """Hydrate or retrieve the persistent RadarEngine instance in st.session_state."""
    if "radar_engine" not in st.session_state:
        st.session_state["radar_engine"] = RadarEngine.create_seeded()
    return st.session_state["radar_engine"]


def main() -> None:
    """Render the complete ExpiryRadar multi-tab Streamlit dashboard."""
    st.set_page_config(
        page_title="ExpiryRadar — Hyperlocal Clearance Aggregator",
        page_icon="📡",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    apply_custom_styles()

    engine = init_session_state()
    show_inspector = render_sidebar_controls(engine)

    # Persistent Top Urgent Flash Banner (Circular Linked List — CLO4)
    render_urgent_ticker_banner(engine)

    # Persistent Browsing History Bar (Doubly Linked List — CLO4)
    render_browsing_history_bar(engine)

    # Primary Navigation Tabs
    tab_feed, tab_search, tab_bfs, tab_bench = st.tabs(
        [
            "🛒 Live Clearance Feed (SLL + Sort)",
            "🔎 Deal ID Search & BST (CLO3 + CLO5)",
            "🗺️ Store Network Radar (Graph + BFS)",
            "📊 CLO1/CLO2 Benchmark Lab",
        ]
    )

    with tab_feed:
        render_feed_tab(engine)

    with tab_search:
        render_search_bst_tab(engine)

    with tab_bfs:
        render_network_bfs_tab(engine)

    with tab_bench:
        render_benchmarks_tab()

    if show_inspector:
        st.divider()
        render_complexity_inspector(engine)


if __name__ == "__main__":
    main()
