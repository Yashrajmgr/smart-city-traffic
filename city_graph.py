"""
city_graph.py
-------------
Loads the city road network from data/city_data.json, checks that the data
is valid, and converts it into an ADJACENCY LIST.

The same adjacency list is used by BFS, DFS, Dijkstra and Prim.

Graph model
    Intersection  ->  Vertex
    Road          ->  Edge (undirected, i.e. two-way road)
    Distance/time ->  Edge weight

Adjacency list format:
    {
        "Central Square": [
            {"neighbor": "City Mall", "road_id": "R9", "distance": 3.3, "travelTime": 8},
            ...
        ],
        ...
    }
"""

import json
import os


class CityDataError(Exception):
    """Raised when the city data file is missing or contains invalid data."""


ROAD_FIELDS = ["id", "source", "destination", "distance", "travelTime", "trafficLevel", "capacity"]


def is_number(value):
    """True for int/float values (bool is excluded, because True == 1 in Python)."""
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def load_city_data(file_path):
    """Read the JSON file, validate it and return the data as a dictionary."""
    if not os.path.exists(file_path):
        raise CityDataError("City data file was not found: " + file_path)

    try:
        with open(file_path, "r", encoding="utf-8") as data_file:
            data = json.load(data_file)
    except (OSError, ValueError):
        raise CityDataError("City data file could not be read or is not valid JSON.")

    validate_city_data(data)
    return data


def validate_city_data(data):
    """Raise CityDataError with a clear message if anything in the data is wrong."""
    if not isinstance(data, dict):
        raise CityDataError("City data must be a JSON object.")

    intersections = data.get("intersections")
    roads = data.get("roads")
    if not isinstance(intersections, list) or len(intersections) == 0:
        raise CityDataError("City data must contain a non-empty 'intersections' list.")
    if not isinstance(roads, list):
        raise CityDataError("City data must contain a 'roads' list.")

    # ---- Intersections (vertices) ----
    names = set()
    for intersection in intersections:
        if not isinstance(intersection, dict):
            raise CityDataError("Every intersection must be a JSON object.")
        name = intersection.get("name")
        if not isinstance(name, str) or name.strip() == "":
            raise CityDataError("Every intersection needs a non-empty 'name'.")
        if name in names:
            raise CityDataError("Duplicate intersection name: " + name)
        if not is_number(intersection.get("x")) or not is_number(intersection.get("y")):
            raise CityDataError("Intersection '" + name + "' needs numeric 'x' and 'y' positions.")
        # Optional drawing hint for the SVG graph (where to put the name label).
        if intersection.get("labelPosition", "above") not in ["above", "below", "left", "right"]:
            raise CityDataError("Intersection '" + name + "' has an invalid labelPosition.")
        names.add(name)

    # ---- Roads (edges) ----
    road_ids = set()
    connected_pairs = set()
    for road in roads:
        if not isinstance(road, dict):
            raise CityDataError("Every road must be a JSON object.")
        for field in ROAD_FIELDS:
            if field not in road:
                raise CityDataError("A road is missing the field '" + field + "'.")

        road_id = road["id"]
        if not isinstance(road_id, str) or road_id in road_ids:
            raise CityDataError("Road ids must be unique strings (problem with: " + str(road_id) + ").")
        road_ids.add(road_id)

        if road["source"] not in names or road["destination"] not in names:
            raise CityDataError("Road " + road_id + " connects an unknown intersection.")
        if road["source"] == road["destination"]:
            raise CityDataError("Road " + road_id + " cannot start and end at the same intersection.")

        pair = tuple(sorted([road["source"], road["destination"]]))
        if pair in connected_pairs:
            raise CityDataError("Road " + road_id + " duplicates another road between the same intersections.")
        connected_pairs.add(pair)

        # Dijkstra and Prim need positive weights; greedy divides by capacity.
        if not is_number(road["distance"]) or road["distance"] <= 0:
            raise CityDataError("Road " + road_id + " must have a positive distance.")
        if not is_number(road["travelTime"]) or road["travelTime"] <= 0:
            raise CityDataError("Road " + road_id + " must have a positive travelTime.")
        if not is_number(road["trafficLevel"]) or road["trafficLevel"] < 0:
            raise CityDataError("Road " + road_id + " must have a trafficLevel of 0 or more.")
        if not is_number(road["capacity"]) or road["capacity"] <= 0:
            raise CityDataError("Road " + road_id + " must have a positive capacity.")


def build_adjacency_list(intersections, roads, closed_road_ids=None):
    """
    Build an adjacency list from the intersections and roads.

    closed_road_ids (optional): road ids to leave out, used to simulate road closures.
    Building the list takes O(V + E log E) time because each neighbour list is sorted
    once. This is done before an algorithm runs, so it is not part of any algorithm.
    """
    if closed_road_ids is None:
        closed_road_ids = []

    graph = {}
    for intersection in intersections:
        graph[intersection["name"]] = []

    for road in roads:
        if road["id"] in closed_road_ids:
            continue

        # Roads are two-way, so add the edge in BOTH directions.
        graph[road["source"]].append({
            "neighbor": road["destination"],
            "road_id": road["id"],
            "distance": road["distance"],
            "travelTime": road["travelTime"],
        })
        graph[road["destination"]].append({
            "neighbor": road["source"],
            "road_id": road["id"],
            "distance": road["distance"],
            "travelTime": road["travelTime"],
        })

    # Sort neighbours alphabetically so BFS/DFS always visit them in the same order.
    for name in graph:
        graph[name].sort(key=lambda edge: edge["neighbor"])

    return graph


def find_edge(graph, from_vertex, to_vertex):
    """Return the adjacency-list entry for the road from_vertex -> to_vertex, or None."""
    for edge in graph.get(from_vertex, []):
        if edge["neighbor"] == to_vertex:
            return edge
    return None
