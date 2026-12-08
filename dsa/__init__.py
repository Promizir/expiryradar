"""Pure from-scratch Data Structures & Algorithms engine for ExpiryRadar.

Strictly zero UI imports, zero third-party DSA libraries, and zero built-in
sorting/searching/hash-map shortcuts.
"""

from dsa.benchmarks import (
    generate_synthetic_deals,
    run_lookup_benchmarks,
    run_pruning_benchmarks,
    simulate_static_array_pruning,
)
from dsa.bst import BSTNode, DealBST
from dsa.circular_linked_list import CLLNode, UrgentAlertTicker
from dsa.doubly_linked_list import BrowsingHistory, DLLNode
from dsa.graph import EdgeNode, FIFOQueue, GraphVertex, QueueNode, StoreNetworkGraph
from dsa.models import (
    BFSDiscoveredNode,
    BFSDiscoveryResult,
    BFSHopGroup,
    Deal,
    LookupBenchmarkPoint,
    PruningBenchmarkPoint,
    PruningReport,
    SearchResult,
    SortResult,
    Store,
    StorePruneStat,
)
from dsa.searching import binary_search_by_id, linear_search_by_id
from dsa.singly_linked_list import (
    ActiveStoreDeals,
    SLLNode,
    StoreBucketNode,
    StoreDirectory,
)
from dsa.sorting import (
    VALID_SORT_CRITERIA,
    comes_before,
    merge_sort_deals,
    quick_sort_deals,
)

__all__ = [
    # Models
    "Store",
    "Deal",
    "SearchResult",
    "SortResult",
    "StorePruneStat",
    "PruningReport",
    "BFSDiscoveredNode",
    "BFSHopGroup",
    "BFSDiscoveryResult",
    "LookupBenchmarkPoint",
    "PruningBenchmarkPoint",
    # CLO4: Linked Lists
    "SLLNode",
    "ActiveStoreDeals",
    "StoreBucketNode",
    "StoreDirectory",
    "DLLNode",
    "BrowsingHistory",
    "CLLNode",
    "UrgentAlertTicker",
    # CLO3: Sorting & Searching
    "VALID_SORT_CRITERIA",
    "comes_before",
    "merge_sort_deals",
    "quick_sort_deals",
    "linear_search_by_id",
    "binary_search_by_id",
    # CLO5: BST & Graph
    "BSTNode",
    "DealBST",
    "EdgeNode",
    "GraphVertex",
    "QueueNode",
    "FIFOQueue",
    "StoreNetworkGraph",
    # CLO1 & CLO2: Benchmarks
    "generate_synthetic_deals",
    "simulate_static_array_pruning",
    "run_lookup_benchmarks",
    "run_pruning_benchmarks",
]
