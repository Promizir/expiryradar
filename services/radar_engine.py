"""Stateful RadarEngine coordinator bridging pure dsa/ structures and Web/Streamlit UIs.

Maintains synchronized live instances of:
- StoreDirectory (per-store ActiveStoreDeals Singly Linked Lists — CLO4)
- BrowsingHistory (Doubly Linked List — CLO4)
- UrgentAlertTicker (Circular Linked List — CLO4)
- DealBST (Binary Search Tree keyed by deal_id — CLO5)
- StoreNetworkGraph (Adjacency-List Graph + BFS — CLO5)

Supports BOTH:
1. Deterministic 24-deal multi-wave seed mode (`reset_to_seed`)
2. Live Hyperlocal OpenStreetMap + OpenRouter AI mode (`scan_live_location`,
   `load_live_world`, `rebuild_live_graph_radius`)
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any

from data.seed_deals import (
    SEED_CATEGORIES,
    SEED_STORES,
    get_seed_deals,
    get_seed_network_spec,
)
from dsa.bst import DealBST
from dsa.circular_linked_list import UrgentAlertTicker
from dsa.doubly_linked_list import BrowsingHistory
from dsa.graph import StoreNetworkGraph
from dsa.models import (
    BFSDiscoveryResult,
    Deal,
    PruningReport,
    SearchResult,
    SortResult,
    Store,
)
from dsa.searching import binary_search_by_id, linear_search_by_id
from dsa.singly_linked_list import StoreDirectory
from dsa.sorting import merge_sort_deals, quick_sort_deals
from services.ai_inventory_service import generate_live_deals
from services.cache_manager import load_cached_scan, save_cached_scan
from services.geo_utils import haversine_m, offset_coordinate
from services.places_service import fetch_nearby_venues_with_source


@dataclass(slots=True)
class OperationLogEntry:
    """Single instrumented telemetry entry displayed in the Complexity Inspector."""

    seq: int
    clock_label: str
    action: str
    structure_or_algo: str
    complexity: str
    metrics_summary: str
    elapsed_us: float


class RadarEngine:
    """Facade coordinating synchronized mutations across all live ExpiryRadar DSA structures."""

    def __init__(self) -> None:
        self.store_directory: StoreDirectory = StoreDirectory()
        self.deal_bst: DealBST = DealBST()
        self.urgent_ticker: UrgentAlertTicker = UrgentAlertTicker()
        self.browsing_history: BrowsingHistory = BrowsingHistory(max_capacity=50)
        self.network_graph: StoreNetworkGraph = StoreNetworkGraph()

        self.simulated_hours_elapsed: float = 0.0
        self.next_auto_deal_id: int = 200
        self.telemetry_log: list[OperationLogEntry] = []
        self._log_seq: int = 0

        self.last_pruning_report: PruningReport | None = None
        self.last_sort_result: SortResult | None = None
        self.last_search_results: dict[str, SearchResult] | None = None
        self.last_search_target_id: int | None = None
        self.last_bfs_result: BFSDiscoveryResult | None = None
        self.last_ticker_wrapped: bool = False

        # Live Hyperlocal Geographic Metadata
        self.is_live_mode: bool = False
        self.user_lat: float = 25.2048
        self.user_lon: float = 55.2708
        self.scan_radius_m: int = 1500
        self.walking_radius_m: float = 450.0
        self.map_source: str = "Seed Dataset (Demo)"
        self.ai_source: str = "Multi-Wave Seed Inventory"
        self.live_stores: list[Store] = []

    @classmethod
    def create_seeded(cls) -> RadarEngine:
        """Create a fresh RadarEngine hydrated with the 24-deal multi-wave seed dataset."""
        engine = cls()
        engine.reset_to_seed()
        return engine

    def _record_log(
        self,
        action: str,
        structure_or_algo: str,
        complexity: str,
        metrics_summary: str,
        elapsed_us: float,
    ) -> None:
        self._log_seq += 1
        entry = OperationLogEntry(
            seq=self._log_seq,
            clock_label=f"T+{self.simulated_hours_elapsed:.1f}h",
            action=action,
            structure_or_algo=structure_or_algo,
            complexity=complexity,
            metrics_summary=metrics_summary,
            elapsed_us=round(elapsed_us, 2),
        )
        self.telemetry_log.insert(0, entry)
        if len(self.telemetry_log) > 60:
            self.telemetry_log.pop()

    def _build_seed_geo_stores(self) -> list[Store]:
        """Give seed stores realistic map coordinates around default center for map previews."""
        offsets = [
            (120.0, 90.0),
            (180.0, -70.0),
            (-160.0, 140.0),
            (360.0, 210.0),
            (420.0, 290.0),
            (-320.0, 260.0),
            (540.0, -240.0),
            (610.0, -310.0),
        ]
        stores: list[Store] = []
        for idx, (sname, stype, zone) in enumerate(SEED_STORES):
            north_m, east_m = offsets[idx % len(offsets)]
            lat, lon = offset_coordinate(self.user_lat, self.user_lon, north_m, east_m)
            stores.append(
                Store(
                    store_id=f"seed_{idx + 1}",
                    name=sname,
                    venue_type=stype.lower(),
                    lat=lat,
                    lon=lon,
                    address=zone,
                    distance_from_user_m=haversine_m(self.user_lat, self.user_lon, lat, lon),
                )
            )
        return stores

    def reset_to_seed(self) -> None:
        """Rebuild all 5 live DSA structures from data/seed_deals.py."""
        start_ns = time.perf_counter_ns()
        self.store_directory = StoreDirectory()
        self.deal_bst = DealBST()
        self.urgent_ticker = UrgentAlertTicker()
        self.browsing_history = BrowsingHistory(max_capacity=50)
        self.network_graph = StoreNetworkGraph()

        self.simulated_hours_elapsed = 0.0
        self.telemetry_log = []
        self._log_seq = 0
        self.last_pruning_report = None
        self.last_sort_result = None
        self.last_search_results = None
        self.last_search_target_id = None
        self.last_bfs_result = None
        self.last_ticker_wrapped = False

        self.is_live_mode = False
        self.map_source = "Seed Dataset (Demo)"
        self.ai_source = "Multi-Wave Seed Inventory"
        self.live_stores = self._build_seed_geo_stores()

        # 1. Populate StoreNetworkGraph topology
        vertices, edges = get_seed_network_spec()
        for name, vtype, zone in vertices:
            self.network_graph.add_vertex(name, vtype, zone)
        for name_a, name_b, etype, label in edges:
            self.network_graph.add_undirected_edge(name_a, name_b, etype, label)

        # 2. Populate StoreDirectory (SLLs), DealBST, and UrgentAlertTicker (CLL)
        seed_deals = get_seed_deals()
        max_id = 199
        bst_comparisons = 0
        sll_relinks = 0
        cll_inserted = 0

        for deal in seed_deals:
            if deal.deal_id > max_id:
                max_id = deal.deal_id
            sll_relinks += self.store_directory.insert_deal(deal, at_head=False)
            bst_comparisons += self.deal_bst.insert(deal)
            if deal.is_urgent and self.urgent_ticker.insert_urgent(deal) > 0:
                cll_inserted += 1

        self.next_auto_deal_id = max_id + 1
        elapsed_us = (time.perf_counter_ns() - start_ns) / 1000.0

        self._record_log(
            action="Hydrate Seed Dataset",
            structure_or_algo="SLL + BST + CLL + Graph",
            complexity="O(n log n + V + E)",
            metrics_summary=(
                f"{len(seed_deals)} deals loaded | SLL relinks: {sll_relinks} | "
                f"BST comps: {bst_comparisons} (h={self.deal_bst.height()}) | "
                f"Urgent CLL: {cll_inserted} | Graph: {self.network_graph.vertex_count()}V/"
                f"{self.network_graph.edge_count}E"
            ),
            elapsed_us=elapsed_us,
        )

    def load_live_world(
        self,
        user_lat: float,
        user_lon: float,
        store_dicts: list[dict[str, Any]],
        deal_dicts: list[dict[str, Any]],
        walking_radius_m: float = 450.0,
        map_source: str = "OpenStreetMap (Live)",
        ai_source: str = "OpenRouter AI",
        scan_radius_m: int = 1500,
    ) -> dict[str, Any]:
        """Populate all 5 pure DSA structures from live geographic stores & deals."""
        start_ns = time.perf_counter_ns()
        self.store_directory = StoreDirectory()
        self.deal_bst = DealBST()
        self.urgent_ticker = UrgentAlertTicker()
        self.browsing_history = BrowsingHistory(max_capacity=50)
        self.network_graph = StoreNetworkGraph()

        self.simulated_hours_elapsed = 0.0
        self.last_pruning_report = None
        self.last_sort_result = None
        self.last_search_results = None
        self.last_search_target_id = None
        self.last_bfs_result = None
        self.last_ticker_wrapped = False

        self.is_live_mode = True
        self.user_lat = round(float(user_lat), 6)
        self.user_lon = round(float(user_lon), 6)
        self.scan_radius_m = int(scan_radius_m)
        self.walking_radius_m = float(walking_radius_m)
        self.map_source = map_source
        self.ai_source = ai_source

        stores: list[Store] = []
        for idx, sd in enumerate(store_dicts, start=1):
            s_lat = float(sd["lat"])
            s_lon = float(sd["lon"])
            dist_m = float(
                sd.get("distance_from_user_m")
                if sd.get("distance_from_user_m") is not None
                else haversine_m(self.user_lat, self.user_lon, s_lat, s_lon)
            )
            stores.append(
                Store(
                    store_id=str(sd.get("store_id", f"live_{idx}")),
                    name=str(sd["name"]),
                    venue_type=str(sd.get("venue_type", "supermarket")),
                    lat=s_lat,
                    lon=s_lon,
                    address=str(sd.get("address", "")),
                    distance_from_user_m=round(dist_m, 1),
                )
            )
        self.live_stores = stores

        # Pre-register every discovered store in StoreDirectory so all appear in SLL view
        for st_obj in stores:
            self.store_directory.get_or_create_store(st_obj.name)

        live_deals: list[Deal] = []
        max_id = 199
        sll_relinks = 0
        bst_comps = 0
        cll_inserted = 0

        for dd in deal_dicts:
            deal = Deal(
                deal_id=int(dd["deal_id"]),
                item_name=str(dd["item_name"]),
                store_name=str(dd["store_name"]),
                category=str(dd["category"]),
                original_price=float(dd["original_price"]),
                discounted_price=float(dd["discounted_price"]),
                discount_percent=float(dd.get("discount_percent", 0.0)),
                hours_until_expiry=float(dd["hours_until_expiry"]),
            )
            live_deals.append(deal)
            if deal.deal_id > max_id:
                max_id = deal.deal_id
            sll_relinks += self.store_directory.insert_deal(deal, at_head=False)
            bst_comps += self.deal_bst.insert(deal)
            if deal.is_urgent and self.urgent_ticker.insert_urgent(deal) > 0:
                cll_inserted += 1

        self.next_auto_deal_id = max_id + 1

        walking_edges, category_edges = self.network_graph.build_from_live_stores(
            stores=self.live_stores,
            deals=live_deals,
            walking_radius_m=self.walking_radius_m,
            include_category_edges=True,
        )

        elapsed_us = (time.perf_counter_ns() - start_ns) / 1000.0
        self._record_log(
            action="Load Live Neighborhood",
            structure_or_algo="SLL + BST + CLL + Live Graph",
            complexity="O(S^2 + n log n)",
            metrics_summary=(
                f"{len(stores)} stores, {len(live_deals)} deals | "
                f"Walking edges (<={int(self.walking_radius_m)}m): {walking_edges} | "
                f"Category edges: {category_edges} | Urgent CLL: {cll_inserted} | "
                f"BST h={self.deal_bst.height()}"
            ),
            elapsed_us=elapsed_us,
        )
        return {
            "stores_loaded": len(stores),
            "deals_loaded": len(live_deals),
            "walking_edges": walking_edges,
            "category_edges": category_edges,
            "urgent_count": cll_inserted,
            "map_source": self.map_source,
            "ai_source": self.ai_source,
        }

    def scan_live_location(
        self,
        lat: float,
        lon: float,
        radius_m: int = 1500,
        walking_radius_m: float = 450.0,
        force_refresh: bool = False,
    ) -> dict[str, Any]:
        """Scan real nearby venues via OpenStreetMap + generate deals via OpenRouter (with cache)."""
        cached = None if force_refresh else load_cached_scan(lat, lon, radius_m=radius_m)
        if cached is not None:
            stores = cached["stores"]
            deals = cached["deals"]
            map_source = f"{cached.get('map_source', 'OpenStreetMap')} (Cached)"
            ai_source = f"{cached.get('ai_source', 'OpenRouter')} (Cached)"
        else:
            stores, map_source = fetch_nearby_venues_with_source(
                lat=lat, lon=lon, radius_m=radius_m, limit=14
            )
            deals, ai_source = generate_live_deals(stores)
            # Only cache genuine live OpenStreetMap scans — never poison cache with fallback data
            if stores and deals and map_source == "OpenStreetMap (Live)":
                save_cached_scan(
                    lat=lat,
                    lon=lon,
                    radius_m=radius_m,
                    stores=stores,
                    deals=deals,
                    ai_source=ai_source,
                    map_source=map_source,
                )

        return self.load_live_world(
            user_lat=lat,
            user_lon=lon,
            store_dicts=stores,
            deal_dicts=deals,
            walking_radius_m=walking_radius_m,
            map_source=map_source,
            ai_source=ai_source,
            scan_radius_m=radius_m,
        )

    def rebuild_live_graph_radius(self, walking_radius_m: float) -> tuple[int, int]:
        """Rebuild StoreNetworkGraph walking edges dynamically for a new walking radius."""
        start_ns = time.perf_counter_ns()
        self.walking_radius_m = float(walking_radius_m)
        active_deals = self.store_directory.collect_all_active_deals()
        walking_edges, category_edges = self.network_graph.build_from_live_stores(
            stores=self.live_stores,
            deals=active_deals,
            walking_radius_m=self.walking_radius_m,
            include_category_edges=True,
        )
        self.last_bfs_result = None
        elapsed_us = (time.perf_counter_ns() - start_ns) / 1000.0
        self._record_log(
            action=f"Rebuild Graph (R={int(self.walking_radius_m)}m)",
            structure_or_algo="StoreNetworkGraph (Haversine)",
            complexity="O(S^2 + D)",
            metrics_summary=(
                f"Walking edges (<={int(self.walking_radius_m)}m): {walking_edges} | "
                f"Category edges: {category_edges} | Total: {self.network_graph.vertex_count()}V/"
                f"{self.network_graph.edge_count}E"
            ),
            elapsed_us=elapsed_us,
        )
        return walking_edges, category_edges

    def get_all_active_deals(self) -> list[Deal]:
        """Collect snapshot of all currently active deals from StoreDirectory SLLs."""
        return self.store_directory.collect_all_active_deals()

    def get_store_names(self) -> list[str]:
        """Return known store names in stable display order."""
        names = [s.store_name for s in self.store_directory.iter_stores()]
        if not self.is_live_mode:
            for seed_store, _stype, _zone in SEED_STORES:
                if seed_store not in names:
                    names.append(seed_store)
        else:
            for st_obj in self.live_stores:
                if st_obj.name not in names:
                    names.append(st_obj.name)
        return names

    def get_category_names(self) -> list[str]:
        """Return known clearance categories."""
        cats = list(SEED_CATEGORIES) if not self.is_live_mode else [
            "Bakery",
            "Dairy",
            "Pharmacy",
            "Produce",
            "Prepared Food",
        ]
        for deal in self.get_all_active_deals():
            if deal.category not in cats:
                cats.append(deal.category)
        return cats

    def get_store_deal_counts(self) -> dict[str, int]:
        """Map each store name to its current active deal count."""
        return {
            store_sll.store_name: store_sll.size
            for store_sll in self.store_directory.iter_stores()
        }

    def add_new_deal(
        self,
        item_name: str,
        store_name: str,
        category: str,
        original_price: float,
        discounted_price: float,
        hours_until_expiry: float,
        deal_id: int | None = None,
    ) -> tuple[Deal, str]:
        """Add a brand-new clearance deal live across SLL, BST, CLL (if <= 1h), and Graph."""
        start_ns = time.perf_counter_ns()

        if deal_id is None:
            assigned_id = self.next_auto_deal_id
            while self.deal_bst.search(assigned_id).found_deal is not None:
                assigned_id += 1
            self.next_auto_deal_id = assigned_id + 1
        else:
            if self.deal_bst.search(deal_id).found_deal is not None:
                raise ValueError(f"Deal ID #{deal_id} already exists in DealBST.")
            assigned_id = deal_id
            if assigned_id >= self.next_auto_deal_id:
                self.next_auto_deal_id = assigned_id + 1

        new_deal = Deal(
            deal_id=assigned_id,
            item_name=item_name.strip(),
            store_name=store_name.strip(),
            category=category.strip(),
            original_price=float(original_price),
            discounted_price=float(discounted_price),
            hours_until_expiry=float(hours_until_expiry),
        )

        # 1. Insert at head of store's Singly Linked List in O(1)
        sll_relinks = self.store_directory.insert_deal(new_deal, at_head=True)

        # 2. Insert into DealBST in O(log n) average
        bst_comps = self.deal_bst.insert(new_deal)

        # 3. Conditionally insert into UrgentAlertTicker (CLL) if 0 < hours <= 1.0
        cll_relinks = 0
        if new_deal.is_urgent:
            cll_relinks = self.urgent_ticker.insert_urgent(new_deal)

        # 4. Ensure store & category vertices and affinity edge exist in StoreNetworkGraph
        self.network_graph.add_vertex(new_deal.store_name, "STORE", "Neighborhood")
        self.network_graph.add_vertex(new_deal.category, "CATEGORY", "All Zones")
        self.network_graph.add_undirected_edge(
            new_deal.store_name,
            new_deal.category,
            "CATEGORY",
            f"Stocks {new_deal.category}",
        )

        elapsed_us = (time.perf_counter_ns() - start_ns) / 1000.0
        cll_note = " + promoted to Urgent CLL" if cll_relinks > 0 else ""
        summary = (
            f"Added #{new_deal.deal_id} '{new_deal.item_name}' | "
            f"SLL head relinks: {sll_relinks} | BST comps: {bst_comps}{cll_note}"
        )
        self._record_log(
            action=f"Add Deal #{new_deal.deal_id}",
            structure_or_algo="SLL + BST" + (" + CLL" if cll_relinks > 0 else ""),
            complexity="O(1) SLL / O(log n) BST",
            metrics_summary=summary,
            elapsed_us=elapsed_us,
        )
        return new_deal, summary

    def advance_time_by_hours(self, hours: float = 1.0) -> PruningReport:
        """Simulate time passing: decrement hours once, prune SLL & BST, sync CLL."""
        start_ns = time.perf_counter_ns()

        # 1. Single-pass O(n) decrement + in-place SLL unlinking (0 array shifts)
        (
            pruned_deals,
            nodes_traversed,
            pointer_relinks,
            store_stats,
        ) = self.store_directory.decrement_and_prune_all(hours)

        # 2. Delete each expired deal_id from DealBST (3-case BST deletion)
        bst_deletions = 0
        bst_comparisons = 0
        for expired in pruned_deals:
            deleted, comps = self.deal_bst.delete(expired.deal_id)
            bst_comparisons += comps
            if deleted:
                bst_deletions += 1

        # 3. Synchronize UrgentAlertTicker (CLL): unlink expired, add newly <= 1.0h deals
        remaining_deals = self.store_directory.collect_all_active_deals()
        newly_urgent_count, cll_removed = self.urgent_ticker.sync_with_live_deals(
            remaining_deals
        )

        self.simulated_hours_elapsed = round(self.simulated_hours_elapsed + hours, 2)
        elapsed_ns = time.perf_counter_ns() - start_ns

        report = PruningReport(
            pruned_deals=pruned_deals,
            nodes_traversed=nodes_traversed,
            pointer_relinks=pointer_relinks,
            bst_deletions=bst_deletions,
            bst_comparisons=bst_comparisons,
            newly_urgent_count=newly_urgent_count,
            elapsed_ns=elapsed_ns,
            store_stats=store_stats,
        )
        self.last_pruning_report = report

        self._record_log(
            action=f"Simulate +{hours:.1f}h",
            structure_or_algo="SLL Prune + BST Delete + CLL Sync",
            complexity="O(n + k log n)",
            metrics_summary=(
                f"Traversed {nodes_traversed} SLL nodes | Pruned {len(pruned_deals)} "
                f"({pointer_relinks} relinks, 0 shifts) | BST del: {bst_deletions} "
                f"({bst_comparisons} comps) | CLL +{newly_urgent_count}/-{cll_removed}"
            ),
            elapsed_us=elapsed_ns / 1000.0,
        )
        return report

    def get_feed_deals(
        self,
        sort_algo: str = "Merge Sort",
        criterion: str = "discount_percent",
        store_filter: str = "All Stores",
        category_filter: str = "All Categories",
        record_telemetry: bool = True,
    ) -> SortResult:
        """Collect active deals from SLLs, filter, and sort via custom Merge or Quick Sort."""
        snapshot = self.store_directory.collect_all_active_deals()
        filtered: list[Deal] = []
        for deal in snapshot:
            if store_filter != "All Stores" and deal.store_name != store_filter:
                continue
            if category_filter != "All Categories" and deal.category != category_filter:
                continue
            filtered.append(deal)

        if sort_algo == "Quick Sort":
            result = quick_sort_deals(filtered, criterion=criterion)
            complexity = "O(n log n) avg"
        else:
            result = merge_sort_deals(filtered, criterion=criterion)
            complexity = "O(n log n) worst"

        self.last_sort_result = result
        if record_telemetry:
            self._record_log(
                action=f"Sort Feed ({criterion})",
                structure_or_algo=result.algorithm,
                complexity=complexity,
                metrics_summary=(
                    f"{len(filtered)} deals | Comparisons: {result.comparisons} | "
                    f"Swaps/Writes: {result.swaps_or_writes} | Calls: {result.recursive_calls}"
                ),
                elapsed_us=result.elapsed_ns / 1000.0,
            )
        return result

    def compare_all_searches(self, deal_id: int) -> dict[str, SearchResult]:
        """Run Linear Search, Binary Search, and DealBST.search on the same deal_id."""
        snapshot = self.store_directory.collect_all_active_deals()
        lin = linear_search_by_id(snapshot, deal_id)
        bin_res = binary_search_by_id(snapshot, deal_id, is_presorted=False)
        bst_res = self.deal_bst.search(deal_id)

        results = {
            "linear": lin,
            "binary": bin_res,
            "bst": bst_res,
        }
        self.last_search_results = results
        self.last_search_target_id = deal_id

        status = "HIT" if bst_res.found_deal is not None else "MISS"
        self._record_log(
            action=f"Search ID #{deal_id} ({status})",
            structure_or_algo="Linear vs Binary vs BST",
            complexity="O(n) vs O(log n) vs O(log n)",
            metrics_summary=(
                f"Linear: {lin.comparisons} comps | "
                f"Binary: {bin_res.comparisons} (+{bin_res.prep_comparisons} sort prep) | "
                f"BST: {bst_res.comparisons} comps"
            ),
            elapsed_us=(lin.elapsed_ns + bin_res.elapsed_ns + bst_res.elapsed_ns) / 1000.0,
        )
        return results

    def inspect_deal(self, deal: Deal) -> tuple[int, int]:
        """Push a deal onto BrowsingHistory (DLL) in O(1)."""
        start_ns = time.perf_counter_ns()
        updates, truncated = self.browsing_history.visit(deal)
        elapsed_us = (time.perf_counter_ns() - start_ns) / 1000.0
        if updates > 0:
            trunc_note = f" | Truncated {truncated} forward nodes" if truncated > 0 else ""
            self._record_log(
                action=f"Inspect Deal #{deal.deal_id}",
                structure_or_algo="BrowsingHistory (DLL)",
                complexity="O(1)",
                metrics_summary=(
                    f"Pointer updates: {updates} | History size: {len(self.browsing_history)}"
                    f"{trunc_note}"
                ),
                elapsed_us=elapsed_us,
            )
        return updates, truncated

    def navigate_history_back(self) -> Deal | None:
        """Step backward one node in BrowsingHistory (DLL) in O(1)."""
        start_ns = time.perf_counter_ns()
        deal, hops = self.browsing_history.go_back()
        elapsed_us = (time.perf_counter_ns() - start_ns) / 1000.0
        if deal is not None:
            self._record_log(
                action=f"History Back -> #{deal.deal_id}",
                structure_or_algo="BrowsingHistory (DLL)",
                complexity="O(1)",
                metrics_summary=f"Moved current = current.prev ({hops} pointer hop)",
                elapsed_us=elapsed_us,
            )
        return deal

    def navigate_history_forward(self) -> Deal | None:
        """Step forward one node in BrowsingHistory (DLL) in O(1)."""
        start_ns = time.perf_counter_ns()
        deal, hops = self.browsing_history.go_forward()
        elapsed_us = (time.perf_counter_ns() - start_ns) / 1000.0
        if deal is not None:
            self._record_log(
                action=f"History Forward -> #{deal.deal_id}",
                structure_or_algo="BrowsingHistory (DLL)",
                complexity="O(1)",
                metrics_summary=f"Moved current = current.next ({hops} pointer hop)",
                elapsed_us=elapsed_us,
            )
        return deal

    def step_urgent_ticker(self) -> tuple[Deal | None, bool]:
        """Advance UrgentAlertTicker (CLL) cursor by one step in O(1)."""
        start_ns = time.perf_counter_ns()
        deal, wrapped = self.urgent_ticker.advance_ticker()
        elapsed_us = (time.perf_counter_ns() - start_ns) / 1000.0
        self.last_ticker_wrapped = wrapped
        if deal is not None:
            wrap_note = " (wrapped tail.next -> head!)" if wrapped else ""
            self._record_log(
                action=f"Ticker Next -> #{deal.deal_id}",
                structure_or_algo="UrgentAlertTicker (CLL)",
                complexity="O(1)",
                metrics_summary=f"Ring size: {len(self.urgent_ticker)}{wrap_note}",
                elapsed_us=elapsed_us,
            )
        return deal, wrapped

    def discover_nearby_outlets(
        self,
        origin_name: str,
        max_hops: int = 3,
        include_category_bridges: bool = True,
        category_filter: str | None = None,
    ) -> BFSDiscoveryResult:
        """Run BFS on StoreNetworkGraph and log traversal metrics."""
        result = self.network_graph.bfs_discover(
            origin_name=origin_name,
            max_hops=max_hops,
            include_category_bridges=include_category_bridges,
            category_filter=category_filter,
        )
        self.last_bfs_result = result
        mode = "Walking + Category" if include_category_bridges else "Walking Only"
        self._record_log(
            action=f"BFS from {origin_name}",
            structure_or_algo=f"StoreNetworkGraph ({mode})",
            complexity="O(V + E)",
            metrics_summary=(
                f"Visited {result.vertices_visited}V | Explored {result.edges_explored}E | "
                f"Max hop: {result.max_hop_reached}"
            ),
            elapsed_us=result.elapsed_ns / 1000.0,
        )
        return result
