"""From-scratch searching algorithms (Linear Search & Binary Search) (CLO3).

Both functions search by unique integer `deal_id` and return an instrumented
SearchResult containing exact key comparisons, visited deal_id trace, and
nanosecond execution time.
"""

from __future__ import annotations

import time

from dsa.models import Deal, SearchResult
from dsa.sorting import merge_sort_deals


def linear_search_by_id(deals: list[Deal], target_id: int) -> SearchResult:
    """Search for a deal by deal_id using sequential Linear Search.

    Time Complexity: O(n) worst/average case, O(1) best case.
    Space Complexity: O(1) auxiliary search space (O(k) for visited_ids trace).

    Args:
        deals: List snapshot of Deal objects (any order).
        target_id: Integer deal_id to locate.

    Returns:
        SearchResult with found_deal (or None), comparisons, and visited_ids.
    """
    start_ns = time.perf_counter_ns()
    comparisons = 0
    visited_ids: list[int] = []

    for idx in range(len(deals)):
        deal = deals[idx]
        comparisons += 1
        visited_ids.append(deal.deal_id)
        if deal.deal_id == target_id:
            elapsed_ns = time.perf_counter_ns() - start_ns
            return SearchResult(
                found_deal=deal,
                algorithm="Linear Search",
                comparisons=comparisons,
                prep_comparisons=0,
                elapsed_ns=elapsed_ns,
                visited_ids=visited_ids,
                index=idx,
            )

    elapsed_ns = time.perf_counter_ns() - start_ns
    return SearchResult(
        found_deal=None,
        algorithm="Linear Search",
        comparisons=comparisons,
        prep_comparisons=0,
        elapsed_ns=elapsed_ns,
        visited_ids=visited_ids,
        index=-1,
    )


def binary_search_by_id(
    deals: list[Deal], target_id: int, is_presorted: bool = False
) -> SearchResult:
    """Search for a deal by deal_id using iterative Binary Search.

    If `is_presorted` is False, first sorts a snapshot by `deal_id` ascending
    using our custom `merge_sort_deals` (NEVER Python's built-in sorted()) and
    reports the sorting comparisons separately in `prep_comparisons`.

    Time Complexity: O(log n) search time; O(n log n) if sorting prep is required.
    Space Complexity: O(1) search space (O(n) if snapshot sort is performed).

    Args:
        deals: List snapshot of Deal objects.
        target_id: Integer deal_id to locate.
        is_presorted: Set True if caller guarantees `deals` is already sorted
            by `deal_id` ascending.

    Returns:
        SearchResult with found_deal (or None), search comparisons, prep_comparisons,
        and visited midpoint IDs.
    """
    prep_comparisons = 0
    if is_presorted:
        sorted_deals = deals
    else:
        sort_res = merge_sort_deals(deals, criterion="deal_id")
        sorted_deals = sort_res.sorted_deals
        prep_comparisons = sort_res.comparisons

    start_ns = time.perf_counter_ns()
    low = 0
    high = len(sorted_deals) - 1
    comparisons = 0
    visited_ids: list[int] = []

    while low <= high:
        mid = (low + high) // 2
        mid_deal = sorted_deals[mid]
        comparisons += 1
        visited_ids.append(mid_deal.deal_id)

        if mid_deal.deal_id == target_id:
            elapsed_ns = time.perf_counter_ns() - start_ns
            return SearchResult(
                found_deal=mid_deal,
                algorithm="Binary Search",
                comparisons=comparisons,
                prep_comparisons=prep_comparisons,
                elapsed_ns=elapsed_ns,
                visited_ids=visited_ids,
                index=mid,
            )

        if target_id < mid_deal.deal_id:
            high = mid - 1
        else:
            low = mid + 1

    elapsed_ns = time.perf_counter_ns() - start_ns
    return SearchResult(
        found_deal=None,
        algorithm="Binary Search",
        comparisons=comparisons,
        prep_comparisons=prep_comparisons,
        elapsed_ns=elapsed_ns,
        visited_ids=visited_ids,
        index=-1,
    )
