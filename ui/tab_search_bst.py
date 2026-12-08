"""Tab 2: Deal ID Search Arena (Linear vs Binary vs DealBST) & BST Explorer (CLO3 & CLO5)."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from services.radar_engine import RadarEngine
from ui.visualizers import render_bst_diagram


def render_search_bst_tab(engine: RadarEngine) -> None:
    """Render 3-way Deal ID search benchmark arena and live DealBST explorer."""
    st.subheader("🔎 Deal ID Search Arena & Dynamic Binary Search Tree")
    st.caption(
        "Search any `deal_id` to race **Linear Search** `O(n)`, **Binary Search** `O(log n)` "
        "(using our custom Merge Sort snapshot prep), and **`DealBST.search()`** `O(log n)` "
        "side-by-side on live deals."
    )

    inorder_deals = engine.deal_bst.inorder_traversal()
    active_ids = [d.deal_id for d in inorder_deals]

    # Quick-pick chips for effortless live professor demo
    if active_ids:
        root_id = engine.deal_bst.root.deal.deal_id if engine.deal_bst.root else active_ids[0]
        quick_choices = [
            ("BST Root", root_id),
            ("Min ID", active_ids[0]),
            ("Max ID", active_ids[-1]),
            ("Missing ID", 999),
        ]
        q_cols = st.columns(len(quick_choices))
        for col, (label, q_id) in zip(q_cols, quick_choices):
            if col.button(f"Try {label} (#{q_id})", key=f"quick_search_{label}", width="stretch"):
                st.session_state["search_target_input"] = q_id
                engine.compare_all_searches(q_id)
                st.rerun()

    c_in, c_btn = st.columns([3.0, 1.5])
    default_id = st.session_state.get(
        "search_target_input",
        active_ids[len(active_ids) // 2] if active_ids else 150,
    )
    with c_in:
        target_id = st.number_input(
            "Enter Deal ID to Search",
            min_value=1,
            max_value=999999,
            value=int(default_id),
            step=1,
            key="search_target_widget",
        )
    with c_btn:
        st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
        if st.button("🚀 Run 3-Way Search Race", type="primary", width="stretch"):
            st.session_state["search_target_input"] = int(target_id)
            engine.compare_all_searches(int(target_id))
            st.rerun()

    # Render 3-way comparison results
    if engine.last_search_results is not None:
        results = engine.last_search_results
        lin = results["linear"]
        bin_res = results["binary"]
        bst_res = results["bst"]

        found = bst_res.found_deal
        if found is not None:
            c_msg, c_insp = st.columns([5.5, 1.8])
            c_msg.success(
                f"✅ Found **#{found.deal_id} {found.item_name}** — **{found.discount_percent:.0f}% OFF** "
                f"(`${found.discounted_price:.2f}`) at **{found.store_name}** | ⏳ `{found.hours_until_expiry:.1f}h`"
            )
            if c_insp.button("🔍 Inspect (DLL)", key="search_inspect_found", width="stretch"):
                engine.inspect_deal(found)
                st.rerun()
        else:
            st.warning(
                f"❌ Deal ID `#{engine.last_search_target_id}` was not found across active deals "
                "(may have expired or never existed)."
            )

        col_lin, col_bin, col_bst = st.columns(3)

        with col_lin:
            with st.container(border=True):
                st.markdown("#### 1. Linear Search (`O(n)`)")
                st.metric("Key Comparisons", lin.comparisons)
                st.caption(f"Latency: `{lin.elapsed_ns / 1000.0:.2f} µs` | Prep Sort: `0`")
                trace = " → ".join(f"#{i}" for i in lin.visited_ids[:12])
                if len(lin.visited_ids) > 12:
                    trace += f" → ... ({len(lin.visited_ids)} total)"
                st.code(trace or "(empty)", language="text")

        with col_bin:
            with st.container(border=True):
                st.markdown("#### 2. Binary Search (`O(log n)`)")
                st.metric(
                    "Search Comparisons",
                    bin_res.comparisons,
                    delta=f"+{bin_res.prep_comparisons} sort prep",
                    delta_color="off",
                )
                st.caption(
                    f"Search Latency: `{bin_res.elapsed_ns / 1000.0:.2f} µs` "
                    "(snapshot sorted via custom Merge Sort)"
                )
                trace = " → ".join(f"#{i}" for i in bin_res.visited_ids)
                st.code(trace or "(empty)", language="text")

        with col_bst:
            with st.container(border=True):
                st.markdown("#### 3. DealBST Search (`O(log n)` avg)")
                st.metric(
                    "Tree Comparisons",
                    bst_res.comparisons,
                    delta="0 re-sort overhead",
                    delta_color="normal",
                )
                st.caption(
                    f"Latency: `{bst_res.elapsed_ns / 1000.0:.2f} µs` | "
                    f"BST Height: `h={engine.deal_bst.height()}`"
                )
                trace = " → ".join(f"#{i}" for i in bst_res.visited_ids)
                st.code(trace or "(empty)", language="text")

    st.divider()

    # Live BST Visual Diagram + In-Order Traversal Table (CLO5 Proof)
    st.markdown("### 🌳 Live `DealBST` Structure & In-Order Traversal (`Left → Root → Right`)")
    b1, b2, b3, b4 = st.columns([1.4, 1.4, 1.4, 1.8])
    b1.metric("BST Active Nodes", len(engine.deal_bst))
    b2.metric("BST Height", engine.deal_bst.height())
    b3.metric(
        "Root Deal ID",
        f"#{engine.deal_bst.root.deal.deal_id}" if engine.deal_bst.root else "None",
    )
    with b4:
        use_text_tree = st.checkbox(
            "Text Tree Fallback",
            value=False,
            key="bst_text_fallback_toggle",
        )

    highlight_ids = (
        engine.last_search_results["bst"].visited_ids
        if engine.last_search_results is not None
        else None
    )
    render_bst_diagram(
        engine.deal_bst,
        highlight_ids=highlight_ids,
        use_text_fallback=use_text_tree,
    )

    if inorder_deals:
        df = pd.DataFrame(
            [
                {
                    "Deal ID (BST Key)": d.deal_id,
                    "Item Name": d.item_name,
                    "Store": d.store_name,
                    "Category": d.category,
                    "Discount %": f"{d.discount_percent:.1f}%",
                    "Clearance ($)": f"${d.discounted_price:.2f}",
                    "Expires In (h)": d.hours_until_expiry,
                }
                for d in inorder_deals
            ]
        )
        st.dataframe(df, width="stretch", hide_index=True)
    else:
        st.info("`DealBST` is currently empty.")
