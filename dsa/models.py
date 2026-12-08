"""Core domain models and instrumented complexity result structures.

All types in this module are pure Python dataclasses with zero UI dependencies
and zero hash-map/dictionary usage.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(slots=True)
class Store:
    """Represents a real-world neighborhood retail outlet or mall venue.

    Attributes:
        store_id: Unique venue identifier (e.g., OSM node/way ID).
        name: Display name of the store or mall.
        venue_type: Venue category (supermarket, bakery, pharmacy, restaurant,
            convenience, mall).
        lat: WGS84 latitude.
        lon: WGS84 longitude.
        address: Street or neighborhood address label.
        distance_from_user_m: Great-circle distance from the active user pin in meters.
    """

    store_id: str
    name: str
    venue_type: str
    lat: float
    lon: float
    address: str = ""
    distance_from_user_m: float = 0.0


@dataclass(slots=True)
class Deal:
    """Represents a single hyperlocal near-expiry clearance deal.

    Attributes:
        deal_id: Unique positive integer primary key used by Linear Search,
            Binary Search, and DealBST ordering.
        item_name: Human-readable product name.
        store_name: Owning neighborhood store name.
        category: Clearance category (Bakery, Dairy, Pharmacy, Produce, Ready-to-Eat).
        original_price: Original pre-markdown retail price (> 0).
        discounted_price: Clearance sale price (0 < discounted_price <= original_price).
        discount_percent: Percentage markdown (auto-computed if <= 0.0).
        hours_until_expiry: Remaining shelf life in hours. Values <= 0.0 trigger
            automatic expiry pruning; values in (0.0, 1.0] enter UrgentAlertTicker.
    """

    deal_id: int
    item_name: str
    store_name: str
    category: str
    original_price: float
    discounted_price: float
    discount_percent: float = 0.0
    hours_until_expiry: float = 1.0

    def __post_init__(self) -> None:
        if self.deal_id <= 0:
            raise ValueError(f"deal_id must be a positive integer, got {self.deal_id}")
        if not self.item_name or not self.item_name.strip():
            raise ValueError("item_name must be non-empty")
        if not self.store_name or not self.store_name.strip():
            raise ValueError("store_name must be non-empty")
        if not self.category or not self.category.strip():
            raise ValueError("category must be non-empty")
        if self.original_price <= 0.0:
            raise ValueError("original_price must be > 0.0")
        if self.discounted_price <= 0.0 or self.discounted_price > self.original_price:
            raise ValueError(
                "discounted_price must satisfy 0.0 < discounted_price <= original_price"
            )

        if self.discount_percent <= 0.0:
            computed = (1.0 - (self.discounted_price / self.original_price)) * 100.0
            self.discount_percent = round(computed, 1)
        elif self.discount_percent > 100.0:
            raise ValueError("discount_percent cannot exceed 100.0")

        self.hours_until_expiry = round(float(self.hours_until_expiry), 2)

    @property
    def is_expired(self) -> bool:
        """Return True if the deal has expired (hours_until_expiry <= 0.0). O(1)."""
        return self.hours_until_expiry <= 0.0

    @property
    def is_urgent(self) -> bool:
        """Return True if the deal expires within 1 hour (0.0 < hours <= 1.0). O(1)."""
        return 0.0 < self.hours_until_expiry <= 1.0


@dataclass(slots=True)
class SearchResult:
    """Instrumented result returned by Linear Search, Binary Search, and DealBST.search."""

    found_deal: Deal | None
    algorithm: str
    comparisons: int
    prep_comparisons: int
    elapsed_ns: int
    visited_ids: list[int] = field(default_factory=list)
    index: int = -1


@dataclass(slots=True)
class SortResult:
    """Instrumented result returned by custom Merge Sort and Quick Sort."""

    sorted_deals: list[Deal]
    algorithm: str
    criterion: str
    comparisons: int
    swaps_or_writes: int
    recursive_calls: int
    elapsed_ns: int


@dataclass(slots=True)
class StorePruneStat:
    """Per-store pruning breakdown collected during an hourly expiry sweep."""

    store_name: str
    pruned_count: int
    remaining_count: int
    nodes_traversed: int
    pointer_relinks: int


@dataclass(slots=True)
class PruningReport:
    """Aggregated telemetry from a coordinated time-step expiry sweep."""

    pruned_deals: list[Deal]
    nodes_traversed: int
    pointer_relinks: int
    bst_deletions: int
    bst_comparisons: int
    newly_urgent_count: int
    elapsed_ns: int
    store_stats: list[StorePruneStat] = field(default_factory=list)


@dataclass(slots=True)
class BFSDiscoveredNode:
    """Single store, mall, or category node discovered by StoreNetworkGraph BFS."""

    vertex_id: int
    name: str
    vertex_type: str
    zone: str
    hop: int
    path_names: list[str]
    via_edge_label: str


@dataclass(slots=True)
class BFSHopGroup:
    """Group of BFS-discovered vertices sharing the same shortest hop distance."""

    hop: int
    nodes: list[BFSDiscoveredNode]


@dataclass(slots=True)
class BFSDiscoveryResult:
    """Instrumented Breadth-First Search result grouped by hop distance."""

    origin_name: str
    hop_groups: list[BFSHopGroup]
    vertices_visited: int
    edges_explored: int
    max_hop_reached: int
    elapsed_ns: int


@dataclass(slots=True)
class LookupBenchmarkPoint:
    """Empirical lookup complexity data point for a given dataset size N."""

    dataset_size: int
    linear_avg_comparisons: float
    linear_avg_us: float
    binary_avg_comparisons: float
    binary_avg_us: float
    binary_with_sort_avg_comparisons: float
    binary_with_sort_avg_us: float
    bst_avg_comparisons: float
    bst_avg_us: float


@dataclass(slots=True)
class PruningBenchmarkPoint:
    """Empirical expiry-pruning comparison: SLL pointer unlinking vs. array shifting."""

    dataset_size: int
    expired_count: int
    sll_nodes_traversed: int
    sll_pointer_relinks: int
    sll_elapsed_us: float
    array_comparisons: int
    array_element_shifts: int
    array_elapsed_us: float
