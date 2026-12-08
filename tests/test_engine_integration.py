"""End-to-end integration tests for RadarEngine synchronized DSA workflows."""

from __future__ import annotations

import pytest

from services.radar_engine import RadarEngine


def test_engine_seeded_bootstrap_invariants() -> None:
    engine = RadarEngine.create_seeded()

    assert engine.store_directory.total_deal_count() == 24
    assert len(engine.deal_bst) == 24
    assert len(engine.urgent_ticker) == 6
    assert engine.urgent_ticker.verify_circular_invariant() is True
    assert engine.network_graph.vertex_count() == 16
    assert len(engine.telemetry_log) >= 1


def test_engine_multi_hour_pruning_keeps_sll_bst_and_cll_in_sync() -> None:
    engine = RadarEngine.create_seeded()

    # Hour +1: Wave A (6 deals) expires, Wave B (6 deals) enters Urgent CLL
    report1 = engine.advance_time_by_hours(1.0)
    assert len(report1.pruned_deals) == 6
    assert report1.bst_deletions == 6
    assert report1.newly_urgent_count == 6
    assert engine.store_directory.total_deal_count() == 18
    assert len(engine.deal_bst) == 18
    assert len(engine.urgent_ticker) == 6
    assert engine.urgent_ticker.verify_circular_invariant() is True
    assert engine.simulated_hours_elapsed == 1.0

    # Verify pruned IDs are truly gone from DealBST
    for expired in report1.pruned_deals:
        assert engine.deal_bst.search(expired.deal_id).found_deal is None

    # Hour +2: Wave B expires, Wave C promotes
    report2 = engine.advance_time_by_hours(1.0)
    assert len(report2.pruned_deals) == 6
    assert engine.store_directory.total_deal_count() == 12
    assert len(engine.deal_bst) == 12
    assert len(engine.urgent_ticker) == 6
    assert engine.urgent_ticker.verify_circular_invariant() is True


def test_engine_add_live_deal_search_sort_history_and_bfs() -> None:
    engine = RadarEngine.create_seeded()

    # Add an urgent flash deal (< 1.0h) live
    deal, _summary = engine.add_new_deal(
        item_name="Flash Chocolate Tart",
        store_name="Golden Crust Bakery",
        category="Bakery",
        original_price=12.0,
        discounted_price=3.6,
        hours_until_expiry=0.5,
    )
    assert deal.deal_id == 200
    assert deal.discount_percent == 70.0
    assert engine.store_directory.total_deal_count() == 25
    assert len(engine.deal_bst) == 25
    assert len(engine.urgent_ticker) == 7
    assert engine.urgent_ticker.contains_id(200) is True

    # Duplicate manual ID must fail
    with pytest.raises(ValueError):
        engine.add_new_deal(
            item_name="Dup",
            store_name="Golden Crust Bakery",
            category="Bakery",
            original_price=10.0,
            discounted_price=5.0,
            hours_until_expiry=2.0,
            deal_id=200,
        )

    # 3-way search finds the newly added deal across Linear, Binary, and BST
    search_res = engine.compare_all_searches(200)
    assert search_res["linear"].found_deal is deal
    assert search_res["binary"].found_deal is deal
    assert search_res["bst"].found_deal is deal

    # Sorting feed via both Merge Sort and Quick Sort
    m_res = engine.get_feed_deals("Merge Sort", "discount_percent")
    q_res = engine.get_feed_deals("Quick Sort", "discount_percent")
    assert [d.deal_id for d in m_res.sorted_deals] == [d.deal_id for d in q_res.sorted_deals]

    # DLL History navigation
    d_first = m_res.sorted_deals[0]
    d_second = m_res.sorted_deals[1]
    engine.inspect_deal(d_first)
    engine.inspect_deal(d_second)
    assert engine.navigate_history_back() is d_first
    assert engine.navigate_history_forward() is d_second

    # CLL Ticker step
    next_urgent, _wrapped = engine.step_urgent_ticker()
    assert next_urgent is not None

    # Graph BFS discovery
    bfs_res = engine.discover_nearby_outlets("Downtown Galleria", max_hops=2)
    assert bfs_res.vertices_visited > 1
    assert len(bfs_res.hop_groups) >= 1
