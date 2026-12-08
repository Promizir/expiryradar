"""Live Code & Complexity Inspector panel for live academic grading demos."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

from services.radar_engine import RadarEngine
from ui.visualizers import render_linked_list_chain

_DSA_DIR = Path(__file__).resolve().parent.parent / "dsa"

_DSA_SOURCE_FILES: list[tuple[str, str]] = [
    ("CLO1 & CLO4 — Singly Linked List (dsa/singly_linked_list.py)", "singly_linked_list.py"),
    ("CLO4 — Doubly Linked List (dsa/doubly_linked_list.py)", "doubly_linked_list.py"),
    ("CLO4 — Circular Linked List (dsa/circular_linked_list.py)", "circular_linked_list.py"),
    ("CLO3 — Custom Merge & Quick Sort (dsa/sorting.py)", "sorting.py"),
    ("CLO3 — Linear & Binary Search (dsa/searching.py)", "searching.py"),
    ("CLO5 — Binary Search Tree (dsa/bst.py)", "bst.py"),
    ("CLO5 — Adjacency-List Graph + BFS (dsa/graph.py)", "graph.py"),
    ("CLO1 & CLO2 — Benchmarks Engine (dsa/benchmarks.py)", "benchmarks.py"),
    ("Domain Models (dsa/models.py)", "models.py"),
]


def render_complexity_inspector(engine: RadarEngine) -> None:
    """Render the live Code & Complexity Inspector with telemetry, pointers, and source code."""
    with st.expander("🔬 Live Code & Complexity Inspector (CLO1–CLO5 Grading Panel)", expanded=True):
        sll_total = engine.store_directory.total_deal_count()
        bst_total = len(engine.deal_bst)
        cll_valid = engine.urgent_ticker.verify_circular_invariant()

        c1, c2, c3, c4, c5 = st.columns(5)
        c1.metric("Active Deals (SLL)", sll_total)
        c2.metric("BST / SLL In-Sync", "✅ Yes" if sll_total == bst_total else "❌ Drift")
        c3.metric("CLL tail.next is head", "✅ True" if cll_valid else "❌ False")
        c4.metric("DLL History Nodes", len(engine.browsing_history))
        c5.metric(
            "Graph Size",
            f"{engine.network_graph.vertex_count()}V / {engine.network_graph.edge_count}E",
        )

        sub_log, sub_mem, sub_code = st.tabs(
            [
                "📋 Live Operation Telemetry",
                "🔗 Live Linked-List Pointer States",
                "📄 Pure dsa/ Source Code Viewer",
            ]
        )

        with sub_log:
            if not engine.telemetry_log:
                st.caption("Interact with any tab to record live operation counts.")
            else:
                df = pd.DataFrame(
                    [
                        {
                            "#": e.seq,
                            "Clock": e.clock_label,
                            "Action": e.action,
                            "DSA Structure / Algorithm": e.structure_or_algo,
                            "Big-O": e.complexity,
                            "Exact Operation Counts": e.metrics_summary,
                            "Time (µs)": e.elapsed_us,
                        }
                        for e in engine.telemetry_log[:25]
                    ]
                )
                st.dataframe(df, width="stretch", hide_index=True)

        with sub_mem:
            render_linked_list_chain(
                engine.urgent_ticker.to_ring_list(),
                variant="CLL",
                title=f"UrgentAlertTicker (Circular Linked List — size={len(engine.urgent_ticker)})",
            )
            st.markdown("")
            render_linked_list_chain(
                engine.browsing_history.to_annotated_list(),
                variant="DLL",
                title=f"BrowsingHistory (Doubly Linked List — size={len(engine.browsing_history)})",
            )
            st.markdown("")
            st.markdown("**Per-Store `ActiveStoreDeals` (Singly Linked Lists):**")
            for store_sll in engine.store_directory.iter_stores():
                nodes_info = [(d, False) for d in store_sll.to_list()]
                render_linked_list_chain(
                    nodes_info,
                    variant="SLL",
                    title=f"{store_sll.store_name} (size={store_sll.size})",
                )

        with sub_code:
            labels = [label for label, _fname in _DSA_SOURCE_FILES]
            selected_label = st.selectbox(
                "Inspect Pure Textbook Python File inside `dsa/` (Zero UI / Forbidden Built-ins)",
                options=labels,
                key="inspector_code_file_select",
            )
            fname = dict(_DSA_SOURCE_FILES)[selected_label]
            target_path = _DSA_DIR / fname
            if target_path.exists():
                code_text = target_path.read_text(encoding="utf-8")
                st.caption(f"Showing `dsa/{fname}` ({len(code_text.splitlines())} lines)")
                st.code(code_text, language="python", line_numbers=True)
            else:
                st.error(f"Source file not found: {target_path}")
