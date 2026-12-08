"""Custom Adjacency-List Graph & Breadth-First Search (StoreNetworkGraph) (CLO5).

Connects hyperlocal Stores, Malls, and Clearance Categories using explicit
EdgeNode singly linked adjacency lists and a custom pointer-based FIFOQueue
(avoiding networkx, collections.deque, dict, and O(V) list.pop(0)).
"""

from __future__ import annotations

import math
import time

from dsa.models import BFSDiscoveredNode, BFSDiscoveryResult, BFSHopGroup, Deal, Store

_EARTH_RADIUS_M: float = 6_371_000.0


def _pure_haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Compute great-circle distance in meters using pure standard-library math. O(1)."""
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lam = math.radians(lon2 - lon1)
    sin_phi = math.sin(d_phi / 2.0)
    sin_lam = math.sin(d_lam / 2.0)
    a = sin_phi * sin_phi + math.cos(phi1) * math.cos(phi2) * sin_lam * sin_lam
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(max(0.0, 1.0 - a)))
    return round(_EARTH_RADIUS_M * c, 1)


class EdgeNode:
    """Explicit adjacency-list edge node pointing to a neighboring vertex."""

    __slots__ = ("target_idx", "edge_type", "label", "next")

    def __init__(
        self,
        target_idx: int,
        edge_type: str,
        label: str = "",
        next_edge: EdgeNode | None = None,
    ) -> None:
        self.target_idx: int = target_idx
        self.edge_type: str = edge_type  # "WALKING" or "CATEGORY"
        self.label: str = label
        self.next: EdgeNode | None = next_edge


class GraphVertex:
    """Vertex representing a Store, Mall, or Product Category in the network."""

    __slots__ = ("vertex_id", "name", "vertex_type", "zone", "adj_head")

    def __init__(
        self,
        vertex_id: int,
        name: str,
        vertex_type: str,
        zone: str = "",
    ) -> None:
        self.vertex_id: int = vertex_id
        self.name: str = name
        self.vertex_type: str = vertex_type  # "STORE", "MALL", or "CATEGORY"
        self.zone: str = zone
        self.adj_head: EdgeNode | None = None


class QueueNode:
    """Linked-list node for the custom O(1) FIFO BFS Queue."""

    __slots__ = ("vertex_id", "next")

    def __init__(self, vertex_id: int, next_node: QueueNode | None = None) -> None:
        self.vertex_id: int = vertex_id
        self.next: QueueNode | None = next_node


class FIFOQueue:
    """Pointer-based First-In First-Out Queue for textbook O(V + E) BFS.

    Avoids collections.deque and avoids list.pop(0)'s O(V) shifting penalty.
    """

    def __init__(self) -> None:
        self.head: QueueNode | None = None
        self.tail: QueueNode | None = None
        self.size: int = 0

    def is_empty(self) -> bool:
        """Return True if the queue has no pending vertices. Time: O(1)."""
        return self.head is None

    def enqueue(self, vertex_id: int) -> None:
        """Append vertex_id to the back of the queue. Time: O(1), Space: O(1)."""
        new_node = QueueNode(vertex_id)
        if self.tail is None:
            self.head = new_node
            self.tail = new_node
        else:
            self.tail.next = new_node
            self.tail = new_node
        self.size += 1

    def dequeue(self) -> int:
        """Remove and return the front vertex_id. Time: O(1), Space: O(1)."""
        if self.head is None:
            raise IndexError("Cannot dequeue from an empty FIFOQueue")
        front = self.head
        self.head = front.next
        if self.head is None:
            self.tail = None
        front.next = None
        self.size -= 1
        return front.vertex_id


class StoreNetworkGraph:
    """Undirected Adjacency-List Graph connecting Stores, Malls, and Categories.

    Supports O(V + E) Breadth-First Search to discover the closest outlets
    grouped by exact hop distance (Hop 1, Hop 2, Hop 3+).
    """

    def __init__(self) -> None:
        self.vertices: list[GraphVertex] = []
        self.edge_count: int = 0

    def vertex_count(self) -> int:
        """Return total number of vertices V. Time: O(1)."""
        return len(self.vertices)

    def find_vertex_id(self, name: str) -> int:
        """Return integer vertex_id for name, or -1 if absent. Time: O(V)."""
        for vertex in self.vertices:
            if vertex.name == name:
                return vertex.vertex_id
        return -1

    def add_vertex(self, name: str, vertex_type: str, zone: str = "") -> int:
        """Add a vertex if not already present and return its vertex_id.

        Time Complexity: O(V) duplicate scan + O(1) append.
        Space Complexity: O(1).
        """
        existing_id = self.find_vertex_id(name)
        if existing_id != -1:
            return existing_id

        new_id = len(self.vertices)
        self.vertices.append(GraphVertex(new_id, name, vertex_type, zone))
        return new_id

    def has_edge(self, idx_a: int, idx_b: int, edge_type: str | None = None) -> bool:
        """Check whether an edge exists from idx_a to idx_b. Time: O(deg(a))."""
        if idx_a < 0 or idx_a >= len(self.vertices):
            return False
        curr = self.vertices[idx_a].adj_head
        while curr is not None:
            if curr.target_idx == idx_b and (
                edge_type is None or curr.edge_type == edge_type
            ):
                return True
            curr = curr.next
        return False

    def add_undirected_edge(
        self,
        name_a: str,
        name_b: str,
        edge_type: str = "WALKING",
        label: str = "",
    ) -> bool:
        """Add an undirected edge between two existing vertices.

        Prepends an EdgeNode to each vertex's adjacency linked list in O(1)
        after checking for duplicate edges.

        Time Complexity: O(V + deg(a))
        Space Complexity: O(1)
        """
        idx_a = self.find_vertex_id(name_a)
        idx_b = self.find_vertex_id(name_b)
        if idx_a == -1 or idx_b == -1 or idx_a == idx_b:
            return False

        if self.has_edge(idx_a, idx_b, edge_type):
            return False

        vertex_a = self.vertices[idx_a]
        vertex_b = self.vertices[idx_b]
        vertex_a.adj_head = EdgeNode(idx_b, edge_type, label, vertex_a.adj_head)
        vertex_b.adj_head = EdgeNode(idx_a, edge_type, label, vertex_b.adj_head)
        self.edge_count += 1
        return True

    def build_from_live_stores(
        self,
        stores: list[Store],
        deals: list[Deal],
        walking_radius_m: float = 450.0,
        include_category_edges: bool = True,
    ) -> tuple[int, int]:
        """Rebuild the adjacency-list graph from live geographic Store and Deal objects.

        Connects any two venues with an undirected WALKING edge whenever their
        Haversine distance is <= walking_radius_m, and optionally connects each
        store to its stocked Category vertices via CATEGORY edges.

        Time Complexity: O(S^2 + D * V) where S = stores, D = deals, V = vertices.
        Space Complexity: O(V + E).

        Returns:
            Tuple of (walking_edges_added, category_edges_added).
        """
        self.vertices = []
        self.edge_count = 0

        for store in stores:
            vtype = "MALL" if store.venue_type.lower() == "mall" else "STORE"
            zone_label = store.address if store.address else store.venue_type.title()
            self.add_vertex(store.name, vtype, zone_label)

        walking_edges = 0
        num_stores = len(stores)
        for i in range(num_stores):
            store_a = stores[i]
            for j in range(i + 1, num_stores):
                store_b = stores[j]
                dist_m = _pure_haversine_m(
                    store_a.lat, store_a.lon, store_b.lat, store_b.lon
                )
                if dist_m <= walking_radius_m:
                    label = f"{int(round(dist_m))}m walk"
                    if self.add_undirected_edge(
                        store_a.name, store_b.name, "WALKING", label
                    ):
                        walking_edges += 1

        category_edges = 0
        if include_category_edges:
            for deal in deals:
                self.add_vertex(deal.store_name, "STORE", "Neighborhood")
                self.add_vertex(deal.category, "CATEGORY", "All Zones")
                if self.add_undirected_edge(
                    deal.store_name,
                    deal.category,
                    "CATEGORY",
                    f"Stocks {deal.category}",
                ):
                    category_edges += 1

        return walking_edges, category_edges

    def store_stocks_category(self, store_idx: int, category_name: str) -> bool:
        """Return True if store vertex has a CATEGORY edge to category_name. O(deg)."""
        cat_idx = self.find_vertex_id(category_name)
        if cat_idx == -1:
            return False
        return self.has_edge(store_idx, cat_idx, "CATEGORY")

    def get_vertices_by_type(self, vertex_type: str) -> list[GraphVertex]:
        """Return all vertices matching vertex_type ('STORE', 'MALL', 'CATEGORY'). O(V)."""
        matched: list[GraphVertex] = []
        for vertex in self.vertices:
            if vertex.vertex_type == vertex_type:
                matched.append(vertex)
        return matched

    def get_all_edges(self) -> list[tuple[str, str, str, str]]:
        """Export all undirected edges once as (name_a, name_b, edge_type, label). O(V + E)."""
        edges: list[tuple[str, str, str, str]] = []
        for vertex in self.vertices:
            curr = vertex.adj_head
            while curr is not None:
                if vertex.vertex_id < curr.target_idx:
                    neighbor = self.vertices[curr.target_idx]
                    edges.append((vertex.name, neighbor.name, curr.edge_type, curr.label))
                curr = curr.next
        return edges

    def bfs_discover(
        self,
        origin_name: str,
        max_hops: int = 4,
        include_category_bridges: bool = True,
        category_filter: str | None = None,
    ) -> BFSDiscoveryResult:
        """Run Breadth-First Search from origin_name to discover nearby outlets by hop count.

        Time Complexity: O(V + E)
        Space Complexity: O(V) for visited/hop/parent arrays and FIFOQueue.

        Args:
            origin_name: Starting Store or Mall vertex name.
            max_hops: Maximum BFS hop depth to explore (>= 1).
            include_category_bridges: If True, traverses both WALKING and CATEGORY
                edges (enabling discovery of stores sharing clearance categories);
                if False, traverses WALKING edges only (pure spatial proximity).
            category_filter: Optional category name (e.g., "Bakery"); if provided,
                STORE results are filtered to outlets stocking that category.

        Returns:
            BFSDiscoveryResult with hop-grouped discovered vertices and exact
            vertices_visited / edges_explored counts.
        """
        start_ns = time.perf_counter_ns()
        origin_idx = self.find_vertex_id(origin_name)
        if origin_idx == -1:
            raise ValueError(f"Origin vertex '{origin_name}' not found in StoreNetworkGraph")

        num_vertices = len(self.vertices)
        visited: list[bool] = [False] * num_vertices
        hop_dist: list[int] = [-1] * num_vertices
        parent_idx: list[int] = [-1] * num_vertices
        via_label: list[str] = [""] * num_vertices

        queue = FIFOQueue()
        visited[origin_idx] = True
        hop_dist[origin_idx] = 0
        queue.enqueue(origin_idx)

        vertices_visited = 0
        edges_explored = 0
        max_hop_reached = 0
        discovery_order: list[int] = []

        while not queue.is_empty():
            curr_idx = queue.dequeue()
            vertices_visited += 1
            curr_hop = hop_dist[curr_idx]

            if curr_hop > 0:
                discovery_order.append(curr_idx)
                if curr_hop > max_hop_reached:
                    max_hop_reached = curr_hop

            if curr_hop >= max_hops:
                continue

            edge = self.vertices[curr_idx].adj_head
            while edge is not None:
                if include_category_bridges or edge.edge_type == "WALKING":
                    edges_explored += 1
                    neighbor_idx = edge.target_idx
                    if not visited[neighbor_idx]:
                        visited[neighbor_idx] = True
                        hop_dist[neighbor_idx] = curr_hop + 1
                        parent_idx[neighbor_idx] = curr_idx
                        via_label[neighbor_idx] = edge.label or edge.edge_type
                        queue.enqueue(neighbor_idx)
                edge = edge.next

        # Reconstruct shortest paths and bucket discovered vertices by hop distance
        hop_buckets: list[list[BFSDiscoveredNode]] = []
        for _ in range(max_hop_reached + 1):
            hop_buckets.append([])

        for v_idx in discovery_order:
            vertex = self.vertices[v_idx]
            if category_filter is not None and vertex.vertex_type == "STORE":
                if not self.store_stocks_category(v_idx, category_filter):
                    continue

            # Reconstruct path from origin -> v_idx using parent_idx pointers
            reversed_path: list[str] = []
            walk = v_idx
            while walk != -1:
                reversed_path.append(self.vertices[walk].name)
                walk = parent_idx[walk]

            path_names: list[str] = []
            idx = len(reversed_path) - 1
            while idx >= 0:
                path_names.append(reversed_path[idx])
                idx -= 1

            hop = hop_dist[v_idx]
            hop_buckets[hop].append(
                BFSDiscoveredNode(
                    vertex_id=vertex.vertex_id,
                    name=vertex.name,
                    vertex_type=vertex.vertex_type,
                    zone=vertex.zone,
                    hop=hop,
                    path_names=path_names,
                    via_edge_label=via_label[v_idx],
                )
            )

        hop_groups: list[BFSHopGroup] = []
        for hop in range(1, max_hop_reached + 1):
            if hop_buckets[hop]:
                hop_groups.append(BFSHopGroup(hop=hop, nodes=hop_buckets[hop]))

        elapsed_ns = time.perf_counter_ns() - start_ns
        return BFSDiscoveryResult(
            origin_name=origin_name,
            hop_groups=hop_groups,
            vertices_visited=vertices_visited,
            edges_explored=edges_explored,
            max_hop_reached=max_hop_reached,
            elapsed_ns=elapsed_ns,
        )
