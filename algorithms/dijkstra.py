"""
Dijkstra's Shortest Path Algorithm (priority queue / binary heap version)
-------------------------------------------------------------------------
Finds the minimum-cost route from a source to every other vertex, for graphs
whose edge weights are NON-NEGATIVE. Python's heapq module (a binary min-heap)
is used as the priority queue.

Steps
    1. Initialise every distance to infinity.
    2. Set the source distance to 0 and push it into the priority queue.
    3. Pop the vertex with the minimum distance (skip it if it is already final).
    4. Relax every edge leaving that vertex.
    5. Repeat steps 3-4 until the priority queue is empty.
    6. Reconstruct the path by following 'previous' links back from the destination.

Time complexity  : O((V + E) log V)
    Every successful relaxation pushes one entry, so the heap receives at most
    E + 1 entries. Each push/pop costs O(log E), and log E <= 2 log V because
    E <= V^2, so O(log E) = O(log V). Scanning all adjacency lists costs O(V + E).
    Total: O((V + E) log V).
Space complexity : O(V + E)
    distance/previous/finalized use O(V); the heap may hold up to O(E) entries
    because old ("stale") entries are skipped instead of deleted (lazy deletion).
"""

import heapq

TIME_COMPLEXITY = "O((V + E) log V)"
SPACE_COMPLEXITY = "O(V + E)"

INFINITY = float("inf")


def dijkstra(graph, source, destination, weight_key="distance"):
    """
    graph       : adjacency list {vertex: [{"neighbor": ..., "distance": ..., "travelTime": ...}, ...]}
    source      : start vertex
    destination : end vertex
    weight_key  : which edge weight to minimise ("distance" or "travelTime")

    Returns a dictionary:
        reachable       : True if a route exists
        path            : list of vertices from source to destination ([] if unreachable)
        total_cost      : cost of the shortest path (INFINITY if unreachable)
        distance        : {vertex: shortest cost from source}
        previous        : {vertex: previous vertex on the shortest path}
        finalized_order : [(vertex, cost), ...] in the order vertices became final
    """
    if source not in graph:
        raise ValueError("Source vertex '" + str(source) + "' is not in the graph.")
    if destination not in graph:
        raise ValueError("Destination vertex '" + str(destination) + "' is not in the graph.")

    # Step 1: every distance starts as infinity, no previous vertex yet.
    distance = {}
    previous = {}
    for vertex in graph:
        distance[vertex] = INFINITY
        previous[vertex] = None

    # Step 2: the source is 0 away from itself.
    distance[source] = 0
    priority_queue = [(0, source)]          # entries are (cost so far, vertex)
    finalized = set()
    finalized_order = []

    # Step 5: repeat while there are vertices waiting in the priority queue.
    while len(priority_queue) > 0:
        # Step 3: take the vertex with the SMALLEST known distance.
        current_cost, current = heapq.heappop(priority_queue)

        if current in finalized:
            continue                        # stale entry: a cheaper cost was already used

        finalized.add(current)              # its shortest distance is now final
        finalized_order.append((current, current_cost))

        # Step 4: relax every edge (current -> neighbor).
        for edge in graph[current]:
            neighbor = edge["neighbor"]
            new_cost = current_cost + edge[weight_key]
            if new_cost < distance[neighbor]:
                distance[neighbor] = new_cost
                previous[neighbor] = current
                heapq.heappush(priority_queue, (new_cost, neighbor))

    # Unreachable destination: its distance never changed from infinity.
    if distance[destination] == INFINITY:
        return {
            "reachable": False,
            "path": [],
            "total_cost": INFINITY,
            "distance": distance,
            "previous": previous,
            "finalized_order": finalized_order,
        }

    # Step 6: walk backwards from destination to source, then reverse.
    path = []
    vertex = destination
    while vertex is not None:
        path.append(vertex)
        vertex = previous[vertex]
    path.reverse()

    return {
        "reachable": True,
        "path": path,
        "total_cost": distance[destination],
        "distance": distance,
        "previous": previous,
        "finalized_order": finalized_order,
    }
