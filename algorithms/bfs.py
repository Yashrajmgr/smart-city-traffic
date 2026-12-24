"""
Breadth-First Search (BFS)
--------------------------
Visits the graph level by level using a QUEUE (First In, First Out).
Level 0 = start, level 1 = its neighbours, level 2 = their unvisited neighbours, ...

Time complexity  : O(V + E)
    Every vertex is added to the queue at most once (O(V)) and every adjacency
    list is scanned once; an undirected edge appears in two lists, so O(2E) = O(E).
Space complexity : O(V)
    The visited set, the queue, and the level/parent dictionaries each hold at most V items.
"""

from collections import deque

TIME_COMPLEXITY = "O(V + E)"
SPACE_COMPLEXITY = "O(V)"


def bfs(graph, start):
    """
    graph : adjacency list {vertex: [{"neighbor": ..., ...}, ...]}
    start : starting vertex

    Returns a dictionary:
        order  : vertices in the order they were visited
        level  : {vertex: number of roads away from start}
        parent : {vertex: vertex it was discovered from (None for start)}
    """
    if start not in graph:
        raise ValueError("Start vertex '" + str(start) + "' is not in the graph.")

    visited = set()
    queue = deque()
    order = []
    level = {}
    parent = {}

    # Put the start vertex in the queue and mark it visited.
    visited.add(start)
    queue.append(start)
    level[start] = 0
    parent[start] = None

    while len(queue) > 0:
        current = queue.popleft()          # take the vertex at the FRONT of the queue
        order.append(current)

        for edge in graph[current]:        # neighbours are already in alphabetical order
            neighbor = edge["neighbor"]
            if neighbor not in visited:
                # Mark as visited when it is ADDED, so it never enters the queue twice.
                visited.add(neighbor)
                level[neighbor] = level[current] + 1
                parent[neighbor] = current
                queue.append(neighbor)     # add to the BACK of the queue

    return {"order": order, "level": level, "parent": parent}
