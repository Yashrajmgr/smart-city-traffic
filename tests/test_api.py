"""
API tests using Flask's built-in test client (no browser or running server needed).

Run from the project folder:
    python -m unittest discover tests -v
"""

import os
import sys
import unittest
from unittest import mock

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_DIR)

import app as app_module  # noqa: E402


class ApiTestCase(unittest.TestCase):
    def setUp(self):
        self.client = app_module.app.test_client()

    def post(self, url, body):
        return self.client.post(url, json=body)


class PageAndDataTests(ApiTestCase):
    def test_index_page_loads(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Smart City Traffic Management System", response.data)

    def test_static_files_load(self):
        for url in ["/static/css/style.css", "/static/js/app.js"]:
            response = self.client.get(url)
            self.assertEqual(response.status_code, 200, url)
            response.close()

    def test_graph_endpoint(self):
        data = self.client.get("/api/graph").get_json()
        self.assertEqual(data["stats"]["intersection_count"], 10)
        self.assertEqual(data["stats"]["road_count"], 17)
        self.assertEqual(data["stats"]["total_road_length"], 68.5)
        self.assertEqual(data["stats"]["algorithm_count"], 5)

    def test_algorithms_endpoint(self):
        data = self.client.get("/api/algorithms").get_json()
        self.assertEqual(len(data["algorithms"]), 5)


class DijkstraApiTests(ApiTestCase):
    def test_valid_route(self):
        response = self.post("/api/dijkstra", {"source": "Central Square", "destination": "Airport"})
        data = response.get_json()
        self.assertEqual(response.status_code, 200)
        self.assertTrue(data["found"])
        self.assertEqual(data["path"], ["Central Square", "Hospital", "University", "Airport"])
        self.assertEqual(data["road_ids"], ["R10", "R12", "R15"])
        self.assertEqual(data["total_cost"], 11.2)
        self.assertEqual(data["total_distance"], 11.2)
        self.assertEqual(data["total_travel_time"], 31)

    def test_travel_time_metric(self):
        data = self.post("/api/dijkstra", {"source": "Central Square", "destination": "Airport",
                                           "metric": "travelTime"}).get_json()
        self.assertEqual(data["path"], ["Central Square", "City Mall", "Tech Park", "Airport"])
        self.assertEqual(data["total_cost"], 21)
        self.assertEqual(data["unit"], "min")

    def test_invalid_source(self):
        response = self.post("/api/dijkstra", {"source": "Mars", "destination": "Airport"})
        self.assertEqual(response.status_code, 400)
        self.assertIn("Invalid source", response.get_json()["error"])

    def test_invalid_destination(self):
        response = self.post("/api/dijkstra", {"source": "Central Square", "destination": "Moon"})
        self.assertEqual(response.status_code, 400)
        self.assertIn("Invalid destination", response.get_json()["error"])

    def test_missing_source(self):
        response = self.post("/api/dijkstra", {"destination": "Airport"})
        self.assertEqual(response.status_code, 400)
        self.assertIn("select a source", response.get_json()["error"])

    def test_same_source_and_destination(self):
        response = self.post("/api/dijkstra", {"source": "Market", "destination": "Market"})
        data = response.get_json()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(data["path"], ["Market"])
        self.assertEqual(data["total_cost"], 0)
        self.assertIn("same intersection", data["message"])

    def test_unreachable_destination(self):
        response = self.post("/api/dijkstra", {"source": "Central Square", "destination": "Airport",
                                               "closed_roads": ["R15", "R16"]})
        data = response.get_json()
        self.assertEqual(response.status_code, 200)
        self.assertFalse(data["found"])
        self.assertIn("No route exists", data["message"])
        airport_row = [row for row in data["distance_table"] if row["vertex"] == "Airport"][0]
        self.assertIsNone(airport_row["cost"])      # infinity is sent as null

    def test_malformed_json(self):
        response = self.client.post("/api/dijkstra", data="{not json", content_type="application/json")
        self.assertEqual(response.status_code, 400)
        self.assertIn("error", response.get_json())

    def test_json_that_is_not_an_object(self):
        self.assertEqual(self.post("/api/dijkstra", ["Central Square", "Airport"]).status_code, 400)

    def test_bad_metric_and_closed_roads(self):
        base = {"source": "Central Square", "destination": "Airport"}
        self.assertEqual(self.post("/api/dijkstra", dict(base, metric="speed")).status_code, 400)
        self.assertEqual(self.post("/api/dijkstra", dict(base, closed_roads="R1")).status_code, 400)
        self.assertEqual(self.post("/api/dijkstra", dict(base, closed_roads=["R99"])).status_code, 400)
        self.assertEqual(self.post("/api/dijkstra", dict(base, closed_roads=[{"id": "R1"}])).status_code, 400)
        self.assertEqual(self.post("/api/dijkstra", dict(base, source=["list"])).status_code, 400)


class TraversalApiTests(ApiTestCase):
    def test_bfs(self):
        data = self.post("/api/bfs", {"start": "Central Square"}).get_json()
        self.assertEqual(data["order"][:4], ["Central Square", "City Mall", "City Park", "Hospital"])
        self.assertEqual(data["visited_count"], 10)
        self.assertTrue(data["all_reachable"])
        self.assertIsNone(data["steps"][0]["road_id"])
        self.assertEqual(data["complexity"]["time"], "O(V + E)")

    def test_dfs(self):
        data = self.post("/api/dfs", {"start": "Central Square"}).get_json()
        self.assertEqual(data["order"][:4], ["Central Square", "City Mall", "City Park", "Railway Station"])
        self.assertEqual(len(data["trace"]), 19)       # 10 visits + 9 backtracks

    def test_invalid_start(self):
        response = self.post("/api/bfs", {"start": "Nowhere"})
        self.assertEqual(response.status_code, 400)
        self.assertIn("Invalid starting", response.get_json()["error"])

    def test_missing_body(self):
        response = self.client.post("/api/dfs")
        self.assertEqual(response.status_code, 400)


class GreedyApiTests(ApiTestCase):
    def test_default_units(self):
        data = self.client.get("/api/greedy").get_json()
        self.assertEqual(data["units_available"], 4)
        self.assertEqual(data["units_used"], 4)
        self.assertEqual(data["over_capacity_count"], 4)
        self.assertEqual(data["roads"][0]["road_id"], "R5")
        self.assertEqual(data["roads"][0]["score"], 1.3)
        self.assertEqual(data["roads"][0]["assigned_unit"], 1)
        self.assertIsNone(data["roads"][4]["assigned_unit"])

    def test_invalid_units(self):
        for units in ["abc", "-1", "18", "2.5", ""]:
            response = self.client.get("/api/greedy?units=" + units)
            self.assertEqual(response.status_code, 400, units)


class MstApiTests(ApiTestCase):
    def test_mst(self):
        data = self.client.get("/api/mst").get_json()
        self.assertEqual(data["start"], "Central Square")
        self.assertEqual(data["edge_count"], 9)
        self.assertEqual(data["expected_edge_count"], 9)
        self.assertTrue(data["is_connected"])
        self.assertEqual(data["total_cost"], 30.8)
        self.assertEqual(data["original_total_cost"], 68.5)
        self.assertEqual(data["saving"], 37.7)
        self.assertEqual(data["saving_percent"], 55.04)

    def test_other_start_gives_same_cost(self):
        data = self.client.get("/api/mst?start=Airport").get_json()
        self.assertEqual(data["total_cost"], 30.8)

    def test_invalid_start(self):
        self.assertEqual(self.client.get("/api/mst?start=Atlantis").status_code, 400)


class ErrorHandlingTests(ApiTestCase):
    def test_unknown_endpoint_returns_json_404(self):
        response = self.client.get("/api/unknown")
        self.assertEqual(response.status_code, 404)
        self.assertIn("error", response.get_json())

    def test_wrong_method_returns_json_405(self):
        response = self.client.get("/api/dijkstra")
        self.assertEqual(response.status_code, 405)
        self.assertIn("error", response.get_json())

    def test_missing_city_data_returns_503(self):
        with mock.patch.object(app_module, "CITY_DATA", None), \
                mock.patch.object(app_module, "CITY_GRAPH", None), \
                mock.patch.object(app_module, "CITY_DATA_ERROR", "City data file was not found"):
            self.assertEqual(self.client.get("/api/graph").status_code, 503)
            self.assertEqual(self.post("/api/bfs", {"start": "Central Square"}).status_code, 503)
            self.assertEqual(self.post("/api/dfs", {"start": "Central Square"}).status_code, 503)
            self.assertEqual(self.post("/api/dijkstra", {"source": "A", "destination": "B"}).status_code, 503)
            self.assertEqual(self.client.get("/api/greedy").status_code, 503)
            response = self.client.get("/api/mst")
            self.assertEqual(response.status_code, 503)
            self.assertIn("not available", response.get_json()["error"])

    def test_unexpected_error_hides_stack_trace(self):
        with mock.patch.object(app_module, "bfs", side_effect=RuntimeError("secret internal detail")):
            with self.assertLogs(app_module.app.logger, level="ERROR"):
                response = self.post("/api/bfs", {"start": "Central Square"})
        self.assertEqual(response.status_code, 500)
        body = response.get_data(as_text=True)
        self.assertNotIn("Traceback", body)
        self.assertNotIn("secret internal detail", body)
        self.assertIn("Something went wrong", response.get_json()["error"])


if __name__ == "__main__":
    unittest.main()
