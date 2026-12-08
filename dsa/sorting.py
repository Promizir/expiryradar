"""From-scratch sorting algorithms (Merge Sort & Quick Sort) for ExpiryRadar (CLO3).

Strictly avoids Python's built-in .sort() and sorted(). Both algorithms share
the exact same deterministic comparator (`comes_before`) so comparison counts
are directly comparable across all supported ranking criteria:
    1. "discount_percent"   -> Highest discount % first (descending)
    2. "hours_until_expiry" -> Fewest hours remaining first (ascending)
    3. "discounted_price"   -> Lowest clearance price first (ascending)
    4. "deal_id"            -> Ascending integer ID (for Binary Search prep)
"""

from __future__ import annotations

import time

from dsa.models import Deal, SortResult

VALID_SORT_CRITERIA: tuple[str, ...] = (
    "discount_percent",
    "hours_until_expiry",
    "discounted_price",
    "deal_id",
)


def _validate_criterion(criterion: str) -> None:
    if criterion not in VALID_SORT_CRITERIA:
        raise ValueError(
            f"Unsupported sort criterion '{criterion}'. Valid options: {VALID_SORT_CRITERIA}"
        )


def comes_before(a: Deal, b: Deal, criterion: str) -> bool:
    """Return True if Deal `a` should be placed before or equal to Deal `b`.

    Uses deterministic multi-key tie-breaking so Merge Sort and Quick Sort
    produce identical output sequences even when primary keys tie.

    Time Complexity: O(1)
    Space Complexity: O(1)
    """
    if criterion == "discount_percent":
        if a.discount_percent != b.discount_percent:
            return a.discount_percent > b.discount_percent
        if a.hours_until_expiry != b.hours_until_expiry:
            return a.hours_until_expiry < b.hours_until_expiry
        return a.deal_id <= b.deal_id

    if criterion == "hours_until_expiry":
        if a.hours_until_expiry != b.hours_until_expiry:
            return a.hours_until_expiry < b.hours_until_expiry
        if a.discount_percent != b.discount_percent:
            return a.discount_percent > b.discount_percent
        return a.deal_id <= b.deal_id

    if criterion == "discounted_price":
        if a.discounted_price != b.discounted_price:
            return a.discounted_price < b.discounted_price
        if a.discount_percent != b.discount_percent:
            return a.discount_percent > b.discount_percent
        return a.deal_id <= b.deal_id

    # criterion == "deal_id"
    return a.deal_id <= b.deal_id


def merge_sort_deals(
    deals: list[Deal], criterion: str = "discount_percent"
) -> SortResult:
    """Sort deals from scratch using stable top-down Merge Sort.

    Time Complexity: O(n log n) in best, average, and worst cases.
    Space Complexity: O(n) auxiliary merge buffers + O(log n) recursion stack.

    Args:
        deals: Input snapshot list of Deal objects (not mutated).
        criterion: Ranking key ("discount_percent", "hours_until_expiry",
            "discounted_price", or "deal_id").

    Returns:
        SortResult containing sorted_deals and exact operation counts.
    """
    _validate_criterion(criterion)
    start_ns = time.perf_counter_ns()

    comparisons = 0
    writes = 0
    recursive_calls = 0

    def _merge(left: list[Deal], right: list[Deal]) -> list[Deal]:
        nonlocal comparisons, writes
        merged: list[Deal] = []
        i = 0
        j = 0
        left_len = len(left)
        right_len = len(right)

        while i < left_len and j < right_len:
            comparisons += 1
            if comes_before(left[i], right[j], criterion):
                merged.append(left[i])
                i += 1
            else:
                merged.append(right[j])
                j += 1
            writes += 1

        while i < left_len:
            merged.append(left[i])
            i += 1
            writes += 1

        while j < right_len:
            merged.append(right[j])
            j += 1
            writes += 1

        return merged

    def _sort(sublist: list[Deal]) -> list[Deal]:
        nonlocal recursive_calls
        recursive_calls += 1
        n = len(sublist)
        if n <= 1:
            return sublist[:]

        mid = n // 2
        left_sorted = _sort(sublist[:mid])
        right_sorted = _sort(sublist[mid:])
        return _merge(left_sorted, right_sorted)

    sorted_result = _sort(deals) if deals else []
    elapsed_ns = time.perf_counter_ns() - start_ns

    return SortResult(
        sorted_deals=sorted_result,
        algorithm="Merge Sort",
        criterion=criterion,
        comparisons=comparisons,
        swaps_or_writes=writes,
        recursive_calls=recursive_calls,
        elapsed_ns=elapsed_ns,
    )


def quick_sort_deals(
    deals: list[Deal], criterion: str = "discount_percent"
) -> SortResult:
    """Sort deals from scratch using in-place Quick Sort with Median-of-Three pivot.

    Median-of-Three pivot selection compares arr[low], arr[mid], and arr[high]
    to choose a balanced pivot, preventing O(n^2) degradation on already-sorted
    or reverse-sorted deal feeds.

    Time Complexity: O(n log n) average/best; O(n^2) theoretical worst case.
    Space Complexity: O(log n) average recursion stack (operates in-place on copy).

    Args:
        deals: Input snapshot list of Deal objects (not mutated).
        criterion: Ranking key ("discount_percent", "hours_until_expiry",
            "discounted_price", or "deal_id").

    Returns:
        SortResult containing sorted_deals and exact operation counts.
    """
    _validate_criterion(criterion)
    start_ns = time.perf_counter_ns()

    arr = deals[:]
    comparisons = 0
    swaps = 0
    recursive_calls = 0

    def _swap(idx_a: int, idx_b: int) -> None:
        nonlocal swaps
        if idx_a != idx_b:
            arr[idx_a], arr[idx_b] = arr[idx_b], arr[idx_a]
            swaps += 1

    def _select_median_of_three(low: int, high: int) -> int:
        nonlocal comparisons
        mid = (low + high) // 2

        comparisons += 1
        if not comes_before(arr[low], arr[mid], criterion):
            _swap(low, mid)

        comparisons += 1
        if not comes_before(arr[low], arr[high], criterion):
            _swap(low, high)

        comparisons += 1
        if not comes_before(arr[mid], arr[high], criterion):
            _swap(mid, high)

        # Place median pivot at arr[high] for Lomuto partition
        _swap(mid, high)
        return high

    def _partition(low: int, high: int) -> int:
        nonlocal comparisons
        pivot_idx = _select_median_of_three(low, high)
        pivot_deal = arr[pivot_idx]

        store_idx = low
        for j in range(low, high):
            comparisons += 1
            if comes_before(arr[j], pivot_deal, criterion):
                _swap(store_idx, j)
                store_idx += 1

        _swap(store_idx, high)
        return store_idx

    def _quicksort(low: int, high: int) -> None:
        nonlocal recursive_calls
        recursive_calls += 1
        if low >= high:
            return
        pivot_final = _partition(low, high)
        _quicksort(low, pivot_final - 1)
        _quicksort(pivot_final + 1, high)

    if len(arr) > 1:
        _quicksort(0, len(arr) - 1)

    elapsed_ns = time.perf_counter_ns() - start_ns

    return SortResult(
        sorted_deals=arr,
        algorithm="Quick Sort (Median-of-3)",
        criterion=criterion,
        comparisons=comparisons,
        swaps_or_writes=swaps,
        recursive_calls=recursive_calls,
        elapsed_ns=elapsed_ns,
    )
