"""Unit tests for custom Sorting (Merge Sort & Quick Sort) and Searching
(Linear Search & Binary Search) algorithms (CLO3).
"""

from __future__ import annotations

import pytest

from data.seed_deals import get_seed_deals
from dsa.models import Deal
from dsa.searching import binary_search_by_id, linear_search_by_id
from dsa.sorting import (
    VALID_SORT_CRITERIA,
    comes_before,
    merge_sort_deals,
    quick_sort_deals,
)


def _is_sorted_by(deals: list[Deal], criterion: str) -> bool:
    for i in range(len(deals) - 1):
        if not comes_before(deals[i], deals[i + 1], criterion):
            return False
    return True


# ---------------------------------------------------------------------------
# Sorting Tests (Merge Sort & Quick Sort)
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("criterion", VALID_SORT_CRITERIA)
def test_merge_and_quick_sort_match_across_all_criteria(criterion: str) -> None:
    seed_deals = get_seed_deals()
    original_ids = [d.deal_id for d in seed_deals]

    merge_res = merge_sort_deals(seed_deals, criterion=criterion)
    quick_res = quick_sort_deals(seed_deals, criterion=criterion)

    # Original list must not be mutated
    assert [d.deal_id for d in seed_deals] == original_ids

    assert len(merge_res.sorted_deals) == 24
    assert len(quick_res.sorted_deals) == 24
    assert _is_sorted_by(merge_res.sorted_deals, criterion)
    assert _is_sorted_by(quick_res.sorted_deals, criterion)
    assert [d.deal_id for d in merge_res.sorted_deals] == [
        d.deal_id for d in quick_res.sorted_deals
    ]
    assert merge_res.comparisons > 0
    assert quick_res.comparisons > 0


def test_sorting_edge_cases_empty_single_and_presorted() -> None:
    empty_m = merge_sort_deals([], "discount_percent")
    empty_q = quick_sort_deals([], "discount_percent")
    assert empty_m.sorted_deals == [] and empty_q.sorted_deals == []

    single = [get_seed_deals()[0]]
    assert merge_sort_deals(single, "discounted_price").sorted_deals == single
    assert quick_sort_deals(single, "discounted_price").sorted_deals == single

    # Already-sorted & reverse-sorted inputs
    sorted_by_id = merge_sort_deals(get_seed_deals(), "deal_id").sorted_deals
    reversed_by_id = list(reversed(sorted_by_id))

    assert [d.deal_id for d in quick_sort_deals(sorted_by_id, "deal_id").sorted_deals] == [
        d.deal_id for d in sorted_by_id
    ]
    assert [d.deal_id for d in quick_sort_deals(reversed_by_id, "deal_id").sorted_deals] == [
        d.deal_id for d in sorted_by_id
    ]


def test_sorting_invalid_criterion_raises() -> None:
    with pytest.raises(ValueError):
        merge_sort_deals(get_seed_deals(), "nonexistent_field")
    with pytest.raises(ValueError):
        quick_sort_deals(get_seed_deals(), "nonexistent_field")


# ---------------------------------------------------------------------------
# Searching Tests (Linear Search & Binary Search)
# ---------------------------------------------------------------------------


def test_linear_and_binary_search_find_all_seed_deals() -> None:
    deals = get_seed_deals()
    sorted_deals = merge_sort_deals(deals, "deal_id").sorted_deals

    for target in deals:
        lin = linear_search_by_id(deals, target.deal_id)
        bin_unsorted = binary_search_by_id(deals, target.deal_id, is_presorted=False)
        bin_presorted = binary_search_by_id(sorted_deals, target.deal_id, is_presorted=True)

        assert lin.found_deal is not None and lin.found_deal.deal_id == target.deal_id
        assert lin.comparisons == len(lin.visited_ids)
        assert lin.prep_comparisons == 0

        assert bin_unsorted.found_deal is not None
        assert bin_unsorted.found_deal.deal_id == target.deal_id
        assert bin_unsorted.prep_comparisons > 0

        assert bin_presorted.found_deal is not None
        assert bin_presorted.found_deal.deal_id == target.deal_id
        assert bin_presorted.prep_comparisons == 0
        # For N=24, binary search never exceeds ceil(log2(24)) = 5 probes
        assert bin_presorted.comparisons <= 5


def test_linear_and_binary_search_misses_and_empty() -> None:
    deals = get_seed_deals()

    lin_miss = linear_search_by_id(deals, 9999)
    assert lin_miss.found_deal is None
    assert lin_miss.comparisons == len(deals)
    assert lin_miss.index == -1

    bin_miss = binary_search_by_id(deals, 9999, is_presorted=False)
    assert bin_miss.found_deal is None
    assert bin_miss.comparisons <= 5
    assert bin_miss.index == -1

    assert linear_search_by_id([], 150).found_deal is None
    assert binary_search_by_id([], 150, is_presorted=True).found_deal is None
