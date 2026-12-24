"""
app.py
------
Flask web server for the Smart City Traffic Management System.

Run:
    pip install -r requirements.txt
    python app.py
Then open http://127.0.0.1:5000 in a browser.

API endpoints (all return JSON):
    GET  /api/graph        city intersections, roads and statistics
    GET  /api/algorithms   algorithm descriptions and complexities
    POST /api/bfs          {"start": "Central Square"}
    POST /api/dfs          {"start": "Central Square"}
    POST /api/dijkstra     {"source": ..., "destination": ..., "metric": "distance" | "travelTime",
                            "closed_roads": ["R10", ...] (optional)}
    GET  /api/greedy?units=4
    GET  /api/mst?start=Central Square
"""

import os

from flask import Flask, jsonify, render_template, request
from werkzeug.exceptions import HTTPException

from algorithms import ALGORITHM_INFO, bfs, dfs, dijkstra, greedy_traffic_management, prim
from city_graph import CityDataError, build_adjacency_list, find_edge, load_city_data

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "data", "city_data.json")

# Weights that Dijkstra can minimise, with labels for the UI.
METRICS = {
    "distance": {"label": "Distance", "unit": "km"},
    "travelTime": {"label": "Travel time", "unit": "min"},
}
DEFAULT_TRAFFIC_UNITS = 4

app = Flask(__name__)


# ----------------------------------------------------------------------------
# Load the city graph once when the server starts
# ----------------------------------------------------------------------------
def load_city(file_path):
    """Return (city_data, adjacency_list, error_message)."""
    try:
        data = load_city_data(file_path)
    except CityDataError as error:
        return None, None, str(error)
    graph = build_adjacency_list(data["intersections"], data["roads"])
    return data, graph, None


CITY_DATA, CITY_GRAPH, CITY_DATA_ERROR = load_city(DATA_FILE)


# ----------------------------------------------------------------------------
# Small helper functions
# ----------------------------------------------------------------------------
def error_response(message, status_code):
    return jsonify({"error": message}), status_code


def city_unavailable():
    """Response used when data/city_data.json could not be loaded."""
    return error_response(
        "City road network data is not available, so the algorithms cannot run. "
        "Please check data/city_data.json. (" + str(CITY_DATA_ERROR) + ")",
        503,
    )


def read_json_body():
    """Return the JSON request body as a dict, or None if it is missing/malformed."""
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return None
    return body


def check_intersection(value, label):
    """Return an error message if 'value' is not a valid intersection name, else None."""
    if value is None or (isinstance(value, str) and value.strip() == ""):
        return "Please select a " + label + " intersection."
    if not isinstance(value, str) or value not in CITY_GRAPH:
        return "Invalid " + label + " intersection: '" + str(value) + "' is not in this city."
    return None


def round_number(value):
    """Round weights for display (avoids values like 11.200000000000001)."""
    return round(value, 2)


def total_road_length():
    total = 0
    for road in CITY_DATA["roads"]:
        total = total + road["distance"]
    return round_number(total)


def complexity_of(key):
    for info in ALGORITHM_INFO:
        if info["key"] == key:
            return {"time": info["time"], "space": info["space"]}
    return {"time": "", "space": ""}


def traversal_steps(order, parent, level):
    """Rows for the traversal table: step, vertex, where it was reached from, level/depth."""
    steps = []
    for index, vertex in enumerate(order):
        road_id = None
        if parent[vertex] is not None:
            road_id = find_edge(CITY_GRAPH, parent[vertex], vertex)["road_id"]
        steps.append({
            "step": index + 1,
            "vertex": vertex,
            "parent": parent[vertex],
            "level": level[vertex],
            "road_id": road_id,
        })
    return steps


# ----------------------------------------------------------------------------
# Pages
# ----------------------------------------------------------------------------
@app.route("/")
def index():
    return render_template("index.html")


# ----------------------------------------------------------------------------
# API: graph data and algorithm information
# ----------------------------------------------------------------------------
@app.route("/api/graph", methods=["GET"])
def api_graph():
    if CITY_DATA is None:
        return city_unavailable()

    return jsonify({
        "city": CITY_DATA.get("city", "Sample City"),
        "units": CITY_DATA.get("units", {}),
        "intersections": CITY_DATA["intersections"],
        "roads": CITY_DATA["roads"],
        "stats": {
            "intersection_count": len(CITY_DATA["intersections"]),
            "road_count": len(CITY_DATA["roads"]),
            "total_road_length": total_road_length(),
            "algorithm_count": len(ALGORITHM_INFO),
        },
    })


@app.route("/api/algorithms", methods=["GET"])
def api_algorithms():
    return jsonify({"algorithms": ALGORITHM_INFO})


# ----------------------------------------------------------------------------
# API: BFS and DFS
# ----------------------------------------------------------------------------
@app.route("/api/bfs", methods=["POST"])
def api_bfs():
    return run_traversal("bfs")


@app.route("/api/dfs", methods=["POST"])
def api_dfs():
    return run_traversal("dfs")


def run_traversal(algorithm):
    if CITY_DATA is None:
        return city_unavailable()

    body = read_json_body()
    if body is None:
        return error_response("Request body must be a JSON object, e.g. {\"start\": \"Central Square\"}.", 400)

    start = body.get("start")
    problem = check_intersection(start, "starting")
    if problem:
        return error_response(problem, 400)

    if algorithm == "bfs":
        result = bfs(CITY_GRAPH, start)
        levels = result["level"]
        name = "Breadth-First Search (BFS)"
        trace = []
    else:
        result = dfs(CITY_GRAPH, start)
        levels = result["depth"]
        name = "Depth-First Search (DFS)"
        trace = result["trace"]

    order = result["order"]
    return jsonify({
        "algorithm": name,
        "key": algorithm,
        "start": start,
        "order": order,
        "visited_count": len(order),
        "total_intersections": len(CITY_GRAPH),
        "all_reachable": len(order) == len(CITY_GRAPH),
        "steps": traversal_steps(order, result["parent"], levels),
        "trace": trace,
        "complexity": complexity_of(algorithm),
    })


# ----------------------------------------------------------------------------
# API: Dijkstra shortest path
# ----------------------------------------------------------------------------
@app.route("/api/dijkstra", methods=["POST"])
def api_dijkstra():
    if CITY_DATA is None:
        return city_unavailable()

    body = read_json_body()
    if body is None:
        return error_response("Request body must be a JSON object with 'source' and 'destination'.", 400)

    source = body.get("source")
    destination = body.get("destination")
    metric = body.get("metric", "distance")
    closed_roads = body.get("closed_roads", [])

    problem = check_intersection(source, "source")
    if problem is None:
        problem = check_intersection(destination, "destination")
    if problem:
        return error_response(problem, 400)

    if metric not in METRICS:
        return error_response("Invalid metric. Use 'distance' or 'travelTime'.", 400)

    if not isinstance(closed_roads, list):
        return error_response("'closed_roads' must be a list of road ids.", 400)
    valid_road_ids = set()
    for road in CITY_DATA["roads"]:
        valid_road_ids.add(road["id"])
    for road_id in closed_roads:
        if not isinstance(road_id, str) or road_id not in valid_road_ids:
            return error_response("Unknown road id in closed_roads: '" + str(road_id) + "'.", 400)

    # Use the full graph, or rebuild it without the closed roads.
    graph = CITY_GRAPH
    if len(closed_roads) > 0:
        graph = build_adjacency_list(CITY_DATA["intersections"], CITY_DATA["roads"], closed_roads)

    result = dijkstra(graph, source, destination, metric)

    # Distance table for the UI (infinity is not valid JSON, so send null).
    distance_table = []
    for vertex in graph:
        cost = result["distance"][vertex]
        distance_table.append({
            "vertex": vertex,
            "cost": None if cost == float("inf") else round_number(cost),
            "previous": result["previous"][vertex],
        })

    finalized_order = []
    for vertex, cost in result["finalized_order"]:
        finalized_order.append({"vertex": vertex, "cost": round_number(cost)})

    response = {
        "algorithm": "Dijkstra's Algorithm (priority queue using heapq)",
        "source": source,
        "destination": destination,
        "metric": metric,
        "metric_label": METRICS[metric]["label"],
        "unit": METRICS[metric]["unit"],
        "closed_roads": closed_roads,
        "distance_table": distance_table,
        "finalized_order": finalized_order,
        "complexity": complexity_of("dijkstra"),
    }

    if not result["reachable"]:
        response["found"] = False
        response["message"] = (
            "No route exists from " + source + " to " + destination +
            ". The destination is unreachable with the current road closures."
        )
        return jsonify(response)

    # Build the step-by-step legs of the route.
    path = result["path"]
    legs = []
    total_distance = 0
    total_time = 0
    for i in range(len(path) - 1):
        edge = find_edge(graph, path[i], path[i + 1])
        legs.append({
            "from": path[i],
            "to": path[i + 1],
            "road_id": edge["road_id"],
            "distance": edge["distance"],
            "travelTime": edge["travelTime"],
        })
        total_distance = total_distance + edge["distance"]
        total_time = total_time + edge["travelTime"]

    response["found"] = True
    response["path"] = path
    response["legs"] = legs
    response["road_ids"] = [leg["road_id"] for leg in legs]
    response["total_cost"] = round_number(result["total_cost"])
    response["total_distance"] = round_number(total_distance)
    response["total_travel_time"] = round_number(total_time)
    if source == destination:
        response["message"] = "Source and destination are the same intersection, so the route cost is 0."
    return jsonify(response)


# ----------------------------------------------------------------------------
# API: Greedy traffic management
# ----------------------------------------------------------------------------
@app.route("/api/greedy", methods=["GET"])
def api_greedy():
    if CITY_DATA is None:
        return city_unavailable()

    road_count = len(CITY_DATA["roads"])
    units_text = request.args.get("units", str(DEFAULT_TRAFFIC_UNITS)).strip()
    limit_message = "Traffic-control units must be a whole number from 0 to " + str(road_count) + "."
    try:
        units = int(units_text)
    except ValueError:
        return error_response(limit_message, 400)
    if units < 0 or units > road_count:
        return error_response(limit_message, 400)

    result = greedy_traffic_management(CITY_DATA["roads"], units)

    roads = []
    over_capacity = 0
    for step, item in enumerate(result["selection_order"], start=1):
        row = dict(item)
        row["step"] = step
        row["score"] = round_number(item["score"])
        roads.append(row)
        if item["score"] > 1.0:
            over_capacity = over_capacity + 1

    return jsonify({
        "algorithm": "Greedy Traffic Management",
        "formula": "congestion score = traffic level / capacity",
        "units_available": units,
        "units_used": result["units_used"],
        "units_left": result["units_left"],
        "over_capacity_count": over_capacity,
        "roads": roads,
        "complexity": complexity_of("greedy"),
    })


# ----------------------------------------------------------------------------
# API: Prim's MST and theoretical network optimisation
# ----------------------------------------------------------------------------
@app.route("/api/mst", methods=["GET"])
def api_mst():
    if CITY_DATA is None:
        return city_unavailable()

    start = request.args.get("start", CITY_DATA["intersections"][0]["name"])
    problem = check_intersection(start, "starting")
    if problem:
        return error_response(problem, 400)

    result = prim(CITY_GRAPH, start, "distance")

    edges = []
    for step, edge in enumerate(result["edges"], start=1):
        edges.append({
            "step": step,
            "road_id": edge["road_id"],
            "from": edge["from"],
            "to": edge["to"],
            "weight": edge["weight"],
        })

    original_cost = total_road_length()
    mst_cost = round_number(result["total_cost"])
    saving = round_number(original_cost - mst_cost)
    saving_percent = round_number(saving / original_cost * 100)

    response = {
        "algorithm": "Prim's Algorithm (priority queue using heapq)",
        "start": start,
        "edges": edges,
        "road_ids": [edge["road_id"] for edge in edges],
        "total_cost": mst_cost,
        "edge_count": len(edges),
        "vertex_count": len(CITY_GRAPH),
        "expected_edge_count": len(CITY_GRAPH) - 1,
        "is_connected": result["is_connected"],
        "original_total_cost": original_cost,
        "saving": saving,
        "saving_percent": saving_percent,
        "unit": "km",
        "complexity": complexity_of("prim"),
    }
    if not result["is_connected"]:
        response["message"] = (
            "The road network is disconnected, so no spanning tree can include every intersection. "
            "Only the part reachable from " + start + " is shown."
        )
    return jsonify(response)


# ----------------------------------------------------------------------------
# Error handlers: always reply with friendly JSON, never a stack trace
# ----------------------------------------------------------------------------
@app.errorhandler(404)
def not_found(error):
    return error_response("The requested page or API endpoint does not exist.", 404)


@app.errorhandler(405)
def method_not_allowed(error):
    return error_response("This HTTP method is not allowed for this endpoint.", 405)


@app.errorhandler(Exception)
def unexpected_error(error):
    if isinstance(error, HTTPException):
        return error_response(error.description, error.code)
    # Log the details in the terminal for the developer, show a simple message to the user.
    app.logger.exception("Unexpected server error")
    return error_response("Something went wrong on the server. Please try again.", 500)


if __name__ == "__main__":
    if CITY_DATA_ERROR:
        print("WARNING: " + CITY_DATA_ERROR)
    print("Smart City Traffic Management System running at http://127.0.0.1:5000")
    app.run(host="127.0.0.1", port=5000, debug=False)
