"""Tab 1: Live Clearance Feed (CLO3 Sorting + CLO4 Singly Linked Lists)."""

from __future__ import annotations

import streamlit as st

from services.radar_engine import RadarEngine
from ui.components import render_deal_card
from ui.visualizers import render_linked_list_chain

_CRITERION_LABELS: dict[str, str] = {
    "Highest Discount %": "discount_percent",
    "Fewest Hours Until Expiry": "hours_until_expiry",
    "Lowest Discounted Price": "discounted_price",
}


def render_feed_tab(engine: RadarEngine) -> None:
    """Render the interactive Live Clearance Feed with custom Merge/Quick Sort."""
    st.subheader("🛒 Live Hyperlocal Clearance Feed")
    st.caption(
        "Deals are stored per store in explicit Singly Linked Lists (`ActiveStoreDeals`), "
        "snapshotted into a list, and sorted from scratch using your chosen CLO3 algorithm."
    )

    c_store, c_cat, c_crit, c_algo = st.columns([2.2, 2.0, 2.3, 2.2])
    with c_store:
        store_filter = st.selectbox(
            "Filter by Store",
            options=["All Stores"] + engine.get_store_names(),
            key="feed_store_filter",
        )
    with c_cat:
        category_filter = st.selectbox(
            "Filter by Category",
            options=["All Categories"] + engine.get_category_names(),
            key="feed_cat_filter",
        )
    with c_crit:
        criterion_label = st.selectbox(
            "Sort Deals By",
            options=list(_CRITERION_LABELS.keys()),
            key="feed_sort_criterion",
        )
    with c_algo:
        sort_algo = st.radio(
            "Sorting Algorithm (From Scratch)",
            options=["Merge Sort", "Quick Sort"],
            horizontal=True,
            key="feed_sort_algo",
        )

    criterion_key = _CRITERION_LABELS[criterion_label]

    # Only append to telemetry log when sort settings or live deal count changed
    sig = (
        sort_algo,
        criterion_key,
        store_filter,
        category_filter,
        engine.store_directory.total_deal_count(),
        engine.simulated_hours_elapsed,
    )
    should_log = st.session_state.get("_last_feed_sort_sig") != sig
    sort_res = engine.get_feed_deals(
        sort_algo=sort_algo,
        criterion=criterion_key,
        store_filter=store_filter,
        category_filter=category_filter,
        record_telemetry=should_log,
    )
    st.session_state["_last_feed_sort_sig"] = sig

    # Live Sort Telemetry Strip
    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("Algorithm", sort_res.algorithm)
    m2.metric("Matching Deals", len(sort_res.sorted_deals))
    m3.metric("Comparisons", sort_res.comparisons)
    m4.metric(
        "Writes" if sort_algo == "Merge Sort" else "In-Place Swaps",
        sort_res.swaps_or_writes,
    )
    m5.metric("Execution Time", f"{sort_res.elapsed_ns / 1000.0:.1f} µs")

    st.divider()

    if not sort_res.sorted_deals:
        st.warning(
            "No active deals match the current filters (or all deals have expired). "
            "Try clearing filters, adding a live deal, or clicking **Reset Demo Dataset**."
        )
    else:
        cols_per_row = 3
        deals = sort_res.sorted_deals
        for row_start in range(0, len(deals), cols_per_row):
            row_cols = st.columns(cols_per_row)
            for offset in range(cols_per_row):
                idx = row_start + offset
                if idx < len(deals):
                    with row_cols[offset]:
                        render_deal_card(deals[idx], engine, key_prefix="feed")

    st.divider()

    # Live SLL Pointer Chain Expander (CLO4 Proof)
    with st.expander(
        "🔗 Inspect Underlying Per-Store Singly Linked Lists (`ActiveStoreDeals`)",
        expanded=False,
    ):
        for store_sll in engine.store_directory.iter_stores():
            nodes_info = [(d, False) for d in store_sll.to_list()]
            render_linked_list_chain(
                nodes_info,
                variant="SLL",
                title=f"{store_sll.store_name} (size={store_sll.size})",
            )
