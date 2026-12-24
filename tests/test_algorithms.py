"""
Unit tests for the graph loader and the five DAA algorithms.

Run from the project folder:
    python -m unittest discover tests -v

Besides checking expected outputs, some tests compare the algorithms with
simple independent methods (brute-force path search, Kruskal's algorithm).
"""

import importlib
import json
import os
import sys
import tempfile
import unittest

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_DIR)

from algorithms import ALGORITHM_INFO, bfs, congestion_score, dfs, dijkstra, greedy_traffic_management, prim  # noqa: E402
from city_graph import CityDataError, build_adjacency_list, find_edge, load_city_data  # noqa: E402

DATA_FILE = os.path.join(PROJECT_DIR, "data", "city_data.json")


def load_graph():
    data = load_city_data(DATA_FILE)
    return data, build_adjacency_list(data["intersections"], data["roads"])


def brute_force_costs(graph, source, weight_key):
    """Try every simple path from source; return the cheapest cost to each vertex."""
    best = {source: 0}

    def explore(vertex, cost, on_path):
        for edge in graph[vertex]:
            neighbor = edge["neighbor"]
            if neighbor in on_path:
                continue
            new_cost = cost + edge[weight_key]
            if neighbor not in best or new_cost < best[neighbor] - 1e-9:
                best[neighbor] = new_cost
            on_path.add(neighbor)
            explore(neighbor, new_cost, on_path)
            on_path.remove(neighbor)

    explore(source, 0, {source})
    return best


def kruskal(data):
    """Independent MST (Kruskal + union-find) used only to check Prim's answer."""
    parent = {}
    for intersection in data["intersections"]:
        parent[intersection["name"]] = intersection["name"]

    def find(vertex):
        while parent[vertex] != vertex:
            vertex = parent[vertex]
        return vertex

    chosen = set()
    total = 0
    for road in sorted(data["roads"], key=lambda r: r["distance"]):
        root_a = find(road["source"])
        root_b = find(road["destination"])
        if root_a != root_b:
            parent[root_a] = root_b
            chosen.add(road["id"])
            total += road["distance"]
    return chosen, total


SMALL_DISCONNECTED_INTERSECTIONS = [
    {"name": "A", "x": 0, "y": 0}, {"name": "B", "x": 1, "y": 0},
    {"name": "C", "x": 2, "y": 0}, {"name": "D", "x": 3, "y": 0},
]
SMALL_DISCONNECTED_ROADS = [
    {"id": "X1", "source": "A", "destination": "B", "distance": 2, "travelTime": 4, "trafficLevel": 10, "capacity": 20},
    {"id": "X2", "source": "C", "destination": "D", "distance": 1, "travelTime": 2, "trafficLevel": 10, "capacity": 20},
]


class CityDataTests(unittest.TestCase):
    """Test 10: valid graph loading (plus invalid data files)."""

    def test_valid_graph_loading(self):
        data, graph = load_graph()
        self.assertEqual(len(data["intersections"]), 10)
        self.assertEqual(len(data["roads"]), 17)
        self.assertEqual(len(graph), 10)
        # Undirected graph: the sum of degrees is 2E.
        self.assertEqual(sum(len(edges) for edges in graph.values()), 34)
        for vertex, edges in graph.items():
            names = [edge["neighbor"] for edge in edges]
            self.assertEqual(names, sorted(names), "neighbours must be sorted for " + vertex)
            for edge in edges:
                self.assertIsNotNone(find_edge(graph, edge["neighbor"], vertex), "edge must exist in both directions")

    def test_missing_file_raises_friendly_error(self):
        with self.assertRaises(CityDataError):
            load_city_data(os.path.join(PROJECT_DIR, "data", "does_not_exist.json"))

    def write_temp_json(self, text):
        handle = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8")
        handle.write(text)
        handle.close()
        self.addCleanup(os.remove, handle.name)
        return handle.name

    def test_invalid_json_raises(self):
        with self.assertRaises(CityDataError):
            load_city_data(self.write_temp_json("{ this is not json"))

    def test_road_to_unknown_intersection_raises(self):
        data = {"intersections": [{"name": "A", "x": 0, "y": 0}],
                "roads": [{"id": "R1", "source": "A", "destination": "Z", "distance": 1,
                           "travelTime": 1, "trafficLevel": 1, "capacity": 1}]}
        with self.assertRaises(CityDataError):
            load_city_data(self.write_temp_json(json.dumps(data)))

    def test_negative_distance_raises(self):
        data = {"intersections": SMALL_DISCONNECTED_INTERSECTIONS,
                "roads": [dict(SMALL_DISCONNECTED_ROADS[0], distance=-5)]}
        with self.assertRaises(CityDataError):
            load_city_data(self.write_temp_json(json.dumps(data)))


class BfsTests(unittest.TestCase):
    """Test 6: BFS traversal."""

    def test_bfs_order_from_central_square(self):
        _, graph = load_graph()
        result = bfs(graph, "Central Square")
        self.assertEqual(result["order"], [
            "Central Square", "City Mall", "City Park", "Hospital", "Market",
            "Railway Station", "University", "Tech Park", "Bus Stand", "Airport",
        ])
        self.assertEqual(result["level"]["Central Square"], 0)
        self.assertEqual(result["level"]["University"], 1)
        self.assertEqual(result["level"]["Airport"], 2)

    def test_bfs_visits_each_vertex_once_and_levels_are_valid(self):
        _, graph = load_graph()
        for start in graph:
            result = bfs(graph, start)
            self.assertEqual(sorted(result["order"]), sorted(graph.keys()))
            # Levels are non-decreasing in BFS order.
            levels = [result["level"][v] for v in result["order"]]
            self.assertEqual(levels, sorted(levels))
            # Neighbouring vertices differ by at most one level.
            for vertex, edges in graph.items():
                for edge in edges:
                    self.assertLessEqual(abs(result["level"][vertex] - result["level"][edge["neighbor"]]), 1)

    def test_bfs_invalid_start(self):
        _, graph = load_graph()
        with self.assertRaises(ValueError):
            bfs(graph, "Mars")


class DfsTests(unittest.TestCase):
    """Test 7: DFS traversal."""

    def test_dfs_order_from_central_square(self):
        _, graph = load_graph()
        result = dfs(graph, "Central Square")
        self.assertEqual(result["order"], [
            "Central Square", "City Mall", "City Park", "Railway Station", "Market",
            "Bus Stand", "Hospital", "University", "Airport", "Tech Park",
        ])

    def test_dfs_tree_and_trace_are_consistent(self):
        _, graph = load_graph()
        for start in graph:
            result = dfs(graph, start)
            self.assertEqual(sorted(result["order"]), sorted(graph.keys()))
            for vertex, parent in result["parent"].items():
                if parent is not None:
                    self.assertIsNotNone(find_edge(graph, parent, vertex))
                    self.assertEqual(result["depth"][vertex], result["depth"][parent] + 1)
            visits = [e for e in result["trace"] if e["action"] == "visit"]
            backtracks = [e for e in result["trace"] if e["action"] == "backtrack"]
            self.assertEqual(len(visits), len(graph))
            self.assertEqual(len(backtracks), len(graph) - 1)

    def test_dfs_on_disconnected_graph_stays_in_component(self):
        graph = build_adjacency_list(SMALL_DISCONNECTED_INTERSECTIONS, SMALL_DISCONNECTED_ROADS)
        self.assertEqual(dfs(graph, "A")["order"], ["A", "B"])
        self.assertEqual(bfs(graph, "C")["order"], ["C", "D"])


class DijkstraTests(unittest.TestCase):
    """Tests 1-5: valid route, invalid source/destination, same vertex, unreachable."""

    def test_valid_route_by_distance(self):
        _, graph = load_graph()
        result = dijkstra(graph, "Central Square", "Airport", "distance")
        self.assertTrue(result["reachable"])
        self.assertEqual(result["path"], ["Central Square", "Hospital", "University", "Airport"])
        self.assertAlmostEqual(result["total_cost"], 11.2)

    def test_valid_route_by_travel_time(self):
        _, graph = load_graph()
        result = dijkstra(graph, "Central Square", "Airport", "travelTime")
        self.assertEqual(result["path"], ["Central Square", "City Mall", "Tech Park", "Airport"])
        self.assertEqual(result["total_cost"], 21)

    def test_matches_brute_force_for_all_pairs(self):
        _, graph = load_graph()
        for weight_key in ["distance", "travelTime"]:
            for source in graph:
                expected = brute_force_costs(graph, source, weight_key)
                for destination in graph:
                    result = dijkstra(graph, source, destination, weight_key)
                    self.assertAlmostEqual(result["total_cost"], expected[destination])
                    # The returned path really costs total_cost.
                    path = result["path"]
                    self.assertEqual(path[0], source)
                    self.assertEqual(path[-1], destination)
                    path_cost = sum(find_edge(graph, path[i], path[i + 1])[weight_key] for i in range(len(path) - 1))
                    self.assertAlmostEqual(path_cost, result["total_cost"])

    def test_invalid_source(self):
        _, graph = load_graph()
        with self.assertRaises(ValueError):
            dijkstra(graph, "Mars", "Airport")

    def test_invalid_destination(self):
        _, graph = load_graph()
        with self.assertRaises(ValueError):
            dijkstra(graph, "Central Square", "Moon")

    def test_same_source_and_destination(self):
        _, graph = load_graph()
        result = dijkstra(graph, "Market", "Market")
        self.assertTrue(result["reachable"])
        self.assertEqual(result["path"], ["Market"])
        self.assertEqual(result["total_cost"], 0)

    def test_unreachable_destination_in_disconnected_graph(self):
        graph = build_adjacency_list(SMALL_DISCONNECTED_INTERSECTIONS, SMALL_DISCONNECTED_ROADS)
        result = dijkstra(graph, "A", "D")
        self.assertFalse(result["reachable"])
        self.assertEqual(result["path"], [])
        self.assertEqual(result["total_cost"], float("inf"))

    def test_unreachable_when_all_airport_roads_closed(self):
        data, _ = load_graph()
        graph = build_adjacency_list(data["intersections"], data["roads"], ["R15", "R16"])
        self.assertFalse(dijkstra(graph, "Central Square", "Airport")["reachable"])

    def test_reroutes_around_closed_road(self):
        data, _ = load_graph()
        graph = build_adjacency_list(data["intersections"], data["roads"], ["R10"])
        result = dijkstra(graph, "Central Square", "Airport")
        self.assertEqual(result["path"], ["Central Square", "City Mall", "Tech Park", "Airport"])
        self.assertAlmostEqual(result["total_cost"], 11.3)


class PrimTests(unittest.TestCase):
    """Test 8: Prim's MST."""

    EXPECTED_EDGES = {"R2", "R5", "R6", "R7", "R9", "R10", "R12", "R13", "R16"}

    def test_mst_edges_and_cost(self):
        _, graph = load_graph()
        result = prim(graph, "Central Square")
        self.assertTrue(result["is_connected"])
        self.assertEqual(len(result["edges"]), len(graph) - 1)     # V - 1 edges
        self.assertEqual({e["road_id"] for e in result["edges"]}, self.EXPECTED_EDGES)
        self.assertAlmostEqual(result["total_cost"], 30.8)
        self.assertAlmostEqual(result["total_cost"], sum(e["weight"] for e in result["edges"]))

    def test_mst_matches_kruskal_from_every_start(self):
        data, graph = load_graph()
        kruskal_edges, kruskal_cost = kruskal(data)
        for start in graph:
            result = prim(graph, start)
            self.assertEqual({e["road_id"] for e in result["edges"]}, kruskal_edges)
            self.assertAlmostEqual(result["total_cost"], kruskal_cost)

    def test_mst_has_no_cycle_and_spans_all_vertices(self):
        data, graph = load_graph()
        result = prim(graph, "Airport")
        tree_ids = {e["road_id"] for e in result["edges"]}
        closed = [road["id"] for road in data["roads"] if road["id"] not in tree_ids]
        tree_graph = build_adjacency_list(data["intersections"], data["roads"], closed)
        # A connected graph with V vertices and V - 1 edges is a tree (no cycle).
        self.assertEqual(len(bfs(tree_graph, "Airport")["order"]), len(graph))

    def test_disconnected_graph(self):
        graph = build_adjacency_list(SMALL_DISCONNECTED_INTERSECTIONS, SMALL_DISCONNECTED_ROADS)
        result = prim(graph, "A")
        self.assertFalse(result["is_connected"])
        self.assertEqual(len(result["edges"]), 1)

    def test_invalid_start(self):
        _, graph = load_graph()
        with self.assertRaises(ValueError):
            prim(graph, "Nowhere")

    def test_mst_is_not_shortest_path(self):
        """Using only MST roads, Market -> Central Square is 9.9 km; the shortest route is 3.8 km."""
        data, graph = load_graph()
        tree_ids = {e["road_id"] for e in prim(graph, "Central Square")["edges"]}
        closed = [road["id"] for road in data["roads"] if road["id"] not in tree_ids]
        tree_graph = build_adjacency_list(data["intersections"], data["roads"], closed)
        tree_route = dijkstra(tree_graph, "Market", "Central Square")
        self.assertEqual(tree_route["path"], ["Market", "Bus Stand", "Hospital", "Central Square"])
        self.assertAlmostEqual(tree_route["total_cost"], 9.9)
        self.assertAlmostEqual(dijkstra(graph, "Market", "Central Square")["total_cost"], 3.8)


class GreedyTests(unittest.TestCase):
    """Test 9: greedy traffic prioritisation."""

    EXPECTED_ORDER = ["R5", "R10", "R4", "R2", "R3", "R12", "R9", "R14", "R11",
                      "R6", "R15", "R1", "R16", "R7", "R17", "R8", "R13"]

    def test_selection_order_is_highest_score_first(self):
        data, _ = load_graph()
        result = greedy_traffic_management(data["roads"], 4)
        order = [item["road_id"] for item in result["selection_order"]]
        self.assertEqual(order, self.EXPECTED_ORDER)
        scores = [item["score"] for item in result["selection_order"]]
        self.assertEqual(scores, sorted(scores, reverse=True))
        self.assertAlmostEqual(scores[0], 1.3)

    def test_units_go_to_first_roads_only(self):
        data, _ = load_graph()
        result = greedy_traffic_management(data["roads"], 4)
        units = [item["assigned_unit"] for item in result["selection_order"]]
        self.assertEqual(units[:4], [1, 2, 3, 4])
        self.assertTrue(all(unit is None for unit in units[4:]))
        self.assertEqual(result["units_used"], 4)
        self.assertEqual(result["units_left"], 0)

    def test_zero_and_extra_units(self):
        data, _ = load_graph()
        none_given = greedy_traffic_management(data["roads"], 0)
        self.assertTrue(all(item["assigned_unit"] is None for item in none_given["selection_order"]))
        extra = greedy_traffic_management(data["roads"], 20)
        self.assertEqual(extra["units_used"], 17)
        self.assertEqual(extra["units_left"], 3)

    def test_invalid_units(self):
        data, _ = load_graph()
        with self.assertRaises(ValueError):
            greedy_traffic_management(data["roads"], -1)

    def test_score_formula(self):
        self.assertAlmostEqual(congestion_score({"trafficLevel": 1300, "capacity": 1000}), 1.3)


class ComplexityConsistencyTests(unittest.TestCase):
    """The UI information must use the same complexity strings as the code comments."""

    def test_info_matches_module_constants_and_docstrings(self):
        self.assertEqual([info["key"] for info in ALGORITHM_INFO], ["bfs", "dfs", "dijkstra", "prim", "greedy"])
        for info in ALGORITHM_INFO:
            module = importlib.import_module("algorithms." + info["key"])
            self.assertEqual(info["time"], module.TIME_COMPLEXITY)
            self.assertEqual(info["space"], module.SPACE_COMPLEXITY)
            self.assertIn("Time complexity  : " + module.TIME_COMPLEXITY, module.__doc__)
            self.assertIn("Space complexity : " + module.SPACE_COMPLEXITY, module.__doc__)


if __name__ == "__main__":
    unittest.main()
