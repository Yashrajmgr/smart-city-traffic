# Smart City Traffic Management System

**B.Tech CSE — Design and Analysis of Algorithms (DAA) Lab Mini Project**

A small web application that models a city's road network as a weighted graph and uses hand-written
DAA algorithms (BFS, DFS, Dijkstra, Greedy, Prim) for route planning, traffic management and network optimization.

![Dashboard](screenshots/01-dashboard.png)

---

## 1. Project Title

**Smart City Traffic Management System** using Design and Analysis of Algorithms concepts.

## 2. Introduction

Cities keep growing, and so does the need to plan routes, manage congestion and design road networks efficiently.
Many of these problems are graph problems. This project represents a fictional city as a graph and applies
classic algorithms to it, with a simple web interface so that each algorithm's input, working, output and complexity
can be seen and explained.

The focus of the project is **algorithmic correctness and clarity**, not a real-world traffic product.

## 3. Problem Statement

Given a city road network where intersections are connected by roads with a distance, travel time, traffic level and
capacity, design a system that can:

1. find the shortest (minimum distance or minimum time) route between two intersections,
2. traverse the network systematically from a starting intersection,
3. decide which congested roads should receive limited traffic-control attention first, and
4. find a minimum-cost set of roads that still connects every intersection,

using algorithms whose time and space complexity can be analysed.

## 4. Objectives

- Model the road network as a weighted undirected graph (adjacency list).
- Implement **BFS** and **DFS** for graph traversal.
- Implement **Dijkstra's algorithm** for shortest routes.
- Implement a **greedy** prioritisation strategy for traffic management.
- Implement **Prim's algorithm** for a minimum spanning tree (MST) and a theoretical network-cost saving.
- Visualise the graph and every result using SVG.
- Analyse and document the time and space complexity of each implementation.

## 5. Features

| Module | What it does |
|---|---|
| Dashboard | Aim, graph model, number of intersections/roads, total road length, algorithm list |
| City Road Network | SVG graph with distance or travel-time labels, road table, adjacency list table |
| Shortest Route | Dijkstra by distance or travel time, step-by-step route, highlighted path, Dijkstra working table, optional road-closure simulation |
| Graph Traversal | BFS or DFS from any intersection, animated visit order, traversal tree, level/depth table, DFS visit/backtrack trace |
| Traffic Management | Greedy allocation of traffic-control units by congestion score, roads coloured by congestion |
| Network Optimization | Prim's MST, MST edge table, total cost, V − 1 check, theoretical saving |
| Algorithm Comparison | Purpose, input, output, time and space complexity of all five algorithms |

Other points:

- The same fixed graph is used by every algorithm, so all outputs are **deterministic**.
- Friendly error messages for invalid input, unreachable destinations and missing data (no stack traces).
- 59 automated tests (`unittest`), including brute-force and Kruskal cross-checks.

## 6. DAA Concepts Used

| Concept | Where it is used |
|---|---|
| Graph representation (adjacency list) | `city_graph.py` |
| Graph traversal | BFS (queue), DFS (recursion / backtracking) |
| Greedy method | Dijkstra, Prim, Greedy traffic management |
| Priority queue / binary heap | Dijkstra, Prim (min-heap), Greedy (max-heap using negative scores) |
| Minimum spanning tree | Prim's algorithm |
| Asymptotic analysis | Time and space complexity of every algorithm |

## 7. Algorithms Used

| Algorithm | File | Used for |
|---|---|---|
| Breadth-First Search | `algorithms/bfs.py` | Level-by-level traversal |
| Depth-First Search | `algorithms/dfs.py` | Depth-first traversal with backtracking |
| Dijkstra's Shortest Path | `algorithms/dijkstra.py` | Minimum distance / time route |
| Greedy Traffic Management | `algorithms/greedy.py` | Prioritising congested roads |
| Prim's Minimum Spanning Tree | `algorithms/prim.py` | Minimum-cost connection of all intersections |

All algorithms are written from scratch. No NetworkX or other graph library is used. Only Python's standard
`collections.deque` (queue) and `heapq` (binary heap) are used as data structures.

## 8. Technology Stack

| Layer | Technology |
|---|---|
| Frontend | HTML, CSS, Vanilla JavaScript, SVG |
| Backend | Python 3, Flask |
| Data | JSON file (`data/city_data.json`) |
| Testing | Python `unittest` + Flask test client |

The only external dependency is **Flask**. No database, no external API, no JavaScript framework.

## 9. System Architecture

```
┌──────────────────────────── Browser ─────────────────────────────┐
│ templates/index.html · static/css/style.css · static/js/app.js    │
│ navigation, forms, tables · SVG graph drawing and highlighting    │
└───────────────┬───────────────────────────────────▲──────────────┘
                │ fetch() request (JSON)            │ JSON response
┌───────────────▼───────────────────────────────────┴──────────────┐
│ app.py (Flask): routes · input validation · JSON error handlers   │
└───────┬───────────────────────────────────┬──────────────────────┘
        │                                   │
┌───────▼───────────────────┐   ┌───────────▼──────────────────────────┐
│ city_graph.py             │   │ algorithms/                           │
│ load + validate JSON      │──▶│ bfs · dfs · dijkstra · prim · greedy  │
│ build adjacency list      │   │ info.py (descriptions, complexities)  │
└───────▲───────────────────┘   └───────────────────────────────────────┘
        │
  data/city_data.json
```

- The JSON data is loaded and validated **once** when the server starts.
- All algorithms run in Python; JavaScript only displays results.

### API endpoints

| Method | Endpoint | Body / query | Returns |
|---|---|---|---|
| GET | `/` | – | Web page |
| GET | `/api/graph` | – | Intersections, roads, statistics |
| GET | `/api/algorithms` | – | Descriptions, steps, complexities |
| POST | `/api/bfs` | `{"start": "Central Square"}` | Order, levels, tree edges |
| POST | `/api/dfs` | `{"start": "Central Square"}` | Order, depths, tree edges, trace |
| POST | `/api/dijkstra` | `{"source", "destination", "metric": "distance"｜"travelTime", "closed_roads": []}` | Path, legs, totals, distance table |
| GET | `/api/greedy?units=4` | `units` = 0 … number of roads | Greedy order and allocation |
| GET | `/api/mst?start=Central Square` | `start` optional | MST edges, cost, saving |

Invalid input returns HTTP 400 with `{"error": "..."}`. Missing city data returns HTTP 503. Unknown URLs return 404.

## 10. Graph Representation

| City | Graph |
|---|---|
| Intersection | Vertex |
| Road (two-way) | Undirected edge |
| Distance (km) / travel time (min) | Edge weight |

**Sample city:** 10 intersections (V = 10) and 17 roads (E = 17). Total road length = 68.5 km.

Each road in `data/city_data.json` contains only:

```json
{ "id": "R10", "source": "Central Square", "destination": "Hospital",
  "distance": 3.4, "travelTime": 12, "trafficLevel": 1440, "capacity": 1200 }
```

Intersections contain a `name` and `x`, `y` drawing positions (plus an optional `labelPosition` drawing hint).
Layout values are used only by the SVG drawing, never by the algorithms.

| ID | Road | Distance (km) | Time (min) | Traffic (veh/h) | Capacity (veh/h) |
|---|---|---:|---:|---:|---:|
| R1 | Railway Station – City Park | 4.2 | 11 | 900 | 1500 |
| R2 | Railway Station – Market | 3.5 | 10 | 1650 | 1500 |
| R3 | Railway Station – Central Square | 5.1 | 14 | 1900 | 2000 |
| R4 | Market – Central Square | 3.8 | 13 | 1840 | 1600 |
| R5 | Market – Bus Stand | 2.9 | 9 | 1300 | 1000 |
| R6 | Bus Stand – Hospital | 3.6 | 10 | 700 | 1000 |
| R7 | City Park – Central Square | 3.1 | 8 | 600 | 1200 |
| R8 | City Park – City Mall | 4.4 | 11 | 520 | 1300 |
| R9 | Central Square – City Mall | 3.3 | 8 | 1530 | 1800 |
| R10 | Central Square – Hospital | 3.4 | 12 | 1440 | 1200 |
| R11 | Central Square – University | 6.8 | 15 | 1125 | 1500 |
| R12 | Hospital – University | 3.0 | 9 | 810 | 900 |
| R13 | City Mall – Tech Park | 3.9 | 6 | 1400 | 4000 |
| R14 | City Mall – University | 4.0 | 10 | 1040 | 1300 |
| R15 | University – Airport | 4.8 | 10 | 1300 | 2000 |
| R16 | Tech Park – Airport | 4.1 | 7 | 1650 | 3000 |
| R17 | University – Tech Park | 4.6 | 12 | 900 | 2000 |

**Adjacency list.** `city_graph.build_adjacency_list()` converts the roads into a dictionary.
Every road is added in both directions, and each neighbour list is sorted alphabetically once.
This is why BFS and DFS always produce the same order.

```python
graph["Hospital"] = [
    {"neighbor": "Bus Stand",      "road_id": "R6",  "distance": 3.6, "travelTime": 10},
    {"neighbor": "Central Square", "road_id": "R10", "distance": 3.4, "travelTime": 12},
    {"neighbor": "University",     "road_id": "R12", "distance": 3.0, "travelTime": 9},
]
```

The data file is validated at start-up: unique names and road ids, known endpoints, no self-loops, no duplicate roads,
positive distance/time/capacity. Positive weights are required by Dijkstra.

## 11. Algorithm Explanation

### BFS (Breadth-First Search) — `bfs.py`
1. Mark the start as visited and put it in a **queue**.
2. Remove the vertex at the front of the queue and record it.
3. Add each unvisited neighbour (alphabetical order) to the back of the queue and mark it visited.
4. Repeat until the queue is empty. Vertices come out **level by level** (1 road away, then 2 roads away, …).

### DFS (Depth-First Search) — `dfs.py`
1. Visit the start vertex and mark it visited.
2. Recursively visit the first unvisited neighbour — go **deeper**.
3. When a vertex has no unvisited neighbours, the recursive call returns — this is **backtracking**.
4. Stop when the recursion returns to the start.

### Dijkstra's Shortest Path — `dijkstra.py`
1. Initialise every distance to infinity.
2. Set the source distance to 0 and push `(0, source)` into a min-heap priority queue.
3. Pop the vertex with the minimum distance. If it is already final, skip it (stale entry).
4. **Relax** each adjacent edge: if `dist[u] + w(u, v) < dist[v]`, update `dist[v]`, `previous[v]` and push `(dist[v], v)`.
5. Repeat until the priority queue is empty.
6. Reconstruct the path by following `previous[]` from the destination back to the source.

The weight can be `distance` or `travelTime`. Closed roads are removed from the adjacency list before Dijkstra runs.

### Greedy Traffic Management — `greedy.py`
Model: there are **K traffic-control units** and each unit can be sent to one road.

1. Compute **congestion score = trafficLevel / capacity** for every road (the volume-to-capacity ratio; above 1.00 means over capacity).
2. Choose the road with the **highest remaining score** (the locally best choice), using a max-heap.
3. If a unit is still available, allocate it to that road.
4. Repeat until every road has been considered.

> The greedy algorithm repeatedly chooses the locally highest-priority road.
> In this simplified model (one unit per road, independent roads) taking the highest scores first maximises the total score covered.
> Real traffic is dynamic and roads affect each other. This module demonstrates the **greedy approach**; it is **not** a globally optimal, real-world traffic-control system.

### Prim's Minimum Spanning Tree — `prim.py`
1. Start the tree with one intersection and push all its edges into a min-heap.
2. Pop the cheapest edge. If its far end is already in the tree, skip it (it would create a cycle).
3. Otherwise add the edge and the new vertex to the tree.
4. Push the new vertex's edges that lead outside the tree.
5. Repeat until all V vertices are in the tree (V − 1 edges).

**MST vs shortest path.** An MST minimises the **total** cost of connecting **all** intersections.
Dijkstra minimises the cost between **one pair** of intersections. In this city the direct road Market – Central Square (3.8 km)
is not in the MST. Using only MST roads, Market → Bus Stand → Hospital → Central Square is 9.9 km (verified by a test).

## 12. Complexity Analysis

V = number of intersections, E = number of roads. These values describe **this project's code**. The same strings are stored as
`TIME_COMPLEXITY` / `SPACE_COMPLEXITY` constants in each algorithm file and shown in the UI.

| Algorithm | Time | Space | Reason (actual implementation) |
|---|---|---|---|
| BFS | **O(V + E)** | **O(V)** | Each vertex enters the `deque` once; each adjacency list is scanned once (2E entries). Visited set, queue, level and parent hold ≤ V items. |
| DFS (recursive) | **O(V + E)** | **O(V)** | `dfs_visit()` runs once per vertex and scans its list once. Recursion stack ≤ V calls; trace ≤ 2V events. |
| Dijkstra (heapq, lazy deletion) | **O((V + E) log V)** | **O(V + E)** | ≤ E + 1 heap pushes and pops, each O(log E) = O(log V) because E ≤ V². The heap can hold O(E) stale entries. |
| Prim (heapq, lazy deletion) | **O(E log V)** | **O(V + E)** | Each undirected edge is pushed at most twice, so O(E) heap operations of O(log V) each. For a connected graph E ≥ V − 1. |
| Greedy traffic management | **O(E log E)** | **O(E)** | Scoring and `heapify` are O(E); E pops cost O(log E) each. Heap, lookup dict and result list each hold E roads. |

Building the adjacency list (done once at start-up, not part of any algorithm) costs O(V + E log E) because neighbour lists are sorted.

## 13. Project Structure

```
smart-city-traffic/
├── app.py                 Flask server: routes, validation, JSON errors
├── city_graph.py          Load/validate JSON, build adjacency list
├── requirements.txt       Flask only
├── run.bat                Windows shortcut to start the server
├── README.md
├── PROJECT_REPORT.md      College submission report
├── VIVA.md                Viva questions and answers
├── algorithms/
│   ├── __init__.py
│   ├── bfs.py
│   ├── dfs.py
│   ├── dijkstra.py
│   ├── prim.py
│   ├── greedy.py
│   └── info.py            Descriptions and complexities shown in the UI
├── data/
│   └── city_data.json     Fixed sample city (10 intersections, 17 roads)
├── templates/
│   └── index.html
├── static/
│   ├── css/style.css
│   └── js/app.js
├── tests/
│   ├── test_algorithms.py
│   └── test_api.py
└── screenshots/           Output screenshots used in this README and the report
```

## 14. Installation

Requirements: Python 3.9 or newer (tested with Python 3.10.11 and Flask 3.1.3) and any modern browser.

```bash
cd smart-city-traffic
python -m pip install -r requirements.txt
```

> Using `python -m pip` installs Flask into the **same** Python that will run `app.py`.
> On Windows, if several Python versions are installed, you can use the launcher instead, e.g. `py -3.10 -m pip install -r requirements.txt`.

## 15. How to Run

```bash
python app.py
```

Open **http://127.0.0.1:5000** in a browser. Stop the server with `Ctrl + C`.

On Windows you can also double-click **`run.bat`** (or run `.\run.bat` in a terminal). It picks a Python installation that has Flask
(`py -3.10`, then `py`, then `python`).

> If the browser shows **ERR_CONNECTION_REFUSED**, the server is not running. Start it with one of the commands above
> and keep that terminal open while using the app.

Run the automated tests:

```bash
python -m unittest discover tests -v
```

## 16. How to Use (5–10 minute demo)

1. **Dashboard** — show the aim, graph model and statistics (10 intersections, 17 roads).
2. **City Road Network** — show the graph, road table and adjacency list. Switch labels between km and minutes.
3. **Shortest Route** — Source *Central Square*, Destination *Airport*, Minimise *Distance* → **Find Shortest Route**.
   Point out the highlighted path, total distance and the Dijkstra working table.
   (Optional: switch to *Travel time* for a different route, or close R15 and R16 to show an unreachable destination.)
4. **Graph Traversal** — start *Central Square*, run **BFS**, then select **DFS** and run again. Compare the orders.
5. **Traffic Management** — keep 4 units → **Run Greedy Prioritization**. Explain the score and the selection order.
6. **Network Optimization** — **Generate Minimum Spanning Tree**. Show the 9 MST edges, 30.8 km cost and theoretical saving.
7. **Algorithm Comparison** — show the complexity table.

## 17. Sample Output

**Dijkstra — Central Square → Airport (minimise distance)**

```
Central Square
   ↓ R10 · 3.4 km · 12 min
Hospital
   ↓ R12 · 3.0 km · 9 min
University
   ↓ R15 · 4.8 km · 10 min
Airport

Total distance: 11.2 km   Total travel time: 31 min
Vertices finalised: Central Square(0), City Park(3.1), City Mall(3.3), Hospital(3.4), Market(3.8),
                    Railway Station(5.1), University(6.4), Bus Stand(6.7), Tech Park(7.2), Airport(11.2)
```

**Dijkstra — Central Square → Airport (minimise travel time)**
`Central Square → City Mall → Tech Park → Airport` = 21 min (11.3 km). It is 0.1 km longer but 10 minutes faster.

**BFS from Central Square**
`Central Square → City Mall → City Park → Hospital → Market → Railway Station → University → Tech Park → Bus Stand → Airport`
(levels 0, 1, 1, 1, 1, 1, 1, 2, 2, 2)

**DFS from Central Square**
`Central Square → City Mall → City Park → Railway Station → Market → Bus Stand → Hospital → University → Airport → Tech Park`

**Greedy traffic management (4 units)**

| Order | Road | Score | Allocation |
|---:|---|---:|---|
| 1 | R5 Market – Bus Stand | 1.30 | Unit #1 |
| 2 | R10 Central Square – Hospital | 1.20 | Unit #2 |
| 3 | R4 Market – Central Square | 1.15 | Unit #3 |
| 4 | R2 Railway Station – Market | 1.10 | Unit #4 |
| 5 | R3 Railway Station – Central Square | 0.95 | monitor |
| … | (remaining 12 roads in decreasing score order) | … | monitor |

**Prim's MST (start: Central Square)**

| Step | Edge | Weight (km) |
|---:|---|---:|
| 1 | R7 Central Square → City Park | 3.1 |
| 2 | R9 Central Square → City Mall | 3.3 |
| 3 | R10 Central Square → Hospital | 3.4 |
| 4 | R12 Hospital → University | 3.0 |
| 5 | R6 Hospital → Bus Stand | 3.6 |
| 6 | R5 Bus Stand → Market | 2.9 |
| 7 | R2 Market → Railway Station | 3.5 |
| 8 | R13 City Mall → Tech Park | 3.9 |
| 9 | R16 Tech Park → Airport | 4.1 |
| | **Total** | **30.8** |

Theoretical Network Optimization: original 68.5 km − MST 30.8 km = **37.7 km saving (55.04%)**.

Screenshots: see the [`screenshots/`](screenshots) folder.

## 18. Testing

Automated: **59 tests, all passing** (`python -m unittest discover tests -v`).

- `tests/test_algorithms.py` checks the graph loader and each algorithm. It also compares Dijkstra with a brute-force search over all simple paths for **every** source/destination pair (both weights) and Prim with an independent Kruskal implementation from **every** start vertex. Complexity strings in the UI are checked against the code docstrings.
- `tests/test_api.py` checks every endpoint with Flask's test client, including invalid input, malformed JSON, missing data (503) and a hidden stack trace on unexpected errors (500).

| # | Test case | Input | Expected result | Actual result | Status |
|---:|---|---|---|---|---|
| 1 | Valid Dijkstra route | Central Square → Airport, distance | CS → Hospital → University → Airport, 11.2 km | Same path, 11.2 km | Pass |
| 2 | Invalid source | source = "Mars" | HTTP 400 with friendly message | 400 "Invalid source intersection: 'Mars' is not in this city." | Pass |
| 3 | Invalid destination | destination = "Moon" | HTTP 400 with friendly message | 400 "Invalid destination intersection: 'Moon' is not in this city." | Pass |
| 4 | Same source and destination | Hospital → Hospital | Path [Hospital], cost 0, info message | Path [Hospital], cost 0, message shown | Pass |
| 5 | Unreachable destination | Central Square → Airport, roads R15 and R16 closed | `found: false`, "No route exists" message | `found: false`, message shown, Airport cost ∞ (null) | Pass |
| 6 | BFS traversal | start = Central Square | All 10 vertices, level order starting CS, City Mall, City Park, Hospital … | Order as in Sample Output, levels valid | Pass |
| 7 | DFS traversal | start = Central Square | All 10 vertices, depth-first order, 9 backtracks | Order as in Sample Output, 10 visits + 9 backtracks | Pass |
| 8 | Prim MST | start = Central Square (and every other start) | 9 edges (V − 1), cost 30.8, same as Kruskal, no cycle | 9 edges, 30.8 km, matches Kruskal | Pass |
| 9 | Greedy prioritisation | units = 4 | Scores in decreasing order, first 4 roads get units | R5, R10, R4, R2 get units 1–4 | Pass |
| 10 | Valid graph loading | `data/city_data.json` | 10 vertices, 17 edges, symmetric adjacency list | 10 vertices, 34 adjacency entries (2E) | Pass |
| 11 | Missing / invalid data | Missing file, bad JSON, negative distance | `CityDataError`; API returns 503 | Error raised; 503 JSON | Pass |
| 12 | Malformed API input | Body `{bad`, wrong metric, bad `closed_roads`, `units=abc` | HTTP 400 JSON, server stays up | 400 JSON for each | Pass |
| 13 | Dijkstra cost check | All 90 ordered pairs, both weights | Equals brute-force minimum; path cost = sum of edges | All equal | Pass |

Manual checks: the Flask server was started and all endpoints were called over HTTP. Headless Chrome ran the full demo flow:
no JavaScript errors in the console and no errors in the Flask log.

## 19. Limitations

- Fixed, fictional sample data. No real maps, GPS or live traffic.
- Traffic values are static, so the greedy module cannot react to changing conditions.
- The greedy model is simplified (one unit per road, roads independent).
- The graph layout is conceptual, not geographic.
- The recursive DFS is fine for this small graph. Very large graphs would need an iterative stack because of Python's recursion limit.
- Dijkstra requires non-negative weights (enforced by data validation).
- The Flask development server is meant for local demonstration only.

## 20. Future Scope

- Let the user add/edit intersections and roads from the UI.
- Compare with other algorithms: Bellman-Ford (negative weights), Floyd-Warshall (all pairs), Kruskal (MST), A* (heuristic search).
- Time-dependent travel times, e.g. peak and off-peak hours.
- Step-by-step animation of Dijkstra's relaxations and Prim's edge choices.
- Import a larger city graph from a file and measure running times empirically.

## 21. Conclusion

The project shows how one graph model of a city can support several DAA techniques.
BFS and DFS explore the network, Dijkstra finds optimal routes, a greedy rule prioritises congested roads, and Prim's algorithm finds a minimum-cost connection plan.
Every algorithm is implemented from scratch, verified by automated tests against independent methods, and documented with complexities that match the actual code.
