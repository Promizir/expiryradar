"""Custom CSS styling for ExpiryRadar's hyperlocal clearance platform UI."""

from __future__ import annotations

import streamlit as st


def apply_custom_styles() -> None:
    """Inject clean retail-aggregator CSS badges, ticker banners, and deal cards."""
    st.markdown(
        """
        <style>
        .urgent-banner {
            background: linear-gradient(90deg, #7f1d1d 0%, #b91c1c 50%, #991b1b 100%);
            border: 1px solid #ef4444;
            border-radius: 12px;
            padding: 14px 18px;
            color: #ffffff;
            margin-bottom: 12px;
        }
        .urgent-badge {
            display: inline-block;
            background: #fef08a;
            color: #7f1d1d;
            font-weight: 800;
            font-size: 0.75rem;
            padding: 2px 8px;
            border-radius: 999px;
            letter-spacing: 0.04em;
            margin-right: 8px;
        }
        .deal-card {
            border: 1px solid rgba(148, 163, 184, 0.30);
            border-radius: 12px;
            padding: 14px 16px;
            margin-bottom: 8px;
            background: rgba(30, 41, 59, 0.06);
        }
        .deal-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 6px;
        }
        .deal-id-pill {
            font-family: monospace;
            font-size: 0.78rem;
            font-weight: 700;
            padding: 2px 8px;
            border-radius: 6px;
            background: rgba(59, 130, 246, 0.16);
            color: #2563eb;
        }
        .discount-pill {
            font-size: 0.80rem;
            font-weight: 800;
            padding: 3px 9px;
            border-radius: 999px;
            background: #16a34a;
            color: #ffffff;
        }
        .expiry-urgent {
            color: #dc2626;
            font-weight: 700;
            font-size: 0.85rem;
        }
        .expiry-soon {
            color: #d97706;
            font-weight: 700;
            font-size: 0.85rem;
        }
        .expiry-safe {
            color: #059669;
            font-weight: 600;
            font-size: 0.85rem;
        }
        .price-now {
            font-size: 1.25rem;
            font-weight: 800;
            margin-right: 8px;
        }
        .price-orig {
            text-decoration: line-through;
            opacity: 0.65;
            font-size: 0.92rem;
        }
        .meta-line {
            font-size: 0.84rem;
            opacity: 0.85;
            margin-top: 4px;
            margin-bottom: 6px;
        }
        .chain-strip {
            font-family: monospace;
            font-size: 0.82rem;
            padding: 8px 12px;
            border-radius: 8px;
            background: rgba(15, 23, 42, 0.08);
            overflow-x: auto;
            white-space: nowrap;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
