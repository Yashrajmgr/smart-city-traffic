"""
Depth-First Search (DFS) - recursive version
--------------------------------------------
Goes as DEEP as possible along one road before trying the next one.
When a vertex has no unvisited neighbours left, the recursion returns
(this is called BACKTRACKING) to the previous vertex.

Time complexity  : O(V + E)
    dfs_visit() is called once per reachable vertex (O(V)) and each call scans
    that vertex's adjacency list once, so all lists together cost O(2E) = O(E).
Space complexity : O(V)
    The visited set, parent/depth dictionaries, the trace list (at most 2V events)
    and the recursion call stack (at most V calls deep) are all O(V).
"""

TIME_COMPLEXITY = "O(V + E)"
SPACE_COMPLEXITY = "O(V)"


def dfs(graph, start):
    """
    graph : adjacency list {vertex: [{"neighbor": ..., ...}, ...]}
    start : starting vertex

    Returns a dictionary:
        order  : vertices in the order they were first visited
        depth  : {vertex: depth in the DFS tree}
        parent : {vertex: vertex it was discovered from (None for start)}
        trace  : list of "visit" / "backtrack" events, useful for explaining DFS
    """
    if start not in graph:
        raise ValueError("Start vertex '" + str(start) + "' is not in the graph.")

    visited = set()
    order = []
    parent = {start: None}
    depth = {start: 0}
    trace = []

    dfs_visit(graph, start, visited, order, parent, depth, trace)

    return {"order": order, "depth": depth, "parent": parent, "trace": trace}


def dfs_visit(graph, vertex, visited, order, parent, depth, trace):
    """Visit one vertex, then recursively visit each unvisited neighbour."""
    visited.add(vertex)
    order.append(vertex)
    trace.append({"action": "visit", "vertex": vertex})

    for edge in graph[vertex]:              # neighbours are already in alphabetical order
        neighbor = edge["neighbor"]
        if neighbor not in visited:
            parent[neighbor] = vertex
            depth[neighbor] = depth[vertex] + 1
            dfs_visit(graph, neighbor, visited, order, parent, depth, trace)   # go deeper

    # All neighbours are finished -> return to the vertex we came from (backtrack).
    if parent[vertex] is not None:
        trace.append({"action": "backtrack", "vertex": vertex, "to": parent[vertex]})
