"""ExpiryRadar Web Server — Pure Standard-Library REST API & Static SPA Host.

Wraps the existing RadarEngine (services/radar_engine.py) and pure dsa/ engine
behind a lightweight ThreadingHTTPServer JSON API, serving the structured
HTML5/CSS3/JS frontend from web/.

Zero third-party dependencies required — launches cleanly on Python 3.11+ with:
    python server.py
"""

from __future__ import annotations

import argparse
import json
import mimetypes
import os
import threading
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

from dsa.benchmarks import run_lookup_benchmarks, run_pruning_benchmarks
from dsa.models import BFSDiscoveryResult, Deal, PruningReport, SearchResult, SortResult
from services.radar_engine import RadarEngine

ROOT_DIR = Path(__file__).resolve().parent
WEB_DIR = ROOT_DIR / "web"
DSA_DIR = ROOT_DIR / "dsa"

ALLOWED_DSA_FILES: tuple[tuple[str, str], ...] = (
    ("singly_linked_list.py", "CLO1 & CLO4 — Singly Linked List (ActiveStoreDeals)"),
    ("doubly_linked_list.py", "CLO4 — Doubly Linked List (BrowsingHistory)"),
    ("circular_linked_list.py", "CLO4 — Circular Linked List (UrgentAlertTicker)"),
    ("sorting.py", "CLO3 — Custom Merge Sort & Quick Sort"),
    ("searching.py", "CLO3 — Linear Search & Binary Search"),
    ("bst.py", "CLO5 — Binary Search Tree (DealBST)"),
    ("graph.py", "CLO5 — Adjacency-List Graph & BFS (StoreNetworkGraph)"),
    ("benchmarks.py", "CLO1 & CLO2 — Empirical Benchmark Engine"),
    ("models.py", "Core Domain Models (Deal & Metrics)"),
)


def _serialize_deal(deal: Deal) -> dict[str, Any]:
    return {
        "deal_id": deal.deal_id,
        "item_name": deal.item_name,
        "store_name": deal.store_name,
        "category": deal.category,
        "original_price": deal.original_price,
        "discounted_price": deal.discounted_price,
        "discount_percent": deal.discount_percent,
        "hours_until_expiry": deal.hours_until_expiry,
        "is_urgent": deal.is_urgent,
        "is_expired": deal.is_expired,
    }


def _serialize_sort(res: SortResult) -> dict[str, Any]:
    return {
        "algorithm": res.algorithm,
        "criterion": res.criterion,
        "comparisons": res.comparisons,
        "swaps_or_writes": res.swaps_or_writes,
        "recursive_calls": res.recursive_calls,
        "elapsed_us": round(res.elapsed_ns / 1000.0, 2),
        "deals": [_serialize_deal(d) for d in res.sorted_deals],
    }


def _serialize_search(res: SearchResult) -> dict[str, Any]:
    return {
        "algorithm": res.algorithm,
        "found_deal": _serialize_deal(res.found_deal) if res.found_deal else None,
        "comparisons": res.comparisons,
        "prep_comparisons": res.prep_comparisons,
        "elapsed_us": round(res.elapsed_ns / 1000.0, 2),
        "visited_ids": list(res.visited_ids),
        "index": res.index,
    }


def _serialize_pruning(rep: PruningReport) -> dict[str, Any]:
    return {
        "pruned_deals": [_serialize_deal(d) for d in rep.pruned_deals],
        "nodes_traversed": rep.nodes_traversed,
        "pointer_relinks": rep.pointer_relinks,
        "bst_deletions": rep.bst_deletions,
        "bst_comparisons": rep.bst_comparisons,
        "newly_urgent_count": rep.newly_urgent_count,
        "elapsed_us": round(rep.elapsed_ns / 1000.0, 2),
        "store_stats": [
            {
                "store_name": s.store_name,
                "pruned_count": s.pruned_count,
                "remaining_count": s.remaining_count,
                "nodes_traversed": s.nodes_traversed,
                "pointer_relinks": s.pointer_relinks,
            }
            for s in rep.store_stats
        ],
    }


def _serialize_bfs(res: BFSDiscoveryResult) -> dict[str, Any]:
    return {
        "origin_name": res.origin_name,
        "vertices_visited": res.vertices_visited,
        "edges_explored": res.edges_explored,
        "max_hop_reached": res.max_hop_reached,
        "elapsed_us": round(res.elapsed_ns / 1000.0, 2),
        "hop_groups": [
            {
                "hop": g.hop,
                "nodes": [
                    {
                        "vertex_id": n.vertex_id,
                        "name": n.name,
                        "vertex_type": n.vertex_type,
                        "zone": n.zone,
                        "hop": n.hop,
                        "path_names": list(n.path_names),
                        "via_edge_label": n.via_edge_label,
                    }
                    for n in g.nodes
                ],
            }
            for g in res.hop_groups
        ],
    }


def serialize_engine_state(engine: RadarEngine) -> dict[str, Any]:
    """Serialize full live state of all 5 DSA structures + telemetry for the UI."""
    graph = engine.network_graph
    vertices_payload: list[dict[str, Any]] = []
    for v in graph.vertices:
        neighbors: list[dict[str, Any]] = []
        edge = v.adj_head
        while edge is not None:
            nb = graph.vertices[edge.target_idx]
            neighbors.append(
                {
                    "vertex_id": nb.vertex_id,
                    "name": nb.name,
                    "vertex_type": nb.vertex_type,
                    "edge_type": edge.edge_type,
                    "label": edge.label,
                }
            )
            edge = edge.next
        vertices_payload.append(
            {
                "vertex_id": v.vertex_id,
                "name": v.name,
                "vertex_type": v.vertex_type,
                "zone": v.zone,
                "neighbors": neighbors,
            }
        )

    ticker_current = engine.urgent_ticker.current_deal()
    history_current = engine.browsing_history.current_deal()

    return {
        "clock_hours": engine.simulated_hours_elapsed,
        "active_count": engine.store_directory.total_deal_count(),
        "stores": engine.get_store_names(),
        "categories": engine.get_category_names(),
        "malls": [v.name for v in graph.get_vertices_by_type("MALL")],
        "store_counts": engine.get_store_deal_counts(),
        "urgent_ticker": {
            "size": len(engine.urgent_ticker),
            "valid": engine.urgent_ticker.verify_circular_invariant(),
            "wrapped": engine.last_ticker_wrapped,
            "current": _serialize_deal(ticker_current) if ticker_current else None,
            "ring": [
                {"deal": _serialize_deal(d), "is_current": is_curr}
                for d, is_curr in engine.urgent_ticker.to_ring_list()
            ],
        },
        "history": {
            "size": len(engine.browsing_history),
            "can_back": engine.browsing_history.can_go_back(),
            "can_forward": engine.browsing_history.can_go_forward(),
            "current": _serialize_deal(history_current) if history_current else None,
            "nodes": [
                {"deal": _serialize_deal(d), "is_current": is_curr}
                for d, is_curr in engine.browsing_history.to_annotated_list()
            ],
        },
        "store_chains": [
            {
                "store_name": store_sll.store_name,
                "size": store_sll.size,
                "deals": [_serialize_deal(d) for d in store_sll.to_list()],
            }
            for store_sll in engine.store_directory.iter_stores()
        ],
        "bst": {
            "size": len(engine.deal_bst),
            "height": engine.deal_bst.height(),
            "root_id": engine.deal_bst.root.deal.deal_id if engine.deal_bst.root else None,
            "nodes_preorder": [_serialize_deal(d) for d in engine.deal_bst.iter_nodes_preorder()],
            "edges": [
                {"parent": p, "child": c, "side": s} for p, c, s in engine.deal_bst.iter_edges()
            ],
            "inorder": [_serialize_deal(d) for d in engine.deal_bst.inorder_traversal()],
        },
        "graph": {
            "vertex_count": graph.vertex_count(),
            "edge_count": graph.edge_count,
            "vertices": vertices_payload,
            "edges": [
                {"a": a, "b": b, "edge_type": etype, "label": label}
                for a, b, etype, label in graph.get_all_edges()
            ],
        },
        "telemetry": [
            {
                "seq": e.seq,
                "clock_label": e.clock_label,
                "action": e.action,
                "structure_or_algo": e.structure_or_algo,
                "complexity": e.complexity,
                "metrics_summary": e.metrics_summary,
                "elapsed_us": e.elapsed_us,
            }
            for e in engine.telemetry_log[:30]
        ],
        "last_pruning": (
            _serialize_pruning(engine.last_pruning_report)
            if engine.last_pruning_report
            else None
        ),
        "live_geo": {
            "is_live_mode": engine.is_live_mode,
            "user_lat": engine.user_lat,
            "user_lon": engine.user_lon,
            "scan_radius_m": engine.scan_radius_m,
            "walking_radius_m": engine.walking_radius_m,
            "map_source": engine.map_source,
            "ai_source": engine.ai_source,
            "stores": [
                {
                    "store_id": st_obj.store_id,
                    "name": st_obj.name,
                    "venue_type": st_obj.venue_type,
                    "lat": st_obj.lat,
                    "lon": st_obj.lon,
                    "address": st_obj.address,
                    "distance_from_user_m": st_obj.distance_from_user_m,
                }
                for st_obj in engine.live_stores
            ],
        },
        "dsa_files": [{"file": fname, "label": label} for fname, label in ALLOWED_DSA_FILES],
    }


def handle_api_get(
    engine: RadarEngine, path: str, query_params: dict[str, list[str]] | None = None
) -> tuple[int, dict[str, Any]]:
    """Pure in-process dispatcher for GET /api/* routes."""
    params = query_params or {}
    if path == "/api/health":
        return HTTPStatus.OK, {
            "status": "ok",
            "service": "expiryradar",
            "active_count": engine.store_directory.total_deal_count(),
        }

    if path == "/api/state":
        return HTTPStatus.OK, serialize_engine_state(engine)

    if path == "/api/source":
        fname = params.get("file", ["singly_linked_list.py"])[0]
        allowed_names = {f for f, _label in ALLOWED_DSA_FILES}
        if fname not in allowed_names:
            return HTTPStatus.BAD_REQUEST, {"error": "Invalid DSA source file requested"}
        source_path = DSA_DIR / fname
        content = source_path.read_text(encoding="utf-8")
        return HTTPStatus.OK, {
            "file": fname,
            "line_count": len(content.splitlines()),
            "code": content,
        }

    return HTTPStatus.NOT_FOUND, {"error": f"Unknown API endpoint: {path}"}


def handle_api_post(
    engine: RadarEngine, path: str, body: dict[str, Any]
) -> tuple[int, dict[str, Any]]:
    """Pure in-process dispatcher for POST /api/* routes."""
    try:
        if path == "/api/sort":
            algo = str(body.get("algorithm", "Merge Sort"))
            criterion = str(body.get("criterion", "discount_percent"))
            store_filter = str(body.get("store_filter", "All Stores"))
            category_filter = str(body.get("category_filter", "All Categories"))
            record_telemetry = bool(body.get("record_telemetry", True))

            if algo == "Compare Both":
                m_res = engine.get_feed_deals(
                    "Merge Sort", criterion, store_filter, category_filter, record_telemetry
                )
                q_res = engine.get_feed_deals(
                    "Quick Sort", criterion, store_filter, category_filter, record_telemetry
                )
                return HTTPStatus.OK, {
                    "mode": "compare",
                    "primary": _serialize_sort(m_res),
                    "merge": _serialize_sort(m_res),
                    "quick": _serialize_sort(q_res),
                    "state": serialize_engine_state(engine),
                }

            res = engine.get_feed_deals(
                algo, criterion, store_filter, category_filter, record_telemetry
            )
            return HTTPStatus.OK, {
                "mode": "single",
                "primary": _serialize_sort(res),
                "state": serialize_engine_state(engine),
            }

        if path == "/api/search":
            deal_id = int(body.get("deal_id", 0))
            results = engine.compare_all_searches(deal_id)
            return HTTPStatus.OK, {
                "target_id": deal_id,
                "linear": _serialize_search(results["linear"]),
                "binary": _serialize_search(results["binary"]),
                "bst": _serialize_search(results["bst"]),
                "state": serialize_engine_state(engine),
            }

        if path == "/api/advance-time":
            hours = float(body.get("hours", 1.0))
            report = engine.advance_time_by_hours(hours)
            return HTTPStatus.OK, {
                "report": _serialize_pruning(report),
                "state": serialize_engine_state(engine),
            }

        if path == "/api/add-deal":
            deal, summary = engine.add_new_deal(
                item_name=str(body.get("item_name", "")),
                store_name=str(body.get("store_name", "")),
                category=str(body.get("category", "")),
                original_price=float(body.get("original_price", 0.0)),
                discounted_price=float(body.get("discounted_price", 0.0)),
                hours_until_expiry=float(body.get("hours_until_expiry", 1.0)),
                deal_id=(int(body["deal_id"]) if body.get("deal_id") else None),
            )
            return HTTPStatus.OK, {
                "deal": _serialize_deal(deal),
                "summary": summary,
                "state": serialize_engine_state(engine),
            }

        if path == "/api/ticker/next":
            deal, wrapped = engine.step_urgent_ticker()
            return HTTPStatus.OK, {
                "deal": _serialize_deal(deal) if deal else None,
                "wrapped": wrapped,
                "state": serialize_engine_state(engine),
            }

        if path == "/api/history/visit":
            deal_id = int(body.get("deal_id", 0))
            found = engine.deal_bst.search(deal_id).found_deal
            if found is None:
                return HTTPStatus.NOT_FOUND, {"error": f"Active deal #{deal_id} not found"}
            updates, truncated = engine.inspect_deal(found)
            return HTTPStatus.OK, {
                "updates": updates,
                "truncated": truncated,
                "state": serialize_engine_state(engine),
            }

        if path == "/api/history/back":
            engine.navigate_history_back()
            return HTTPStatus.OK, {"state": serialize_engine_state(engine)}

        if path == "/api/history/forward":
            engine.navigate_history_forward()
            return HTTPStatus.OK, {"state": serialize_engine_state(engine)}

        if path == "/api/history/clear":
            engine.browsing_history.clear()
            return HTTPStatus.OK, {"state": serialize_engine_state(engine)}

        if path == "/api/bfs":
            origin_name = str(body.get("origin_name", ""))
            max_hops = int(body.get("max_hops", 3))
            include_category_bridges = bool(body.get("include_category_bridges", True))
            raw_cat = body.get("category_filter")
            cat_filter = None if (not raw_cat or raw_cat == "All Categories") else str(raw_cat)

            res = engine.discover_nearby_outlets(
                origin_name=origin_name,
                max_hops=max_hops,
                include_category_bridges=include_category_bridges,
                category_filter=cat_filter,
            )
            return HTTPStatus.OK, {
                "bfs": _serialize_bfs(res),
                "state": serialize_engine_state(engine),
            }

        if path == "/api/benchmarks":
            max_lookup_n = int(body.get("max_lookup_n", 1500))
            max_prune_n = int(body.get("max_prune_n", 1200))
            expired_ratio = float(body.get("expired_ratio", 0.30))

            lookup_sizes = (
                [25, 100, 500, 1000, max_lookup_n]
                if max_lookup_n >= 2000
                else [25, 100, 250, 500, max_lookup_n]
            )
            step = max(100, max_prune_n // 4)
            prune_sizes = [100, step, step * 2, step * 3, max_prune_n]

            lookup_pts = run_lookup_benchmarks(sizes=lookup_sizes, trials_per_size=20, seed=42)
            prune_pts = run_pruning_benchmarks(
                sizes=prune_sizes, expired_ratio=expired_ratio, seed=42
            )
            return HTTPStatus.OK, {
                "lookup": [
                    {
                        "n": p.dataset_size,
                        "linear_comps": p.linear_avg_comparisons,
                        "linear_us": p.linear_avg_us,
                        "binary_comps": p.binary_avg_comparisons,
                        "binary_us": p.binary_avg_us,
                        "binary_sort_comps": p.binary_with_sort_avg_comparisons,
                        "binary_sort_us": p.binary_with_sort_avg_us,
                        "bst_comps": p.bst_avg_comparisons,
                        "bst_us": p.bst_avg_us,
                    }
                    for p in lookup_pts
                ],
                "pruning": [
                    {
                        "n": p.dataset_size,
                        "expired_count": p.expired_count,
                        "sll_traversed": p.sll_nodes_traversed,
                        "sll_relinks": p.sll_pointer_relinks,
                        "sll_us": p.sll_elapsed_us,
                        "array_comparisons": p.array_comparisons,
                        "array_shifts": p.array_element_shifts,
                        "array_us": p.array_elapsed_us,
                    }
                    for p in prune_pts
                ],
            }

        if path == "/api/scan-location":
            lat = float(body["lat"])
            lon = float(body["lon"])
            radius_m = int(body.get("radius_m", 1500))
            walking_radius_m = float(body.get("walking_radius_m", engine.walking_radius_m))
            force_refresh = bool(body.get("force_refresh", False))
            summary = engine.scan_live_location(
                lat=lat,
                lon=lon,
                radius_m=radius_m,
                walking_radius_m=walking_radius_m,
                force_refresh=force_refresh,
            )
            return HTTPStatus.OK, {
                "summary": summary,
                "state": serialize_engine_state(engine),
            }

        if path == "/api/rebuild-graph":
            walking_radius_m = float(body.get("walking_radius_m", 450.0))
            walking_edges, category_edges = engine.rebuild_live_graph_radius(walking_radius_m)
            return HTTPStatus.OK, {
                "walking_edges": walking_edges,
                "category_edges": category_edges,
                "state": serialize_engine_state(engine),
            }

        if path == "/api/reset":
            engine.reset_to_seed()
            return HTTPStatus.OK, {"state": serialize_engine_state(engine)}

        return HTTPStatus.NOT_FOUND, {"error": f"Unknown API endpoint: {path}"}
    except ValueError as exc:
        return HTTPStatus.BAD_REQUEST, {"error": str(exc)}
    except Exception as exc:
        return HTTPStatus.INTERNAL_SERVER_ERROR, {"error": f"Server error: {exc}"}


class ExpiryRadarServer(ThreadingHTTPServer):
    """HTTP server holding a thread-safe live RadarEngine instance."""

    def __init__(self, server_address: tuple[str, int], engine: RadarEngine | None = None) -> None:
        self.engine: RadarEngine = engine if engine is not None else RadarEngine.create_seeded()
        self.engine_lock = threading.Lock()
        super().__init__(server_address, ExpiryRadarHandler)


class ExpiryRadarHandler(BaseHTTPRequestHandler):
    """Handles static web/ assets and /api/* JSON endpoints."""

    server: ExpiryRadarServer

    def log_message(self, format: str, *args: Any) -> None:
        return

    def _send_json(
        self,
        payload: dict[str, Any],
        status: int = HTTPStatus.OK,
        head_only: bool = False,
    ) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if not head_only:
            self.wfile.write(body)

    def _read_json_body(self) -> dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0:
            return {}
        raw = self.rfile.read(length).decode("utf-8")
        return json.loads(raw) if raw.strip() else {}

    def _serve_static(self, rel_path: str, head_only: bool = False) -> None:
        clean_rel = "index.html" if rel_path in ("", "/") else rel_path.lstrip("/")
        candidate = (WEB_DIR / clean_rel).resolve()
        try:
            candidate.relative_to(WEB_DIR.resolve())
        except ValueError:
            self.send_error(HTTPStatus.FORBIDDEN, "Forbidden path")
            return

        if not candidate.exists() or not candidate.is_file():
            self.send_error(HTTPStatus.NOT_FOUND, "File not found")
            return

        mime_type, _ = mimetypes.guess_type(str(candidate))
        if candidate.suffix == ".js":
            mime_type = "application/javascript; charset=utf-8"
        elif candidate.suffix == ".css":
            mime_type = "text/css; charset=utf-8"
        elif candidate.suffix == ".html":
            mime_type = "text/html; charset=utf-8"
        elif not mime_type:
            mime_type = "application/octet-stream"

        data = candidate.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", mime_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if not head_only:
            self.wfile.write(data)

    def do_HEAD(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path.startswith("/api/"):
            with self.server.engine_lock:
                status, payload = handle_api_get(
                    self.server.engine, parsed.path, parse_qs(parsed.query)
                )
            self._send_json(payload, status, head_only=True)
            return
        self._serve_static(parsed.path, head_only=True)

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path.startswith("/api/"):
            with self.server.engine_lock:
                status, payload = handle_api_get(
                    self.server.engine, parsed.path, parse_qs(parsed.query)
                )
            self._send_json(payload, status)
            return
        self._serve_static(parsed.path)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        try:
            body = self._read_json_body()
        except json.JSONDecodeError as exc:
            self._send_json({"error": f"Invalid JSON payload: {exc}"}, HTTPStatus.BAD_REQUEST)
            return

        with self.server.engine_lock:
            status, payload = handle_api_post(self.server.engine, parsed.path, body)
        self._send_json(payload, status)


def run_server(host: str = "127.0.0.1", port: int = 8000, open_browser: bool = True) -> None:
    """Start the ExpiryRadar web server."""
    httpd = ExpiryRadarServer((host, port))
    url = f"http://{host}:{port}"
    print(f"ExpiryRadar Web UI running at {url}")
    print("Press Ctrl+C to stop.")
    if open_browser:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down ExpiryRadar server...")
    finally:
        httpd.server_close()


if __name__ == "__main__":
    env_port = os.environ.get("PORT")
    is_cloud = bool(env_port or os.environ.get("RENDER"))
    default_host = os.environ.get("HOST", "0.0.0.0" if is_cloud else "127.0.0.1")
    default_port = int(env_port) if env_port else 8000

    parser = argparse.ArgumentParser(description="Run the ExpiryRadar web application.")
    parser.add_argument("--host", default=default_host)
    parser.add_argument("--port", type=int, default=default_port)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()
    run_server(
        host=args.host,
        port=args.port,
        open_browser=(not args.no_browser) and (not is_cloud),
    )
