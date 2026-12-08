"""Shared persistent Streamlit UI widgets for ExpiryRadar.

Includes:
- Top Urgent Alert Ticker Banner (Circular Linked List — CLO4)
- Persistent Browsing History Bar (Doubly Linked List Back/Forward — CLO4)
- Sidebar Simulator (+1h Passing), Add New Deal Form, & Inspector Toggle
- Reusable Retail Deal Card
"""

from __future__ import annotations

import html

import streamlit as st

from dsa.models import Deal
from services.radar_engine import RadarEngine


def render_urgent_ticker_banner(engine: RadarEngine) -> None:
    """Render the top rotating <= 1.0h flash banner powered by UrgentAlertTicker (CLL)."""
    ticker = engine.urgent_ticker
    current = ticker.current_deal()

    if current is None:
        st.info(
            "⏱️ **Urgent Alert Ticker (Circular Linked List):** No flash deals expiring "
            "within 1.0 hour right now. Simulate time passing or add a `< 1.0h` deal in the sidebar."
        )
        return

    ring = ticker.to_ring_list()
    pos = 1
    for idx, (deal, is_curr) in enumerate(ring, start=1):
        if is_curr:
            pos = idx
            break

    wrap_tag = " | 🔁 Wrapped tail.next → head!" if engine.last_ticker_wrapped else ""
    safe_item = html.escape(current.item_name)
    safe_store = html.escape(current.store_name)
    safe_cat = html.escape(current.category)

    col_banner, col_next, col_inspect = st.columns([6.5, 1.8, 1.4])
    with col_banner:
        st.markdown(
            f"""
            <div class="urgent-banner">
                <span class="urgent-badge">⚡ URGENT FLASH &le; 1h</span>
                <strong>#{current.deal_id} {safe_item}</strong> &mdash;
                <span>{current.discount_percent:.0f}% OFF</span>
                (<strong>${current.discounted_price:.2f}</strong>
                <span style="text-decoration:line-through; opacity:0.8;">${current.original_price:.2f}</span>)
                &bull; {safe_store} ({safe_cat}) &bull;
                <strong>⏳ {current.hours_until_expiry:.1f}h left</strong><br/>
                <span style="font-size:0.78rem; opacity:0.9;">
                    Circular Linked List Ring: Node {pos} of {len(ticker)}
                    (<code>tail.next is head</code>: {ticker.verify_circular_invariant()}){wrap_tag}
                </span>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col_next:
        if st.button("⏭ Next Urgent Deal", key="cll_next_btn", width="stretch"):
            engine.step_urgent_ticker()
            st.rerun()
    with col_inspect:
        if st.button("🔍 Inspect", key="cll_inspect_btn", width="stretch"):
            engine.inspect_deal(current)
            st.rerun()


def render_browsing_history_bar(engine: RadarEngine) -> None:
    """Render browser-style O(1) Back/Forward navigation powered by BrowsingHistory (DLL)."""
    history = engine.browsing_history
    current = history.current_deal()

    with st.container(border=True):
        c_title, c_back, c_fwd, c_clear = st.columns([5.2, 1.5, 1.5, 1.2])
        with c_title:
            st.markdown(
                f"**🧭 Deal Browsing History (`Doubly Linked List` — O(1) Back/Forward)** "
                f"&nbsp;|&nbsp; `{len(history)}` visited"
            )
        with c_back:
            if st.button(
                "⬅ Back",
                key="dll_back_btn",
                disabled=not history.can_go_back(),
                width="stretch",
            ):
                engine.navigate_history_back()
                st.rerun()
        with c_fwd:
            if st.button(
                "Forward ➡",
                key="dll_fwd_btn",
                disabled=not history.can_go_forward(),
                width="stretch",
            ):
                engine.navigate_history_forward()
                st.rerun()
        with c_clear:
            if st.button(
                "Clear",
                key="dll_clear_btn",
                disabled=history.is_empty(),
                width="stretch",
            ):
                history.clear()
                st.rerun()

        if current is None:
            st.caption(
                "Click **Inspect Deal** on any deal card (or the Urgent Ticker above) to push "
                "a `DLLNode` into `BrowsingHistory` and step Back/Forward in O(1)."
            )
        else:
            status_badge = (
                "🔴 EXPIRED SINCE VIEWING"
                if current.is_expired
                else ("⚡ URGENT" if current.is_urgent else "🟢 ACTIVE")
            )
            st.markdown(
                f"**Currently Inspecting:** `#{current.deal_id}` **{current.item_name}** — "
                f"**{current.discount_percent:.0f}% OFF** (`${current.discounted_price:.2f}` "
                f"from `${current.original_price:.2f}`) at **{current.store_name}** "
                f"({current.category}) | ⏳ `{current.hours_until_expiry:.1f}h` | {status_badge}"
            )

            # Live DLL pointer chain preview
            annotated = history.to_annotated_list()
            parts: list[str] = ["None ⟵"]
            for idx, (deal, is_curr) in enumerate(annotated):
                token = f"[★ #{deal.deal_id}]" if is_curr else f"[#{deal.deal_id}]"
                parts.append(token)
                if idx < len(annotated) - 1:
                    parts.append("⇄")
            parts.append("⟶ None")
            st.markdown(
                f'<div class="chain-strip">{" ".join(parts)}</div>',
                unsafe_allow_html=True,
            )


def render_sidebar_controls(engine: RadarEngine) -> bool:
    """Render sidebar time-step simulator, Add Deal form, live stats, and inspector toggle.

    Returns:
        Boolean indicating whether the "Code & Complexity Inspector" is enabled.
    """
    with st.sidebar:
        st.title("📡 ExpiryRadar")
        st.caption("Hyperlocal Near-Expiry Deal Aggregator (Pure Python DSA Engine)")

        # Live Global Structural Counters
        col1, col2 = st.columns(2)
        col1.metric("Active Deals (SLL)", engine.store_directory.total_deal_count())
        col2.metric("Urgent Ring (CLL)", len(engine.urgent_ticker))
        col3, col4 = st.columns(2)
        col3.metric("BST Nodes / Height", f"{len(engine.deal_bst)} / h={engine.deal_bst.height()}")
        col4.metric("Sim Clock", f"T+{engine.simulated_hours_elapsed:.1f}h")

        st.divider()

        # 1. Simulate 1 Hour Passing (CLO1 + CLO4 + CLO5)
        st.subheader("⏱️ Time Simulation")
        if st.button(
            "⏩ Simulate 1 Hour Passing (-1.0h)",
            key="sim_plus_1h_btn",
            type="primary",
            width="stretch",
        ):
            report = engine.advance_time_by_hours(1.0)
            st.toast(
                f"Pruned {len(report.pruned_deals)} expired deals "
                f"({report.pointer_relinks} SLL relinks, 0 shifts) | "
                f"+{report.newly_urgent_count} promoted to Urgent CLL!",
                icon="⏱️",
            )
            st.rerun()

        if engine.last_pruning_report is not None:
            rep = engine.last_pruning_report
            with st.expander(
                f"Last Sweep Summary ({len(rep.pruned_deals)} pruned)", expanded=True
            ):
                st.caption(
                    f"• SLL nodes traversed: **{rep.nodes_traversed}**\n"
                    f"• SLL pointer relinks: **{rep.pointer_relinks}** (`0` array shifts)\n"
                    f"• BST 3-case deletions: **{rep.bst_deletions}** ({rep.bst_comparisons} comps)\n"
                    f"• Promoted to Urgent CLL: **+{rep.newly_urgent_count}**"
                )
                if rep.pruned_deals:
                    pruned_names = ", ".join(
                        f"#{d.deal_id} {d.item_name}" for d in rep.pruned_deals
                    )
                    st.caption(f"**Removed:** {pruned_names}")

        st.divider()

        # 2. Add New Deal Live Form
        with st.expander("➕ Add Live Clearance Deal", expanded=False):
            with st.form("add_deal_form", clear_on_submit=True):
                item_name = st.text_input(
                    "Item Name", placeholder="e.g., Fresh Croissant Box"
                )
                store_name = st.selectbox("Store", options=engine.get_store_names())
                category = st.selectbox("Category", options=engine.get_category_names())
                c_orig, c_disc = st.columns(2)
                orig_price = c_orig.number_input(
                    "Original ($)", min_value=1.0, max_value=200.0, value=10.0, step=0.5
                )
                disc_price = c_disc.number_input(
                    "Clearance ($)", min_value=0.5, max_value=200.0, value=3.5, step=0.5
                )
                hours_left = st.slider(
                    "Hours Until Expiry",
                    min_value=0.2,
                    max_value=8.0,
                    value=0.6,
                    step=0.1,
                    help="Set <= 1.0h to watch it immediately enter the Circular Urgent Ticker!",
                )
                submitted = st.form_submit_button("Add Deal to SLL + BST", width="stretch")

                if submitted:
                    if not item_name.strip():
                        st.error("Please enter an item name.")
                    elif disc_price > orig_price:
                        st.error("Clearance price cannot exceed original price.")
                    else:
                        new_deal, msg = engine.add_new_deal(
                            item_name=item_name,
                            store_name=store_name,
                            category=category,
                            original_price=orig_price,
                            discounted_price=disc_price,
                            hours_until_expiry=hours_left,
                        )
                        st.toast(f"Added #{new_deal.deal_id} ({new_deal.discount_percent:.0f}% OFF)", icon="✅")
                        st.success(msg)
                        st.rerun()

        st.divider()

        # 3. Code & Complexity Inspector Toggle + Reset
        show_inspector = st.toggle(
            "🔬 Code & Complexity Inspector",
            value=True,
            key="show_complexity_inspector",
            help="Show real-time operation counts (comparisons, pointer relinks, BFS hops).",
        )

        if st.button("🔄 Reset Demo Dataset (24 Deals)", key="reset_seed_btn", width="stretch"):
            engine.reset_to_seed()
            st.toast("Reset all 5 DSA structures to the 24-deal seed dataset.", icon="🔄")
            st.rerun()

    return show_inspector


def render_deal_card(deal: Deal, engine: RadarEngine, key_prefix: str) -> None:
    """Render a single hyperlocal clearance deal card with an Inspect (DLL) button."""
    if deal.hours_until_expiry <= 1.0:
        exp_cls = "expiry-urgent"
        exp_icon = "🔥"
    elif deal.hours_until_expiry <= 2.5:
        exp_cls = "expiry-soon"
        exp_icon = "⏳"
    else:
        exp_cls = "expiry-safe"
        exp_icon = "🕒"

    safe_item = html.escape(deal.item_name)
    safe_store = html.escape(deal.store_name)
    safe_cat = html.escape(deal.category)

    st.markdown(
        f"""
        <div class="deal-card">
            <div class="deal-header">
                <span class="deal-id-pill">ID #{deal.deal_id}</span>
                <span class="discount-pill">{deal.discount_percent:.0f}% OFF</span>
            </div>
            <div style="font-weight:700; font-size:1.02rem; margin-bottom:4px;">{safe_item}</div>
            <div>
                <span class="price-now">${deal.discounted_price:.2f}</span>
                <span class="price-orig">${deal.original_price:.2f}</span>
            </div>
            <div class="meta-line">🏪 {safe_store} &nbsp;&bull;&nbsp; 🏷️ {safe_cat}</div>
            <div class="{exp_cls}">{exp_icon} Expires in {deal.hours_until_expiry:.1f}h</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if st.button(
        "🔍 Inspect Deal (Push to DLL)",
        key=f"{key_prefix}_inspect_{deal.deal_id}",
        width="stretch",
    ):
        engine.inspect_deal(deal)
        st.rerun()
