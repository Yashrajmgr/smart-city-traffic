"""
Prim's Minimum Spanning Tree Algorithm (priority queue / binary heap version)
----------------------------------------------------------------------------
Grows ONE tree, starting from a chosen vertex. At every step it adds the
minimum-weight edge that connects a vertex INSIDE the tree to a vertex
OUTSIDE the tree. Such an edge can never create a cycle.

For a connected graph with V vertices the result has exactly V - 1 edges.
If the graph is disconnected, only the component containing the start vertex
is covered (is_connected = False).

Time complexity  : O(E log V)
    Each undirected edge is pushed at most twice (once from each end), so the heap
    receives O(E) entries. Each push/pop costs O(log E) = O(log V) since E <= V^2.
    For a connected graph E >= V - 1, so the O(V) work of adding vertices is
    absorbed into O(E log V).
Space complexity : O(V + E)
    The in_tree set and the MST edge list are O(V); the heap can hold O(E) entries.
"""

import heapq

TIME_COMPLEXITY = "O(E log V)"
SPACE_COMPLEXITY = "O(V + E)"


def prim(graph, start, weight_key="distance"):
    """
    graph      : adjacency list {vertex: [{"neighbor": ..., "road_id": ..., "distance": ...}, ...]}
    start      : vertex where the tree starts growing
    weight_key : edge weight to minimise (default "distance")

    Returns a dictionary:
        edges        : MST edges in the order they were selected
                       [{"from": ..., "to": ..., "road_id": ..., "weight": ...}, ...]
        total_cost   : sum of the selected edge weights
        is_connected : True if the tree reached every vertex
        vertices_in_tree : number of vertices covered by the tree
    """
    if start not in graph:
        raise ValueError("Start vertex '" + str(start) + "' is not in the graph.")

    in_tree = set()
    mst_edges = []
    total_cost = 0
    priority_queue = []                     # entries are (weight, from, to, road_id)

    # Start the tree with a single vertex.
    in_tree.add(start)
    push_edges(graph, start, in_tree, priority_queue, weight_key)

    while len(priority_queue) > 0 and len(in_tree) < len(graph):
        # Take the cheapest edge seen so far.
        weight, from_vertex, to_vertex, road_id = heapq.heappop(priority_queue)

        if to_vertex in in_tree:
            continue                        # both ends already in the tree -> would form a cycle

        # Greedy choice: this is the minimum edge crossing from the tree to a new vertex.
        in_tree.add(to_vertex)
        mst_edges.append({"from": from_vertex, "to": to_vertex, "road_id": road_id, "weight": weight})
        total_cost = total_cost + weight

        # New edges become available from the vertex we just added.
        push_edges(graph, to_vertex, in_tree, priority_queue, weight_key)

    return {
        "edges": mst_edges,
        "total_cost": total_cost,
        "is_connected": len(in_tree) == len(graph),
        "vertices_in_tree": len(in_tree),
    }


def push_edges(graph, vertex, in_tree, priority_queue, weight_key):
    """Push every edge from 'vertex' to a vertex that is not yet in the tree."""
    for edge in graph[vertex]:
        if edge["neighbor"] not in in_tree:
            heapq.heappush(priority_queue, (edge[weight_key], vertex, edge["neighbor"], edge["road_id"]))
