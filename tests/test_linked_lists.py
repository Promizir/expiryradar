"""Unit tests for Deal model, Singly Linked List (ActiveStoreDeals, StoreDirectory),
and deterministic multi-wave seed dataset (Phase 1).
"""

from __future__ import annotations

import pytest

from data.seed_deals import (
    SEED_CATEGORIES,
    SEED_MALLS,
    SEED_STORES,
    get_seed_deals,
    get_seed_network_spec,
)
from dsa.models import Deal
from dsa.singly_linked_list import ActiveStoreDeals, StoreDirectory


def _make_deal(deal_id: int, hours: float, store: str = "GreenLeaf Supermarket") -> Deal:
    return Deal(
        deal_id=deal_id,
        item_name=f"Item {deal_id}",
        store_name=store,
        category="Bakery",
        original_price=10.0,
        discounted_price=4.0,
        hours_until_expiry=hours,
    )


# ---------------------------------------------------------------------------
# Deal Model Tests
# ---------------------------------------------------------------------------


def test_deal_auto_discount_and_flags() -> None:
    deal = _make_deal(101, hours=0.5)
    assert deal.discount_percent == 60.0
    assert deal.is_urgent is True
    assert deal.is_expired is False

    expired = _make_deal(102, hours=0.0)
    assert expired.is_expired is True
    assert expired.is_urgent is False


def test_deal_validation_errors() -> None:
    with pytest.raises(ValueError):
        Deal(0, "Bread", "Store", "Bakery", 5.0, 2.0)
    with pytest.raises(ValueError):
        Deal(1, "Bread", "Store", "Bakery", 5.0, 6.0)
    with pytest.raises(ValueError):
        Deal(1, "", "Store", "Bakery", 5.0, 2.0)


# ---------------------------------------------------------------------------
# Singly Linked List (ActiveStoreDeals) Tests
# ---------------------------------------------------------------------------


def test_sll_insert_head_and_tail_pointers() -> None:
    sll = ActiveStoreDeals("Golden Crust Bakery")
    assert sll.is_empty()
    assert len(sll) == 0

    sll.insert_tail(_make_deal(20, 2.0))
    assert sll.head is not None and sll.tail is not None
    assert sll.head is sll.tail
    assert sll.head.deal.deal_id == 20

    sll.insert_head(_make_deal(10, 1.5))
    sll.insert_tail(_make_deal(30, 3.0))

    assert len(sll) == 3
    assert [d.deal_id for d in sll.to_list()] == [10, 20, 30]
    assert sll.head.deal.deal_id == 10
    assert sll.tail.deal.deal_id == 30
    assert sll.tail.next is None


def test_sll_delete_by_id_all_positions() -> None:
    sll = ActiveStoreDeals("CarePlus Pharmacy")
    for deal_id in (1, 2, 3, 4):
        sll.insert_tail(_make_deal(deal_id, 2.0))

    # Delete middle
    removed, traversed, relinks = sll.delete_by_id(2)
    assert removed is not None and removed.deal_id == 2
    assert traversed == 2 and relinks == 1
    assert [d.deal_id for d in sll.to_list()] == [1, 3, 4]

    # Delete head
    removed, _, _ = sll.delete_by_id(1)
    assert removed is not None and removed.deal_id == 1
    assert sll.head is not None and sll.head.deal.deal_id == 3

    # Delete tail
    removed, _, _ = sll.delete_by_id(4)
    assert removed is not None and removed.deal_id == 4
    assert sll.tail is not None and sll.tail.deal.deal_id == 3
    assert sll.head is sll.tail

    # Delete last remaining node
    removed, _, _ = sll.delete_by_id(3)
    assert removed is not None and removed.deal_id == 3
    assert sll.head is None and sll.tail is None and len(sll) == 0

    # Delete missing
    missing, traversed, relinks = sll.delete_by_id(999)
    assert missing is None and traversed == 0 and relinks == 0


def test_sll_decrement_and_prune_consecutive_head_middle_tail() -> None:
    sll = ActiveStoreDeals("FreshMart Express")
    # Head expires, middle survives, two consecutive expire, tail survives, final tail expires
    sll.insert_tail(_make_deal(1, 0.5))  # expires
    sll.insert_tail(_make_deal(2, 2.5))  # survives (1.5)
    sll.insert_tail(_make_deal(3, 1.0))  # expires (0.0)
    sll.insert_tail(_make_deal(4, 0.2))  # expires (-0.8)
    sll.insert_tail(_make_deal(5, 3.0))  # survives (2.0)
    sll.insert_tail(_make_deal(6, 0.9))  # expires (-0.1)

    pruned, traversed, relinks = sll.decrement_and_prune_expired(1.0)
    assert [d.deal_id for d in pruned] == [1, 3, 4, 6]
    assert [d.deal_id for d in sll.to_list()] == [2, 5]
    assert traversed == 6
    assert relinks >= 4
    assert sll.head is not None and sll.head.deal.deal_id == 2
    assert sll.tail is not None and sll.tail.deal.deal_id == 5
    assert sll.tail.next is None
    assert len(sll) == 2


def test_sll_prune_all_nodes_resets_head_and_tail() -> None:
    sll = ActiveStoreDeals("Sunrise Boulangerie")
    sll.insert_tail(_make_deal(1, 0.4))
    sll.insert_tail(_make_deal(2, 0.8))

    pruned, traversed, _ = sll.decrement_and_prune_expired(1.0)
    assert len(pruned) == 2
    assert traversed == 2
    assert sll.head is None
    assert sll.tail is None
    assert len(sll) == 0


def test_sll_prune_currently_expired_does_not_decrement() -> None:
    sll = ActiveStoreDeals("Harvest Grocers")
    sll.insert_tail(_make_deal(1, -0.5))
    sll.insert_tail(_make_deal(2, 1.5))

    pruned, _, _ = sll.prune_currently_expired()
    assert [d.deal_id for d in pruned] == [1]
    remaining = sll.to_list()
    assert len(remaining) == 1
    assert remaining[0].hours_until_expiry == 1.5


# ---------------------------------------------------------------------------
# StoreDirectory & Multi-Wave Seed Dataset Tests
# ---------------------------------------------------------------------------


def test_seed_deals_multi_wave_structure_and_directory_pruning() -> None:
    deals = get_seed_deals()
    assert len(deals) == 24
    assert len({d.deal_id for d in deals}) == 24

    stores_seen = {d.store_name for d in deals}
    categories_seen = {d.category for d in deals}
    assert len(stores_seen) == len(SEED_STORES) == 8
    assert categories_seen == set(SEED_CATEGORIES)

    # Verify 4 deliberate waves of 6 deals each
    wave_a = [d for d in deals if 0.0 < d.hours_until_expiry <= 1.0]
    wave_b = [d for d in deals if 1.0 < d.hours_until_expiry <= 2.0]
    wave_c = [d for d in deals if 2.0 < d.hours_until_expiry <= 3.0]
    wave_d = [d for d in deals if d.hours_until_expiry > 3.0]
    assert (len(wave_a), len(wave_b), len(wave_c), len(wave_d)) == (6, 6, 6, 6)

    # Load into StoreDirectory and simulate 3 consecutive hours passing
    directory = StoreDirectory()
    for deal in deals:
        directory.insert_deal(deal)

    assert directory.store_count == 8
    assert directory.total_deal_count() == 24

    pruned_h1, traversed_h1, _, _ = directory.decrement_and_prune_all(1.0)
    assert len(pruned_h1) == 6
    assert traversed_h1 == 24
    assert directory.total_deal_count() == 18

    pruned_h2, _, _, _ = directory.decrement_and_prune_all(1.0)
    assert len(pruned_h2) == 6
    assert directory.total_deal_count() == 12

    pruned_h3, _, _, _ = directory.decrement_and_prune_all(1.0)
    assert len(pruned_h3) == 6
    assert directory.total_deal_count() == 6


def test_seed_network_spec_referential_integrity() -> None:
    vertices, edges = get_seed_network_spec()
    vertex_names = {name for name, _vtype, _zone in vertices}
    assert len(vertices) == len(SEED_MALLS) + len(SEED_STORES) + len(SEED_CATEGORIES)
    assert len(edges) >= 16

    for name_a, name_b, edge_type, label in edges:
        assert name_a in vertex_names, f"Unknown edge source: {name_a}"
        assert name_b in vertex_names, f"Unknown edge target: {name_b}"
        assert edge_type in ("WALKING", "CATEGORY")
        assert label.strip() != ""


# ---------------------------------------------------------------------------
# Doubly Linked List (BrowsingHistory) Tests
# ---------------------------------------------------------------------------


def test_dll_visit_back_forward_and_branch_truncation() -> None:
    from dsa.doubly_linked_list import BrowsingHistory

    history = BrowsingHistory()
    assert history.is_empty()
    assert not history.can_go_back()
    assert not history.can_go_forward()
    assert history.go_back() == (None, 0)
    assert history.go_forward() == (None, 0)

    d1, d2, d3, d4 = _make_deal(1, 2.0), _make_deal(2, 2.0), _make_deal(3, 2.0), _make_deal(4, 2.0)

    history.visit(d1)
    # Consecutive duplicate visit should be a no-op
    assert history.visit(d1) == (0, 0)
    history.visit(d2)
    history.visit(d3)

    assert len(history) == 3
    assert history.current_deal() is d3
    assert history.can_go_back() and not history.can_go_forward()

    # Step back twice in O(1)
    back1, hops1 = history.go_back()
    assert back1 is d2 and hops1 == 1
    assert history.can_go_back() and history.can_go_forward()

    back2, hops2 = history.go_back()
    assert back2 is d1 and hops2 == 1
    assert not history.can_go_back() and history.can_go_forward()

    # Step forward once to d2, then visit d4 -> truncates d3
    fwd, hops3 = history.go_forward()
    assert fwd is d2 and hops3 == 1

    updates, truncated = history.visit(d4)
    assert updates > 0
    assert truncated == 1
    assert len(history) == 3
    assert history.current_deal() is d4
    assert not history.can_go_forward()
    assert [(d.deal_id, is_curr) for d, is_curr in history.to_annotated_list()] == [
        (1, False),
        (2, False),
        (4, True),
    ]


def test_dll_max_capacity_evicts_oldest_head() -> None:
    from dsa.doubly_linked_list import BrowsingHistory

    history = BrowsingHistory(max_capacity=3)
    for idx in (1, 2, 3, 4):
        history.visit(_make_deal(idx, 2.0))

    assert len(history) == 3
    assert [d.deal_id for d, _ in history.to_annotated_list()] == [2, 3, 4]
    assert history.head is not None and history.head.prev is None


# ---------------------------------------------------------------------------
# Circular Linked List (UrgentAlertTicker) Tests
# ---------------------------------------------------------------------------


def test_cll_single_node_and_wrap_around_invariant() -> None:
    from dsa.circular_linked_list import UrgentAlertTicker

    ticker = UrgentAlertTicker()
    assert ticker.is_empty()
    assert ticker.verify_circular_invariant()
    assert ticker.advance_ticker() == (None, False)

    # Non-urgent and expired deals must be rejected
    assert ticker.insert_urgent(_make_deal(50, 2.5)) == 0
    assert ticker.insert_urgent(_make_deal(51, 0.0)) == 0
    assert ticker.is_empty()

    # Single urgent node
    d1 = _make_deal(1, 0.5)
    assert ticker.insert_urgent(d1) > 0
    assert len(ticker) == 1
    assert ticker.verify_circular_invariant()
    assert ticker.head is not None and ticker.head.next is ticker.head

    # Duplicate rejected
    assert ticker.insert_urgent(d1) == 0

    # Advancing on 1-node ring wraps back to head
    curr_deal, wrapped = ticker.advance_ticker()
    assert curr_deal is d1 and wrapped is True

    # Removing the only node resets cleanly to empty
    removed, _ = ticker.remove_by_id(1)
    assert removed is True
    assert ticker.is_empty()
    assert ticker.verify_circular_invariant()


def test_cll_multi_node_cycle_deletions_and_sync() -> None:
    from dsa.circular_linked_list import UrgentAlertTicker

    ticker = UrgentAlertTicker()
    d1 = _make_deal(1, 0.4)
    d2 = _make_deal(2, 0.6)
    d3 = _make_deal(3, 0.8)
    d4 = _make_deal(4, 1.5)  # not urgent yet

    for d in (d1, d2, d3):
        ticker.insert_urgent(d)

    assert len(ticker) == 3
    assert ticker.verify_circular_invariant()
    assert ticker.current_deal() is d1

    # Cycle through entire ring and verify wrap-around on tail -> head
    step1, w1 = ticker.advance_ticker()
    step2, w2 = ticker.advance_ticker()
    step3, w3 = ticker.advance_ticker()
    assert (step1, w1) == (d2, False)
    assert (step2, w2) == (d3, False)
    assert (step3, w3) == (d1, True)

    # Delete current (head) -> cursor recovers to d2
    removed, _ = ticker.remove_by_id(1)
    assert removed is True
    assert ticker.current_deal() is d2
    assert ticker.verify_circular_invariant()

    # Delete tail (d3)
    removed, _ = ticker.remove_by_id(3)
    assert removed is True
    assert len(ticker) == 1
    assert ticker.tail is ticker.head
    assert ticker.verify_circular_invariant()

    # Simulate d2 expiring and d4 dropping into urgent window
    d2.hours_until_expiry = -0.4
    d4.hours_until_expiry = 0.5
    added, pruned = ticker.sync_with_live_deals([d4])
    assert added == 1 and pruned == 1
    assert len(ticker) == 1
    assert ticker.current_deal() is d4
    assert ticker.verify_circular_invariant()
