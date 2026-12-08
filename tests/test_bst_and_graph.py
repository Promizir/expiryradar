"""Unit tests for DealBST (CLO5), StoreNetworkGraph + BFS (CLO5),
and CLO1/CLO2 empirical benchmark runners.
"""

from __future__ import annotations

import pytest

from data.seed_deals import get_seed_deals, get_seed_network_spec
from dsa.benchmarks import (
    run_lookup_benchmarks,
    run_pruning_benchmarks,
    simulate_static_array_pruning,
)
from dsa.bst import DealBST
from dsa.graph import FIFOQueue, StoreNetworkGraph
from dsa.models import Deal


def _make_deal(deal_id: int) -> Deal:
    return Deal(
        deal_id=deal_id,
        item_name=f"Deal {deal_id}",
        store_name="GreenLeaf Supermarket",
        category="Dairy",
        original_price=10.0,
        discounted_price=4.0,
        hours_until_expiry=2.0,
    )


# ---------------------------------------------------------------------------
# Binary Search Tree (DealBST) Tests
# ---------------------------------------------------------------------------


def test_bst_seed_insertion_balance_search_and_inorder() -> None:
    bst = DealBST()
    deals = get_seed_deals()
    for deal in deals:
        bst.insert(deal)

    assert len(bst) == 24
    # Median-first seed order should yield a compact balanced tree
    assert bst.height() <= 6

    inorder_ids = [d.deal_id for d in bst.inorder_traversal()]
    assert inorder_ids == sorted(d.deal_id for d in deals)

    # Search hits & misses
    hit = bst.search(131)
    assert hit.found_deal is not None and hit.found_deal.deal_id == 131
    assert hit.visited_ids[0] == 150
    assert hit.visited_ids[-1] == 131
    assert hit.comparisons == len(hit.visited_ids)

    miss = bst.search(999)
    assert miss.found_deal is None
    assert miss.comparisons == len(miss.visited_ids)

    # Duplicate key updates payload without growing size
    updated = _make_deal(150)
    bst.insert(updated)
    assert len(bst) == 24
    assert bst.search(150).found_deal is updated


def test_bst_delete_all_three_cases() -> None:
    bst = DealBST()
    # Tree layout:
    #         50
    #       /    \
    #     30      70
    #    /  \    /  \
    #   20  40  60  80
    #          /
    #         55
    for key in (50, 30, 70, 20, 40, 60, 80, 55):
        bst.insert(_make_deal(key))

    # Case 1: Delete leaf node (20)
    deleted, _ = bst.delete(20)
    assert deleted is True and len(bst) == 7
    assert [d.deal_id for d in bst.inorder_traversal()] == [30, 40, 50, 55, 60, 70, 80]

    # Case 2: Delete single-child node (60, which has left child 55)
    deleted, _ = bst.delete(60)
    assert deleted is True and len(bst) == 6
    assert [d.deal_id for d in bst.inorder_traversal()] == [30, 40, 50, 55, 70, 80]

    # Case 3: Delete two-child root node (50 -> replaced by in-order successor 55)
    deleted, _ = bst.delete(50)
    assert deleted is True and len(bst) == 5
    assert bst.root is not None and bst.root.deal.deal_id == 55
    assert [d.deal_id for d in bst.inorder_traversal()] == [30, 40, 55, 70, 80]

    # Delete missing key
    deleted, _ = bst.delete(999)
    assert deleted is False and len(bst) == 5

    # Export edges for visualizer
    edges = bst.iter_edges()
    assert len(edges) == 4


# ---------------------------------------------------------------------------
# Custom FIFOQueue & StoreNetworkGraph BFS Tests
# ---------------------------------------------------------------------------


def test_fifo_queue_operations() -> None:
    q = FIFOQueue()
    assert q.is_empty()
    with pytest.raises(IndexError):
        q.dequeue()

    q.enqueue(10)
    q.enqueue(20)
    q.enqueue(30)
    assert q.dequeue() == 10
    assert q.dequeue() == 20
    assert q.dequeue() == 30
    assert q.is_empty()


def _build_seed_graph() -> StoreNetworkGraph:
    graph = StoreNetworkGraph()
    vertices, edges = get_seed_network_spec()
    for name, vtype, zone in vertices:
        graph.add_vertex(name, vtype, zone)
    for name_a, name_b, etype, label in edges:
        graph.add_undirected_edge(name_a, name_b, etype, label)
    return graph


def test_graph_bfs_hop_distances_walking_and_category_modes() -> None:
    graph = _build_seed_graph()
    assert graph.vertex_count() == 16
    assert graph.edge_count >= 24

    # Pure walking mode from Golden Crust Bakery
    walking_bfs = graph.bfs_discover(
        "Golden Crust Bakery",
        max_hops=3,
        include_category_bridges=False,
    )
    assert walking_bfs.vertices_visited > 1
    assert walking_bfs.edges_explored > 0

    hop_map = {group.hop: [n.name for n in group.nodes] for group in walking_bfs.hop_groups}
    # Hop 1 from Golden Crust Bakery: Downtown Galleria & GreenLeaf Supermarket
    assert set(hop_map[1]) == {"Downtown Galleria", "GreenLeaf Supermarket"}
    # Hop 2 includes CarePlus Pharmacy & Metro Walk Plaza (via Downtown Galleria)
    assert "CarePlus Pharmacy" in hop_map[2]
    assert "Metro Walk Plaza" in hop_map[2]

    # Category-bridge mode with Bakery filter: reaches Sunrise Boulangerie & Artisan Loaf Co. in 2 hops via Bakery!
    cat_bfs = graph.bfs_discover(
        "Golden Crust Bakery",
        max_hops=2,
        include_category_bridges=True,
        category_filter="Bakery",
    )
    hop2_stores = [
        n.name
        for group in cat_bfs.hop_groups
        if group.hop == 2
        for n in group.nodes
        if n.vertex_type == "STORE"
    ]
    assert "Sunrise Boulangerie" in hop2_stores
    assert "Artisan Loaf Co." in hop2_stores

    # Verify path reconstruction starts at origin and ends at discovered node
    for group in cat_bfs.hop_groups:
        for node in group.nodes:
            assert node.path_names[0] == "Golden Crust Bakery"
            assert node.path_names[-1] == node.name
            assert len(node.path_names) == node.hop + 1


# ---------------------------------------------------------------------------
# CLO1 & CLO2 Benchmark Suite Tests
# ---------------------------------------------------------------------------


def test_lookup_and_pruning_benchmarks_prove_asymptotic_trends() -> None:
    lookup_points = run_lookup_benchmarks(sizes=[50, 300], trials_per_size=15)
    assert len(lookup_points) == 2
    # At N=300, O(log n) Binary & BST comparisons must be dramatically lower than O(n) Linear
    large_lookup = lookup_points[-1]
    assert large_lookup.binary_avg_comparisons < large_lookup.linear_avg_comparisons
    assert large_lookup.bst_avg_comparisons < large_lookup.linear_avg_comparisons

    pruning_points = run_pruning_benchmarks(sizes=[100, 400], expired_ratio=0.30)
    assert len(pruning_points) == 2
    # Static array shifting incurs O(k * n) shifts, far exceeding SLL O(k) pointer relinks
    large_prune = pruning_points[-1]
    assert large_prune.expired_count > 0
    assert large_prune.array_element_shifts > large_prune.sll_pointer_relinks * 10
    assert large_prune.sll_nodes_traversed == 400
