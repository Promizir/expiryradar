"""Tab 4: CLO1 & CLO2 Complexity Justification & Empirical Benchmark Lab."""

from __future__ import annotations

import altair as alt
import pandas as pd
import streamlit as st

from dsa.benchmarks import run_lookup_benchmarks, run_pruning_benchmarks


def _get_or_run_benchmarks(
    max_lookup_n: int,
    max_prune_n: int,
    expired_ratio: float,
    force_rerun: bool = False,
) -> tuple[list, list]:
    key = (max_lookup_n, max_prune_n, expired_ratio)
    cached = st.session_state.get("_benchmark_cache")
    if not force_rerun and cached is not None and cached["key"] == key:
        return cached["lookup"], cached["pruning"]

    lookup_sizes = [25, 100, 250, 500, max_lookup_n]
    if max_lookup_n >= 2000:
        lookup_sizes = [25, 100, 500, 1000, max_lookup_n]

    prune_step = max_prune_n // 4
    prune_sizes = [100, prune_step, prune_step * 2, prune_step * 3, max_prune_n]

    lookup_points = run_lookup_benchmarks(sizes=lookup_sizes, trials_per_size=20, seed=42)
    pruning_points = run_pruning_benchmarks(
        sizes=prune_sizes, expired_ratio=expired_ratio, seed=42
    )

    st.session_state["_benchmark_cache"] = {
        "key": key,
        "lookup": lookup_points,
        "pruning": pruning_points,
    }
    return lookup_points, pruning_points


def render_benchmarks_tab() -> None:
    """Render CLO1 justification & CLO2 empirical benchmark charts and tables."""
    st.subheader("📊 CLO1 & CLO2 — Data Structure Justification & Empirical Benchmark Lab")

    # CLO1 Theoretical Justification Callout
    with st.container(border=True):
        st.markdown("### 🧠 CLO1 Justification: Why Linked Lists Beat Static Arrays for Volatile Deals")
        c_left, c_right = st.columns(2)
        with c_left:
            st.markdown(
                """
                **Static Contiguous Array (Inefficient for Hourly Clearance)**
                - Fixed contiguous memory requires resizing/reallocation on burst arrivals.
                - Deleting an expired deal at index `i` forces shifting all remaining elements left (`O(n)` shifts per deletion).
                - Sweeping `k` expired deals out of `n` degrades to **`O(k · n)`** (`O(n²)` worst case).
                - Maintaining sorted order for Binary Search requires `O(n log n)` re-sorting or `O(n)` shifted insertion on every new deal.
                """
            )
        with c_right:
            st.markdown(
                """
                **ExpiryRadar Hybrid Pointer Architecture (`SLL` + `DLL` + `CLL` + `BST`)**
                - **`ActiveStoreDeals` (SLL):** `O(1)` head/tail insertion + single-pass `O(n)` expiry pruning with **`O(1)` pointer unlinking (`prev.next = curr.next`) and `0` array shifts**.
                - **`BrowsingHistory` (DLL):** `O(1)` Back/Forward pointer hops (`prev` / `next`).
                - **`UrgentAlertTicker` (CLL):** `O(1)` endless wrap-around (`tail.next is head`).
                - **`DealBST` (BST):** `O(log n)` average dynamic lookup/insert/delete without re-sorting!
                """
            )

    st.divider()

    # Interactive Benchmark Runner Controls
    c1, c2, c3, c4 = st.columns([2.0, 2.0, 2.0, 1.8])
    with c1:
        max_lookup_n = st.select_slider(
            "Max Lookup Scale (N)",
            options=[1000, 1500, 2500],
            value=1500,
            key="bench_max_lookup_n",
        )
    with c2:
        max_prune_n = st.select_slider(
            "Max Pruning Scale (N)",
            options=[800, 1200, 2000],
            value=1200,
            key="bench_max_prune_n",
        )
    with c3:
        expired_pct = st.slider(
            "Expired Deal Ratio (%)",
            min_value=10,
            max_value=50,
            value=30,
            step=5,
            key="bench_expired_pct",
        )
    with c4:
        st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
        rerun_clicked = st.button("▶ Re-Run Benchmarks", type="primary", width="stretch")

    with st.spinner("Running pure-Python empirical benchmarks from dsa/benchmarks.py..."):
        lookup_points, pruning_points = _get_or_run_benchmarks(
            max_lookup_n=int(max_lookup_n),
            max_prune_n=int(max_prune_n),
            expired_ratio=expired_pct / 100.0,
            force_rerun=rerun_clicked,
        )

    # -----------------------------------------------------------------------
    # Experiment 1: Deal Lookup (Linear vs Binary vs DealBST)
    # -----------------------------------------------------------------------
    st.markdown("### 1️⃣ Experiment 1: Deal ID Lookup — Linear vs. Binary vs. `DealBST`")
    include_sort_prep = st.checkbox(
        "Overlay Binary Search + Custom Merge Sort Prep Cost (`O(n log n)` on volatile writes)",
        value=False,
        key="bench_overlay_sort_prep",
    )

    lookup_rows = []
    for p in lookup_points:
        lookup_rows.append(
            {
                "N (Deals)": p.dataset_size,
                "Linear Avg Comps": p.linear_avg_comparisons,
                "Binary Avg Comps": p.binary_avg_comparisons,
                "BST Avg Comps": p.bst_avg_comparisons,
                "Binary+Sort Comps": p.binary_with_sort_avg_comparisons,
                "Linear (µs)": p.linear_avg_us,
                "Binary (µs)": p.binary_avg_us,
                "BST (µs)": p.bst_avg_us,
            }
        )
    lookup_df = pd.DataFrame(lookup_rows)

    comp_cols = ["Linear Avg Comps", "Binary Avg Comps", "BST Avg Comps"]
    if include_sort_prep:
        comp_cols.append("Binary+Sort Comps")

    comp_long = lookup_df.melt(
        id_vars=["N (Deals)"],
        value_vars=comp_cols,
        var_name="Algorithm",
        value_name="Avg Key Comparisons",
    )
    time_long = lookup_df.melt(
        id_vars=["N (Deals)"],
        value_vars=["Linear (µs)", "Binary (µs)", "BST (µs)"],
        var_name="Algorithm",
        value_name="Avg Latency (µs)",
    )

    ch1, ch2 = st.columns(2)
    with ch1:
        chart_comp = (
            alt.Chart(comp_long)
            .mark_line(point=True)
            .encode(
                x=alt.X("N (Deals):Q", title="Dataset Size (N)"),
                y=alt.Y("Avg Key Comparisons:Q", title="Avg Key Comparisons"),
                color="Algorithm:N",
                tooltip=["N (Deals)", "Algorithm", "Avg Key Comparisons"],
            )
            .properties(title="Average Comparisons vs. Dataset Size", height=300)
        )
        st.altair_chart(chart_comp, width="stretch")

    with ch2:
        chart_time = (
            alt.Chart(time_long)
            .mark_line(point=True)
            .encode(
                x=alt.X("N (Deals):Q", title="Dataset Size (N)"),
                y=alt.Y("Avg Latency (µs):Q", title="Avg Execution Time (µs)"),
                color="Algorithm:N",
                tooltip=["N (Deals)", "Algorithm", "Avg Latency (µs)"],
            )
            .properties(title="Average Lookup Latency (µs) vs. Dataset Size", height=300)
        )
        st.altair_chart(chart_time, width="stretch")

    st.dataframe(lookup_df, width="stretch", hide_index=True)

    st.divider()

    # -----------------------------------------------------------------------
    # Experiment 2: Expiry Pruning (SLL Unlinking vs Static Array Shifting)
    # -----------------------------------------------------------------------
    st.markdown(
        f"### 2️⃣ Experiment 2: Expiry Pruning (`{expired_pct}%` Expired) — "
        "Singly Linked List vs. Static Array Shifting"
    )

    prune_rows = []
    for p in pruning_points:
        prune_rows.append(
            {
                "N (Deals)": p.dataset_size,
                "Expired (k)": p.expired_count,
                "SLL Pointer Relinks": p.sll_pointer_relinks,
                "Array Element Shifts": p.array_element_shifts,
                "SLL Time (µs)": p.sll_elapsed_us,
                "Array Shift Time (µs)": p.array_elapsed_us,
            }
        )
    prune_df = pd.DataFrame(prune_rows)

    last_p = pruning_points[-1]
    speedup = (
        last_p.array_elapsed_us / last_p.sll_elapsed_us
        if last_p.sll_elapsed_us > 0
        else 1.0
    )
    st.success(
        f"⚡ At **N = {last_p.dataset_size}** (`{last_p.expired_count}` expired deals): "
        f"`ActiveStoreDeals` SLL performed **{last_p.sll_pointer_relinks:,} pointer relinks** "
        f"(**0 shifts**) in `{last_p.sll_elapsed_us:.1f} µs`, while Static Array Shifting incurred "
        f"**{last_p.array_element_shifts:,} element shifts** in `{last_p.array_elapsed_us:.1f} µs` "
        f"(**~{speedup:.1f}× faster** with SLL!)."
    )

    ops_long = prune_df.melt(
        id_vars=["N (Deals)"],
        value_vars=["SLL Pointer Relinks", "Array Element Shifts"],
        var_name="Mutation Metric",
        value_name="Operations Count",
    )
    ptime_long = prune_df.melt(
        id_vars=["N (Deals)"],
        value_vars=["SLL Time (µs)", "Array Shift Time (µs)"],
        var_name="Data Structure",
        value_name="Sweep Time (µs)",
    )

    pc1, pc2 = st.columns(2)
    with pc1:
        chart_ops = (
            alt.Chart(ops_long)
            .mark_line(point=True)
            .encode(
                x=alt.X("N (Deals):Q", title="Dataset Size (N)"),
                y=alt.Y("Operations Count:Q", title="Pointer Relinks vs. Array Shifts"),
                color="Mutation Metric:N",
                tooltip=["N (Deals)", "Mutation Metric", "Operations Count"],
            )
            .properties(title="SLL Pointer Relinks O(k) vs. Array Shifts O(k·n)", height=300)
        )
        st.altair_chart(chart_ops, width="stretch")

    with pc2:
        chart_ptime = (
            alt.Chart(ptime_long)
            .mark_line(point=True)
            .encode(
                x=alt.X("N (Deals):Q", title="Dataset Size (N)"),
                y=alt.Y("Sweep Time (µs):Q", title="Expiry Sweep Time (µs)"),
                color="Data Structure:N",
                tooltip=["N (Deals)", "Data Structure", "Sweep Time (µs)"],
            )
            .properties(title="Expiry Pruning Execution Time (µs)", height=300)
        )
        st.altair_chart(chart_ptime, width="stretch")

    st.dataframe(prune_df, width="stretch", hide_index=True)
