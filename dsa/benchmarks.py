"""Empirical complexity & data structure justification benchmarks (CLO1 & CLO2).

Measures and compares:
1. Deal Lookup (CLO2 & CLO3 & CLO5):
   - Linear Search O(n)
   - Binary Search O(log n) on a sorted snapshot (and with O(n log n) re-sort overhead)
   - DealBST Search O(log n) average dynamic lookup without re-sorting
2. Volatile Expiry Pruning (CLO1 & CLO4):
   - ActiveStoreDeals Singly Linked List in-place unlinking: O(n) pass, 0 shifts
   - Simulated Static Contiguous Array deletion with explicit index shifting: O(k * n)
"""

from __future__ import annotations

import random
import time

from dsa.bst import DealBST
from dsa.models import Deal, LookupBenchmarkPoint, PruningBenchmarkPoint
from dsa.searching import binary_search_by_id, linear_search_by_id
from dsa.singly_linked_list import ActiveStoreDeals
from dsa.sorting import merge_sort_deals

_SYNTHETIC_STORES: tuple[str, ...] = (
    "GreenLeaf Supermarket",
    "Golden Crust Bakery",
    "CarePlus Pharmacy",
    "FreshMart Express",
)

_SYNTHETIC_CATEGORIES: tuple[str, ...] = (
    "Bakery",
    "Dairy",
    "Pharmacy",
    "Produce",
    "Ready-to-Eat",
)


def generate_synthetic_deals(
    n: int, expired_ratio: float = 0.25, seed: int = 42
) -> list[Deal]:
    """Generate `n` deterministic synthetic Deal objects with shuffled IDs.

    Shuffling deal_ids ensures DealBST reflects realistic average-case O(log n)
    depth rather than degenerate sorted insertion order.

    Time Complexity: O(n)
    Space Complexity: O(n)
    """
    if n < 0:
        raise ValueError("n must be non-negative")
    if not (0.0 <= expired_ratio <= 1.0):
        raise ValueError("expired_ratio must be in [0.0, 1.0]")

    rng = random.Random(seed)
    ids: list[int] = [1000 + i for i in range(n)]
    rng.shuffle(ids)

    expired_target = int(n * expired_ratio)
    deals: list[Deal] = []

    for idx in range(n):
        deal_id = ids[idx]
        orig_price = round(rng.uniform(4.0, 24.0), 2)
        disc_factor = rng.uniform(0.30, 0.60)
        disc_price = round(orig_price * disc_factor, 2)
        if disc_price <= 0.0:
            disc_price = 0.50

        if idx < expired_target:
            hours = round(rng.uniform(-0.8, 0.0), 2)
        else:
            hours = round(rng.uniform(0.3, 8.0), 2)

        deals.append(
            Deal(
                deal_id=deal_id,
                item_name=f"Clearance Item #{deal_id}",
                store_name=_SYNTHETIC_STORES[idx % len(_SYNTHETIC_STORES)],
                category=_SYNTHETIC_CATEGORIES[idx % len(_SYNTHETIC_CATEGORIES)],
                original_price=orig_price,
                discounted_price=disc_price,
                hours_until_expiry=hours,
            )
        )

    # Shuffle expired positions throughout the array so deletions happen everywhere
    rng.shuffle(deals)
    return deals


def simulate_static_array_pruning(
    deals_array: list[Deal | None],
) -> tuple[int, int, int, int]:
    """Simulate deleting expired deals (hours_until_expiry <= 0) from a static array.

    Explicitly executes the contiguous element-shifting loop on every deletion
    to measure exact shift operations (O(n) shifts per deletion -> O(k * n) total).

    Time Complexity: O(k * n) where k is the number of expired deals.
    Space Complexity: O(n) for working buffer copy.

    Returns:
        Tuple of (pruned_count, comparisons, element_shifts, elapsed_ns).
    """
    buf: list[Deal | None] = deals_array[:]
    logical_len = len(buf)

    pruned_count = 0
    comparisons = 0
    element_shifts = 0

    start_ns = time.perf_counter_ns()
    i = 0
    while i < logical_len:
        deal = buf[i]
        comparisons += 1
        if deal is not None and deal.hours_until_expiry <= 0.0:
            # Shift every subsequent element one slot left
            for j in range(i, logical_len - 1):
                buf[j] = buf[j + 1]
                element_shifts += 1
            buf[logical_len - 1] = None
            logical_len -= 1
            pruned_count += 1
        else:
            i += 1

    elapsed_ns = time.perf_counter_ns() - start_ns
    return pruned_count, comparisons, element_shifts, elapsed_ns


def run_lookup_benchmarks(
    sizes: list[int] | None = None,
    trials_per_size: int = 20,
    seed: int = 42,
) -> list[LookupBenchmarkPoint]:
    """Benchmark Linear Search vs. Binary Search vs. DealBST across dataset sizes.

    Time Complexity: O(sum(N * trials + N log N)) across requested sizes.
    Space Complexity: O(max(N)).
    """
    if sizes is None:
        sizes = [25, 100, 500, 1000, 2500]
    if trials_per_size <= 0:
        raise ValueError("trials_per_size must be positive")

    results: list[LookupBenchmarkPoint] = []
    rng = random.Random(seed)

    for n in sizes:
        deals = generate_synthetic_deals(n, expired_ratio=0.0, seed=seed + n)
        bst = DealBST()
        for deal in deals:
            bst.insert(deal)

        # Prepare sorted snapshot using our custom Merge Sort (never built-in sorted())
        sort_res = merge_sort_deals(deals, criterion="deal_id")
        sorted_snapshot = sort_res.sorted_deals

        # Build query workload (80% hits, 20% misses)
        query_ids: list[int] = []
        for t in range(trials_per_size):
            if n > 0 and t % 5 != 4:
                query_ids.append(deals[rng.randrange(n)].deal_id)
            else:
                query_ids.append(999_000 + t)

        linear_comp_sum = 0
        linear_ns_sum = 0
        binary_comp_sum = 0
        binary_ns_sum = 0
        bst_comp_sum = 0
        bst_ns_sum = 0

        for target_id in query_ids:
            lin = linear_search_by_id(deals, target_id)
            linear_comp_sum += lin.comparisons
            linear_ns_sum += lin.elapsed_ns

            bin_res = binary_search_by_id(sorted_snapshot, target_id, is_presorted=True)
            binary_comp_sum += bin_res.comparisons
            binary_ns_sum += bin_res.elapsed_ns

            bst_res = bst.search(target_id)
            bst_comp_sum += bst_res.comparisons
            bst_ns_sum += bst_res.elapsed_ns

        lin_avg_comp = round(linear_comp_sum / trials_per_size, 2)
        lin_avg_us = round((linear_ns_sum / trials_per_size) / 1000.0, 2)
        bin_avg_comp = round(binary_comp_sum / trials_per_size, 2)
        bin_avg_us = round((binary_ns_sum / trials_per_size) / 1000.0, 2)
        bst_avg_comp = round(bst_comp_sum / trials_per_size, 2)
        bst_avg_us = round((bst_ns_sum / trials_per_size) / 1000.0, 2)

        results.append(
            LookupBenchmarkPoint(
                dataset_size=n,
                linear_avg_comparisons=lin_avg_comp,
                linear_avg_us=lin_avg_us,
                binary_avg_comparisons=bin_avg_comp,
                binary_avg_us=bin_avg_us,
                binary_with_sort_avg_comparisons=round(
                    bin_avg_comp + sort_res.comparisons, 2
                ),
                binary_with_sort_avg_us=round(
                    bin_avg_us + (sort_res.elapsed_ns / 1000.0), 2
                ),
                bst_avg_comparisons=bst_avg_comp,
                bst_avg_us=bst_avg_us,
            )
        )

    return results


def run_pruning_benchmarks(
    sizes: list[int] | None = None,
    expired_ratio: float = 0.30,
    seed: int = 42,
) -> list[PruningBenchmarkPoint]:
    """Benchmark SLL in-place expiry pruning vs. static array element shifting.

    Empirically proves CLO1: ActiveStoreDeals SLL completes expiry pruning in
    O(n) with 0 element shifts, whereas static array shifting incurs O(k * n)
    shifts.

    Time Complexity: O(sum(k * N)) across requested sizes.
    Space Complexity: O(max(N)).
    """
    if sizes is None:
        sizes = [100, 300, 600, 1200, 2000]

    points: list[PruningBenchmarkPoint] = []

    for n in sizes:
        deals_for_sll = generate_synthetic_deals(n, expired_ratio=expired_ratio, seed=seed + n)
        deals_for_arr = generate_synthetic_deals(n, expired_ratio=expired_ratio, seed=seed + n)

        sll = ActiveStoreDeals("Benchmark Store")
        for deal in deals_for_sll:
            sll.insert_tail(deal)

        sll_start_ns = time.perf_counter_ns()
        sll_pruned, sll_traversed, sll_relinks = sll.prune_currently_expired()
        sll_elapsed_us = round((time.perf_counter_ns() - sll_start_ns) / 1000.0, 2)

        arr_buf: list[Deal | None] = []
        for deal in deals_for_arr:
            arr_buf.append(deal)

        arr_pruned, arr_comp, arr_shifts, arr_ns = simulate_static_array_pruning(arr_buf)
        arr_elapsed_us = round(arr_ns / 1000.0, 2)

        assert len(sll_pruned) == arr_pruned

        points.append(
            PruningBenchmarkPoint(
                dataset_size=n,
                expired_count=arr_pruned,
                sll_nodes_traversed=sll_traversed,
                sll_pointer_relinks=sll_relinks,
                sll_elapsed_us=sll_elapsed_us,
                array_comparisons=arr_comp,
                array_element_shifts=arr_shifts,
                array_elapsed_us=arr_elapsed_us,
            )
        )

    return points
