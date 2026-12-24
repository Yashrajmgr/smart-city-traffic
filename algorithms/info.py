"""
info.py
-------
Descriptions shown in the web page (comparison table, "How It Works" boxes).
The complexity values are imported straight from each algorithm module, so the
UI always shows exactly what the code comments say.
"""

from .bfs import TIME_COMPLEXITY as BFS_TIME, SPACE_COMPLEXITY as BFS_SPACE
from .dfs import TIME_COMPLEXITY as DFS_TIME, SPACE_COMPLEXITY as DFS_SPACE
from .dijkstra import TIME_COMPLEXITY as DIJKSTRA_TIME, SPACE_COMPLEXITY as DIJKSTRA_SPACE
from .prim import TIME_COMPLEXITY as PRIM_TIME, SPACE_COMPLEXITY as PRIM_SPACE
from .greedy import TIME_COMPLEXITY as GREEDY_TIME, SPACE_COMPLEXITY as GREEDY_SPACE

ALGORITHM_INFO = [
    {
        "key": "bfs",
        "name": "Breadth-First Search (BFS)",
        "purpose": "Explore every intersection reachable from a start point, level by level.",
        "input": "Graph (adjacency list) and a start intersection",
        "output": "Traversal order and level of each intersection",
        "data_structure": "Queue (collections.deque)",
        "time": BFS_TIME,
        "space": BFS_SPACE,
        "time_reason": "Each vertex enters the queue once and each adjacency list is scanned once.",
        "space_reason": "Visited set, queue and level/parent dictionaries hold at most V items.",
        "steps": [
            "Mark the start intersection as visited and put it in a queue.",
            "Remove the intersection at the front of the queue and record it.",
            "Add each unvisited neighbour (alphabetical order) to the back of the queue and mark it visited.",
            "Repeat until the queue is empty. Intersections come out level by level: 1 road away, then 2 roads away, and so on.",
        ],
    },
    {
        "key": "dfs",
        "name": "Depth-First Search (DFS)",
        "purpose": "Explore the network by going as deep as possible before backtracking.",
        "input": "Graph (adjacency list) and a start intersection",
        "output": "Traversal order and depth of each intersection",
        "data_structure": "Recursion (call stack)",
        "time": DFS_TIME,
        "space": DFS_SPACE,
        "time_reason": "dfs_visit() runs once per vertex and scans its adjacency list once.",
        "space_reason": "Visited set plus a recursion stack that is at most V calls deep.",
        "steps": [
            "Visit the start intersection and mark it visited.",
            "Go to the first unvisited neighbour (alphabetical order) and repeat from there - go deeper.",
            "When an intersection has no unvisited neighbours, return to the previous one (backtrack).",
            "Stop when the recursion returns to the start intersection.",
        ],
    },
    {
        "key": "dijkstra",
        "name": "Dijkstra's Shortest Path",
        "purpose": "Find the minimum distance (or travel time) route between two intersections.",
        "input": "Weighted graph, source, destination, weight type (distance or time)",
        "output": "Shortest path and its total cost",
        "data_structure": "Priority queue (binary min-heap via heapq)",
        "time": DIJKSTRA_TIME,
        "space": DIJKSTRA_SPACE,
        "time_reason": "At most E + 1 heap pushes/pops, each O(log E) = O(log V), plus O(V + E) to scan adjacency lists.",
        "space_reason": "Distance and previous tables are O(V); the heap may hold O(E) entries (lazy deletion).",
        "steps": [
            "Initialise the distance of every intersection to infinity.",
            "Set the source distance to 0 and push it into the priority queue.",
            "Pop the intersection with the minimum distance; skip it if it is already final.",
            "Relax each adjacent road: if distance[u] + weight < distance[v], update distance[v] and previous[v].",
            "Repeat until the priority queue is empty.",
            "Reconstruct the shortest path by following previous[] back from the destination.",
        ],
    },
    {
        "key": "prim",
        "name": "Prim's Minimum Spanning Tree",
        "purpose": "Connect all intersections with the minimum total road length and no cycles.",
        "input": "Connected weighted graph and a start intersection",
        "output": "V - 1 MST edges and total MST cost",
        "data_structure": "Priority queue (binary min-heap via heapq)",
        "time": PRIM_TIME,
        "space": PRIM_SPACE,
        "time_reason": "Each edge is pushed at most twice; each heap operation is O(log V).",
        "space_reason": "In-tree set and MST list are O(V); the heap may hold O(E) edges.",
        "steps": [
            "Start the tree with one intersection and push all its roads into a priority queue.",
            "Pop the cheapest road. If its far end is already in the tree, skip it (it would make a cycle).",
            "Otherwise add that road and its new intersection to the tree.",
            "Push the roads of the new intersection that lead outside the tree.",
            "Repeat until all V intersections are in the tree (V - 1 roads selected).",
        ],
    },
    {
        "key": "greedy",
        "name": "Greedy Traffic Management",
        "purpose": "Decide which congested roads receive limited traffic-control units first.",
        "input": "List of roads (traffic level, capacity) and number of available units",
        "output": "Greedy selection order and unit allocation",
        "data_structure": "Max-heap (heapq with negative scores)",
        "time": GREEDY_TIME,
        "space": GREEDY_SPACE,
        "time_reason": "O(E) to score roads and heapify, then E pops of O(log E) each.",
        "space_reason": "The heap, lookup dictionary and result list each store E roads.",
        "steps": [
            "Calculate congestion score = traffic level / capacity for every road.",
            "Choose the road with the highest remaining score (the locally best choice).",
            "If a traffic-control unit is still available, allocate it to that road.",
            "Repeat until every road has been considered.",
        ],
    },
]
