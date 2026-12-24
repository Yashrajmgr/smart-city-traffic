# PROJECT REPORT

<br>

<div align="center">

# Smart City Traffic Management System

### A Mini Project Report

submitted in partial fulfilment of the requirements of the

**Design and Analysis of Algorithms Lab**
[Course Code]

**Bachelor of Technology**
in
**Computer Science and Engineering**
Semester: [III / IV]

<br>

**Submitted by**

| Name | Enrollment / Roll No. |
|---|---|
| [Student Name 1] | [Enrollment No.] |
| [Student Name 2] | [Enrollment No.] |

<br>

**Under the guidance of**
[Faculty Guide Name]
[Designation], [Department]

<br>

[College Logo]

**[Department of Computer Science and Engineering]**
**[College / Institute Name]**
**[University Name]**
**[Academic Year]**

</div>

---

## Certificate

> *[Placeholder — use the certificate format prescribed by your department.]*

This is to certify that the mini project report entitled **"Smart City Traffic Management System"** is a bonafide work carried out by
**[Student Name(s)]** ([Enrollment No(s).]) in partial fulfilment of the requirements of the Design and Analysis of Algorithms Lab,
B.Tech Computer Science and Engineering, **[College / Institute Name]**, during the academic year **[Academic Year]**.

| | |
|---|---|
| **[Faculty Guide Name]**<br>Project Guide | **[Head of Department Name]**<br>Head of Department |
| Signature: ____________ | Signature: ____________ |
| Date: ____________ | Date: ____________ |

---

## Declaration

> *[Placeholder — adapt to your institute's format.]*

I/We hereby declare that the mini project entitled **"Smart City Traffic Management System"** submitted for the Design and Analysis of
Algorithms Lab is my/our own work. It has not been submitted elsewhere for any other degree or course.

| Name | Enrollment No. | Signature |
|---|---|---|
| [Student Name 1] | [Enrollment No.] | ____________ |
| [Student Name 2] | [Enrollment No.] | ____________ |

Place: [City]    Date: [Date]

---

## Acknowledgement

I/We would like to thank **[Faculty Guide Name]** for guidance and support throughout this mini project, and
**[Head of Department Name]**, Head of the Department of Computer Science and Engineering, for providing the opportunity and facilities.
I/We also thank the faculty and staff of **[College / Institute Name]** and my/our classmates for their help and feedback.

---

## Abstract

Growing urban traffic creates problems such as finding efficient routes, managing congested roads and planning road networks at low cost.
These problems can be expressed as graph problems. This project, the **Smart City Traffic Management System**, models a fictional city of
10 intersections and 17 two-way roads as a weighted undirected graph and applies five Design and Analysis of Algorithms techniques to it.
**Breadth-First Search** and **Depth-First Search** traverse the network. **Dijkstra's algorithm** with a binary-heap priority queue finds the
minimum-distance or minimum-travel-time route. A **greedy** strategy allocates a limited number of traffic-control units to roads in decreasing order of
congestion score (traffic level ÷ capacity). **Prim's algorithm** computes a minimum spanning tree, which is used for a theoretical network-cost saving.
All algorithms are implemented from scratch in Python and exposed through a Flask JSON API. A Vanilla JavaScript and SVG interface visualises the graph and highlights
each result. For the sample city, the shortest distance route from Central Square to Airport is 11.2 km, and the MST connects all intersections using 30.8 km of the
68.5 km network, a theoretical saving of 55.04%. The time and space complexity of each implementation is analysed. Correctness is verified with 59 automated tests,
including comparison with brute-force path search and an independent Kruskal implementation.

**Keywords:** graph algorithms, BFS, DFS, Dijkstra, greedy method, Prim's algorithm, minimum spanning tree, complexity analysis.

---

## Table of Contents

1. Introduction
2. Problem Statement
3. Objectives
4. Existing System
5. Proposed System
6. System Requirements
7. Methodology
8. System Architecture
9. Graph Representation
10. Algorithms
11. Pseudocode
12. Complexity Analysis
13. Implementation
14. Screenshots / Output
15. Testing
16. Results
17. Advantages
18. Limitations
19. Future Scope
20. Conclusion
21. References

---

## 1. Introduction

A modern city depends on its road network. Commuters want the fastest or shortest route, traffic authorities must decide where to send limited resources,
and planners want to connect all important locations at minimum cost. Each of these tasks is a well-known problem in the Design and Analysis of Algorithms:

- **Route planning** is a single-source shortest path problem.
- **Exploring connectivity** is graph traversal.
- **Prioritising roads** can be solved step by step with a greedy choice.
- **Minimum-cost connection** is the minimum spanning tree problem.

This mini project brings these problems together in one application. A single fixed graph represents the city, and every module runs a hand-written algorithm on it.
The emphasis is on correct implementation, clear visualisation and accurate complexity analysis, so that each algorithm can be demonstrated and explained.

## 2. Problem Statement

Design and implement a system that represents a city road network as a weighted graph and, using DAA techniques:

1. finds the minimum-cost route (distance or travel time) between any two intersections,
2. traverses the network from a chosen intersection in breadth-first and depth-first order,
3. prioritises congested roads for a limited number of traffic-control units, and
4. determines a minimum-cost set of roads that connects all intersections without cycles,

while handling invalid inputs and unreachable destinations gracefully, and reporting the time and space complexity of each algorithm used.

## 3. Objectives

1. To represent intersections and roads as the vertices and weighted edges of an undirected graph, stored as an adjacency list.
2. To implement BFS and DFS traversal from scratch.
3. To implement Dijkstra's shortest path algorithm using a priority queue.
4. To implement a greedy traffic-management prioritisation strategy.
5. To implement Prim's minimum spanning tree algorithm and compute a theoretical network saving.
6. To visualise the graph and algorithm outputs in a web interface.
7. To analyse the time and space complexity of each implementation and verify correctness through testing.

## 4. Existing System

Traffic information is commonly handled in these ways:

- **Static signboards and printed maps.** Routes are chosen from experience, with no systematic calculation of the best route.
- **Manual traffic management.** Decisions about where to deploy traffic police are made by observation, without a defined priority rule.
- **Commercial navigation applications.** They give good routes, but they are closed systems: their algorithms, data and assumptions are not visible, so they cannot be used to study or explain algorithm behaviour.

**Drawbacks from a learning point of view:**

- The algorithms are hidden, so their working and complexity cannot be demonstrated.
- The results depend on live data, so they are not repeatable.
- Traversal, shortest path, greedy prioritisation and MST are not shown side by side on the same network.

## 5. Proposed System

The proposed system is a local web application that:

- stores a fixed, fictional city graph in a JSON file,
- implements BFS, DFS, Dijkstra, Prim and a greedy prioritisation algorithm from scratch in Python,
- exposes each algorithm through a small Flask JSON API with input validation,
- draws the graph in SVG and highlights the shortest path, traversal order, congestion and MST edges, and
- displays each algorithm's steps, output tables and complexity.

**Advantages over the existing approach (for the purpose of a DAA study):** transparent algorithms, deterministic and repeatable results,
all techniques on one graph, and complexity documented directly against the code.

## 6. System Requirements

### 6.1 Hardware Requirements

| Component | Minimum |
|---|---|
| Processor | Any modern dual-core processor |
| RAM | 4 GB |
| Storage | 100 MB free space |
| Display | 1366 × 768 or higher (projector for demonstration) |

### 6.2 Software Requirements

| Software | Version / Details |
|---|---|
| Operating system | Windows, Linux or macOS |
| Python | 3.9 or newer (tested with 3.10.11) |
| Flask | 3.x (tested with 3.1.3) |
| Web browser | Chrome, Edge or Firefox (any modern browser) |
| Editor | Visual Studio Code (or any editor) |

## 7. Methodology

1. **Requirement analysis.** Identify the four city problems and match each to a DAA technique.
2. **Data modelling.** Design a fictional city of 10 intersections and 17 roads. Each road has distance, travel time, traffic level and capacity. All distances are distinct, so the MST is unique, and all congestion scores are distinct, so the greedy order is unambiguous.
3. **Graph construction.** Load and validate the JSON file, then build an adjacency list with alphabetically sorted neighbour lists for deterministic traversal.
4. **Algorithm implementation.** Implement each algorithm in its own Python module, with comments that map code lines to algorithm steps.
5. **Complexity analysis.** Derive time and space complexity from the actual data structures used (`deque`, `heapq`, recursion) and store them as constants next to the code.
6. **API and interface.** Build Flask endpoints with validation and a single-page interface using `fetch()` and SVG.
7. **Testing.** Write unit and API tests. Cross-check Dijkstra against brute force and Prim against Kruskal. Run the application in a browser to check the full flow.
8. **Documentation.** Prepare the README, this report and viva notes, all consistent with the implementation.

## 8. System Architecture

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

**Data flow for a request (e.g. shortest route):**

1. The user selects source, destination and weight, then clicks *Find Shortest Route*.
2. `app.js` sends `POST /api/dijkstra` with a JSON body.
3. `app.py` validates the input, removes any closed roads from the graph, and calls `dijkstra()`.
4. The result (path, legs, totals, distance table, complexity) is returned as JSON.
5. `app.js` updates the result panel and highlights the path in the SVG graph without reloading the page.

**API endpoints:**

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Web page |
| GET | `/api/graph` | Intersections, roads, statistics |
| GET | `/api/algorithms` | Algorithm descriptions and complexities |
| POST | `/api/bfs` | BFS from `start` |
| POST | `/api/dfs` | DFS from `start` |
| POST | `/api/dijkstra` | Shortest route (`source`, `destination`, `metric`, optional `closed_roads`) |
| GET | `/api/greedy?units=K` | Greedy traffic prioritisation |
| GET | `/api/mst?start=X` | Prim's MST and network saving |

## 9. Graph Representation

| City element | Graph element |
|---|---|
| Intersection | Vertex |
| Two-way road | Undirected edge |
| Distance (km) or travel time (min) | Edge weight |

**G = (V, E) with |V| = 10 and |E| = 17.**

Vertices: Central Square, City Mall, Railway Station, Bus Stand, University, Hospital, Airport, Market, Tech Park, City Park.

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

**Adjacency list (distance weights, neighbours in alphabetical order):**

| Vertex | Degree | Neighbours (km) |
|---|---:|---|
| Central Square | 6 | City Mall (3.3), City Park (3.1), Hospital (3.4), Market (3.8), Railway Station (5.1), University (6.8) |
| City Mall | 4 | Central Square (3.3), City Park (4.4), Tech Park (3.9), University (4.0) |
| Railway Station | 3 | Central Square (5.1), City Park (4.2), Market (3.5) |
| Bus Stand | 2 | Hospital (3.6), Market (2.9) |
| University | 5 | Airport (4.8), Central Square (6.8), City Mall (4.0), Hospital (3.0), Tech Park (4.6) |
| Hospital | 3 | Bus Stand (3.6), Central Square (3.4), University (3.0) |
| Airport | 2 | Tech Park (4.1), University (4.8) |
| Market | 3 | Bus Stand (2.9), Central Square (3.8), Railway Station (3.5) |
| Tech Park | 3 | Airport (4.1), City Mall (3.9), University (4.6) |
| City Park | 3 | Central Square (3.1), City Mall (4.4), Railway Station (4.2) |

The sum of degrees is 34 = 2|E|, as expected for an undirected graph.

## 10. Algorithms

### 10.1 Breadth-First Search (BFS)
BFS explores vertices in increasing order of their distance, in edges, from the start. It uses a FIFO queue (`collections.deque`).
A vertex is marked visited when it is **enqueued**, so it never enters the queue twice. The level of each vertex is the number of roads from the start.

### 10.2 Depth-First Search (DFS)
DFS follows one path as deep as possible. It is implemented recursively (`dfs_visit`). The call stack acts as the stack, and returning from a call is **backtracking**.
The implementation also records a visit/backtrack trace for explanation.

### 10.3 Dijkstra's Shortest Path Algorithm
Dijkstra solves the single-source shortest path problem for non-negative weights. It keeps a tentative distance for every vertex and repeatedly finalises the vertex with the minimum
tentative distance, taken from a binary min-heap (`heapq`). Improvements are made by **edge relaxation**.
Because `heapq` has no decrease-key operation, an improved distance is pushed as a new entry, and outdated entries are skipped when popped (**lazy deletion**).
The weight can be distance or travel time. Road closures are simulated by rebuilding the adjacency list without the closed roads.

### 10.4 Greedy Traffic Management
Each road's **congestion score = trafficLevel / capacity** (volume-to-capacity ratio). With K traffic-control units available, the algorithm repeatedly selects the unconsidered road with the
**highest** score, the locally best choice, and allocates a unit if one remains, until all roads are considered. A max-heap is implemented with `heapq` by storing negative scores.
The road id breaks ties deterministically.

In this simplified model (one unit per road, roads independent), selecting the K highest scores maximises the total congestion score covered.
Real traffic is dynamic and interdependent, so the module demonstrates the greedy approach and is **not** a globally optimal traffic-control solution.

### 10.5 Prim's Minimum Spanning Tree Algorithm
Prim grows a single tree from a start vertex. At each step it adds the minimum-weight edge joining a tree vertex to a non-tree vertex, using a min-heap of candidate edges
with lazy skipping of edges whose far end is already in the tree. For a connected graph the result has V − 1 edges.
If the graph were disconnected, the function returns only the start vertex's component and `is_connected = False`.

**Shortest path vs MST:** Dijkstra minimises the cost between one pair of vertices; an MST minimises the total cost of connecting all vertices.
The MST need not contain shortest routes. In this city, Market → Central Square is 3.8 km directly, but 9.9 km using only MST roads.

## 11. Pseudocode

The pseudocode below follows the Python implementation line by line.

### 11.1 BFS (`algorithms/bfs.py`)

```
BFS(G, start)
    if start ∉ G then error "invalid start"
    visited ← ∅ ;  queue ← empty queue ;  order ← [ ]
    add start to visited ;  ENQUEUE(queue, start)
    level[start] ← 0 ;  parent[start] ← NIL
    while queue is not empty do
        u ← DEQUEUE(queue)                      // front of the queue
        append u to order
        for each neighbour v of u in alphabetical order do
            if v ∉ visited then
                add v to visited                // mark when enqueued
                level[v] ← level[u] + 1
                parent[v] ← u
                ENQUEUE(queue, v)               // back of the queue
    return order, level, parent
```

### 11.2 DFS (`algorithms/dfs.py`)

```
DFS(G, start)
    if start ∉ G then error "invalid start"
    visited ← ∅ ;  order ← [ ] ;  trace ← [ ]
    parent[start] ← NIL ;  depth[start] ← 0
    DFS-VISIT(G, start)
    return order, depth, parent, trace

DFS-VISIT(G, u)
    add u to visited ;  append u to order ;  append ("visit", u) to trace
    for each neighbour v of u in alphabetical order do
        if v ∉ visited then
            parent[v] ← u
            depth[v] ← depth[u] + 1
            DFS-VISIT(G, v)                     // go deeper
    if parent[u] ≠ NIL then
        append ("backtrack", u → parent[u]) to trace
```

### 11.3 Dijkstra (`algorithms/dijkstra.py`)

```
DIJKSTRA(G, source, destination, weight)
    if source ∉ G or destination ∉ G then error
    for each vertex v in G do                               // Step 1
        dist[v] ← ∞ ;  prev[v] ← NIL
    dist[source] ← 0                                        // Step 2
    PQ ← min-heap containing (0, source)
    finalized ← ∅ ;  finalizedOrder ← [ ]
    while PQ is not empty do                                // Step 5
        (d, u) ← EXTRACT-MIN(PQ)                            // Step 3
        if u ∈ finalized then continue                      // stale entry
        add u to finalized ;  append (u, d) to finalizedOrder
        for each edge (u, v) in G[u] do                     // Step 4: relax
            newCost ← d + weight(u, v)
            if newCost < dist[v] then
                dist[v] ← newCost ;  prev[v] ← u
                INSERT(PQ, (newCost, v))
    if dist[destination] = ∞ then
        return reachable = false, path = [ ]
    path ← [ ] ;  x ← destination                           // Step 6
    while x ≠ NIL do
        append x to path ;  x ← prev[x]
    reverse path
    return reachable = true, path, dist[destination], dist, prev, finalizedOrder
```

### 11.4 Greedy Traffic Management (`algorithms/greedy.py`)

```
GREEDY-TRAFFIC-MANAGEMENT(roads, K)
    if K is not an integer or K < 0 then error
    H ← [ ]
    for each road r in roads do                             // Step 1
        score ← r.trafficLevel / r.capacity
        append (−score, r.id) to H                          // negative → max-heap
    BUILD-HEAP(H)
    unitsLeft ← K ;  order ← [ ]
    while H is not empty do                                 // Step 4
        (−score, id) ← EXTRACT-MIN(H)                       // Step 2: highest score
        unit ← NIL
        if unitsLeft > 0 then                               // Step 3
            unit ← K − unitsLeft + 1
            unitsLeft ← unitsLeft − 1
        append (id, score, LEVEL(score), unit) to order
    return order, K − unitsLeft, unitsLeft

LEVEL(score):  "Severe" if score > 1.0, "Heavy" if ≥ 0.8, "Moderate" if ≥ 0.5, else "Light"
```

### 11.5 Prim (`algorithms/prim.py`)

```
PRIM(G, start, weight)
    if start ∉ G then error
    inTree ← {start} ;  MST ← [ ] ;  cost ← 0 ;  PQ ← empty min-heap
    PUSH-EDGES(G, start, inTree, PQ)
    while PQ is not empty and |inTree| < |V| do
        (w, u, v, id) ← EXTRACT-MIN(PQ)
        if v ∈ inTree then continue                         // would form a cycle
        add v to inTree
        append (u, v, id, w) to MST ;  cost ← cost + w
        PUSH-EDGES(G, v, inTree, PQ)
    return MST, cost, isConnected = (|inTree| = |V|)

PUSH-EDGES(G, x, inTree, PQ)
    for each edge (x, y) in G[x] do
        if y ∉ inTree then INSERT(PQ, (weight(x, y), x, y, id))
```

## 12. Complexity Analysis

Let V be the number of intersections and E the number of roads. The adjacency list is built once at start-up in O(V + E log E), because each neighbour list is sorted.
This cost is not part of any algorithm below.

| Algorithm | Time Complexity | Space Complexity |
|---|---|---|
| BFS | O(V + E) | O(V) |
| DFS (recursive) | O(V + E) | O(V) |
| Dijkstra (binary heap, lazy deletion) | O((V + E) log V) | O(V + E) |
| Prim (binary heap, lazy deletion) | O(E log V) | O(V + E) |
| Greedy traffic management | O(E log E) | O(E) |

**BFS.** Each vertex is enqueued and dequeued at most once, which is O(V). The inner loop runs once for each adjacency entry; an undirected graph has 2E entries, which is O(E).
The visited set, queue, level and parent dictionaries each hold at most V items, so space is O(V).

**DFS.** `dfs_visit` is called once per reachable vertex, and each call scans its adjacency list once, giving O(V + E).
The recursion depth is at most V, the trace holds at most 2V − 1 events, and the dictionaries hold V items, so space is O(V).

**Dijkstra.** A push happens only on a successful relaxation, so there are at most E + 1 pushes and the same number of pops.
Each heap operation costs O(log(E + 1)). Since E ≤ V², log E ≤ 2 log V, so each is O(log V). Scanning adjacency lists of finalised vertices costs O(V + E).
Total: **O((V + E) log V)**. The distance, previous and finalised structures are O(V); the heap can hold O(E) entries because stale entries are not removed, so space is **O(V + E)**.
(A simple array-based version without a heap would be O(V²); that is not the version implemented.)

**Prim.** An edge (x, y) is pushed when x joins the tree and y is not yet in it, so each undirected edge is pushed at most twice: O(E) pushes and pops, each O(log E) = O(log V).
Adding vertices costs O(V), and V − 1 ≤ E for a connected graph, so total time is **O(E log V)**. Space is **O(V + E)** for `inTree`, the MST list and the heap.

**Greedy.** Computing E scores is O(E), `heapify` is O(E), and E pops cost O(log E) each. Total **O(E log E)**. The heap, road dictionary and result list each store E items, so space is **O(E)**.

For the sample graph (V = 10, E = 17) every algorithm finishes in well under a millisecond. The asymptotic bounds describe how the code would scale on larger graphs.

## 13. Implementation

### 13.1 Project Structure

```
smart-city-traffic/
├── app.py                 Flask server: routes, validation, JSON errors
├── city_graph.py          Load/validate JSON, build adjacency list
├── requirements.txt       Flask
├── algorithms/            bfs.py, dfs.py, dijkstra.py, prim.py, greedy.py, info.py
├── data/city_data.json    Sample city
├── templates/index.html   Single-page interface
├── static/css/style.css   Styles
├── static/js/app.js       fetch() calls, SVG drawing, result rendering
├── tests/                 test_algorithms.py, test_api.py
└── screenshots/           Output screenshots
```

### 13.2 Module Description

| Module | Responsibility |
|---|---|
| `city_graph.py` | `load_city_data()` reads and validates the JSON (unique names and ids, valid endpoints, no self-loops or duplicate roads, positive weights). `build_adjacency_list()` builds the undirected adjacency list and can skip closed roads. `find_edge()` looks up a road between two vertices. |
| `algorithms/bfs.py` | `bfs(graph, start)` – queue-based traversal. |
| `algorithms/dfs.py` | `dfs(graph, start)` and recursive `dfs_visit(...)`. |
| `algorithms/dijkstra.py` | `dijkstra(graph, source, destination, weight_key)`. |
| `algorithms/greedy.py` | `congestion_score()`, `congestion_level()`, `greedy_traffic_management(roads, available_units)`. |
| `algorithms/prim.py` | `prim(graph, start, weight_key)` and `push_edges(...)`. |
| `algorithms/info.py` | Algorithm descriptions for the UI. Complexity strings are imported from the algorithm modules. |
| `app.py` | Loads the city once, defines the API, validates input, converts ∞ to `null` for JSON, and returns friendly JSON errors (400/404/405/500/503). |
| `static/js/app.js` | Section navigation, `fetch()` requests, SVG drawing, highlighting and the BFS/DFS animation. |

### 13.3 Key Implementation Details

- **Determinism.** Neighbour lists are sorted, heap entries include names or ids as tie-breakers, all distances are distinct (unique MST) and all congestion scores are distinct.
- **Edge relaxation (Dijkstra):**
  ```python
  for edge in graph[current]:
      neighbor = edge["neighbor"]
      new_cost = current_cost + edge[weight_key]
      if new_cost < distance[neighbor]:
          distance[neighbor] = new_cost
          previous[neighbor] = current
          heapq.heappush(priority_queue, (new_cost, neighbor))
  ```
- **Cycle avoidance (Prim):** an edge popped from the heap is skipped if its far vertex is already in the tree.
- **Max-heap (Greedy):** `(-score, road_id)` tuples are stored so that `heapq` (a min-heap) returns the highest score first.
- **Error handling.** Invalid or missing names, malformed JSON, invalid metric, unknown closed roads and invalid unit counts return HTTP 400 with a message.
  An unreachable destination returns `found: false` with a message. Missing data returns 503. Unexpected errors are logged on the server and return a generic 500 message without a stack trace.
- **Visualisation.** The SVG uses a 1000 × 620 view box. Roads are `<line>` elements with weight labels, and intersections are `<circle>` elements with names.
  CSS classes highlight path edges, visited nodes, MST edges and congestion levels.

## 14. Screenshots / Output

> The screenshots below were captured from the running application. *[Replace them with your own screenshots if your institute requires it.]*

**Figure 1: Dashboard**
![Dashboard](screenshots/01-dashboard.png)

**Figure 2: City Road Network (graph, road table, adjacency list)**
![City Road Network](screenshots/02-city-network.png)

**Figure 3: Shortest Route — Dijkstra, Central Square → Airport**
![Shortest Route](screenshots/03-shortest-route.png)

**Figure 4: Graph Traversal — BFS from Central Square**
![BFS](screenshots/04-bfs.png)

**Figure 5: Graph Traversal — DFS from Central Square**
![DFS](screenshots/05-dfs.png)

**Figure 6: Traffic Management — Greedy prioritisation with 4 units**
![Traffic Management](screenshots/06-traffic-management.png)

**Figure 7: Network Optimization — Prim's MST**
![Network Optimization](screenshots/07-network-optimization.png)

**Figure 8: Algorithm Comparison**
![Algorithm Comparison](screenshots/08-algorithm-comparison.png)

## 15. Testing

### 15.1 Automated Testing
The project includes **59 automated tests** written with Python's `unittest` module. Run them with `python -m unittest discover tests -v`. All tests pass.

- **Algorithm tests** (`tests/test_algorithms.py`, 32 tests): graph loading and validation; exact BFS/DFS orders; BFS level property; DFS tree and trace consistency;
  Dijkstra results compared with **brute-force enumeration of all simple paths for all 90 ordered pairs** under both weights; path cost equal to the sum of its edges;
  Prim compared with an **independent Kruskal implementation from every start vertex**, V − 1 edges, no cycle; greedy order and allocation; complexity strings in the UI equal to the code docstrings.
- **API tests** (`tests/test_api.py`, 27 tests): every endpoint, invalid input, malformed JSON, missing data (503), unknown routes (404), wrong methods (405) and hidden stack traces (500).

### 15.2 Test Cases

| # | Test Case | Input | Expected Result | Actual Result | Status |
|---:|---|---|---|---|---|
| 1 | Valid Dijkstra route | Central Square → Airport, distance | Path CS → Hospital → University → Airport, 11.2 km | Same path, 11.2 km, 31 min | Pass |
| 2 | Invalid source | source = "Mars" | HTTP 400, friendly message | 400: "Invalid source intersection: 'Mars' is not in this city." | Pass |
| 3 | Invalid destination | destination = "Moon" | HTTP 400, friendly message | 400: "Invalid destination intersection: 'Moon' is not in this city." | Pass |
| 4 | Same source/destination | Hospital → Hospital | Path [Hospital], cost 0, info message | Path [Hospital], cost 0, message shown | Pass |
| 5 | Unreachable destination | CS → Airport with R15, R16 closed | `found = false`, "No route exists" | `found = false`, message shown, Airport distance ∞ | Pass |
| 6 | BFS traversal | start = Central Square | 10 vertices in level order | CS, City Mall, City Park, Hospital, Market, Railway Station, University, Tech Park, Bus Stand, Airport | Pass |
| 7 | DFS traversal | start = Central Square | 10 vertices in depth-first order, 9 backtracks | CS, City Mall, City Park, Railway Station, Market, Bus Stand, Hospital, University, Airport, Tech Park | Pass |
| 8 | Prim MST | start = Central Square | 9 edges, cost 30.8 km, equal to Kruskal | 9 edges, 30.8 km, identical edge set | Pass |
| 9 | Greedy prioritisation | units = 4 | Decreasing scores; top 4 roads get units | R5 (1.30), R10 (1.20), R4 (1.15), R2 (1.10) get units 1–4 | Pass |
| 10 | Valid graph loading | `data/city_data.json` | 10 vertices, 17 edges, symmetric lists | 10 vertices, 34 adjacency entries | Pass |
| 11 | Missing graph data | Missing file / invalid JSON | Friendly error; API 503 | `CityDataError`; 503 JSON | Pass |
| 12 | Malformed API input | Body `{bad`; `metric = "speed"`; `units = abc` | HTTP 400 JSON; server keeps running | 400 JSON in each case | Pass |
| 13 | Road closure reroute | CS → Airport with R10 closed | New shortest path avoiding R10 | CS → City Mall → Tech Park → Airport, 11.3 km | Pass |
| 14 | Travel-time metric | CS → Airport, travelTime | Fastest path | CS → City Mall → Tech Park → Airport, 21 min | Pass |

### 15.3 System Testing
The Flask server was started and every endpoint was exercised over HTTP. The complete demonstration flow (dashboard → network → Dijkstra → BFS → DFS → greedy → MST → comparison)
was run in headless Chrome. The browser console showed no JavaScript errors, and the Flask terminal showed no server errors. The page was also checked at phone width (400 px) for horizontal overflow.

## 16. Results

1. **Shortest route (distance).** Central Square → Hospital → University → Airport = **11.2 km** (31 min).
   Dijkstra finalised vertices in the order Central Square (0), City Park (3.1), City Mall (3.3), Hospital (3.4), Market (3.8), Railway Station (5.1),
   University (6.4), Bus Stand (6.7), Tech Park (7.2), Airport (11.2). The 3-road route beats the 2-road route through University (11.6 km),
   which shows that the fewest roads is not always the shortest distance.
2. **Shortest route (travel time).** Central Square → City Mall → Tech Park → Airport = **21 min** (11.3 km): a different weight gives a different optimal route.
3. **BFS** from Central Square visits the 6 neighbours at level 1, then Tech Park, Bus Stand and Airport at level 2.
   **DFS** goes 9 levels deep: Central Square → City Mall → City Park → Railway Station → Market → Bus Stand → Hospital → University → Airport → Tech Park.
4. **Greedy traffic management.** 4 roads are over capacity (score > 1.00): R5 Market – Bus Stand (1.30), R10 Central Square – Hospital (1.20), R4 Market – Central Square (1.15)
   and R2 Railway Station – Market (1.10). With 4 units, exactly these roads receive units, in that order.
5. **Prim's MST.** 9 edges (V − 1): R7, R9, R10, R12, R6, R5, R2, R13, R16, total **30.8 km**. The result is the same from every start vertex.
6. **Theoretical network optimization.** Original 68.5 km − MST 30.8 km = **37.7 km saving (55.04%)**.
7. **MST vs shortest path.** Market → Central Square is 3.8 km by Dijkstra but 9.9 km using only MST roads.

## 17. Advantages

- Algorithms are transparent and written from scratch, so they are easy to explain.
- One graph model supports traversal, shortest path, greedy prioritisation and MST.
- Deterministic, repeatable results that are verified by automated tests.
- Complexity analysis matches the actual implementation and is shown in the interface.
- Lightweight: one dependency (Flask), no database, no internet connection needed.
- Visual output helps explain each algorithm during demonstration.
- Robust input validation with friendly error messages.

## 18. Limitations

- Uses fixed, fictional data. There is no real map, GPS or live traffic.
- Traffic values are static, and the greedy model is simplified (one unit per road, independent roads).
- The graph layout is conceptual, not geographically accurate.
- Recursive DFS is limited by Python's recursion depth on very large graphs.
- Dijkstra requires non-negative weights.
- Runs on Flask's development server, intended only for local demonstration.

## 19. Future Scope

- Editing intersections and roads from the interface.
- Additional algorithms for comparison: Bellman-Ford, Floyd-Warshall, Kruskal and A*.
- Time-dependent travel times (peak and off-peak hours).
- Step-by-step animation of Dijkstra relaxations and Prim edge selection.
- Larger generated graphs with empirical running-time measurement.

## 20. Conclusion

The Smart City Traffic Management System shows that common urban transport problems can be modelled as graph problems and solved with standard DAA techniques.
BFS and DFS explore the road network, Dijkstra's algorithm finds optimal routes by distance or time, a greedy strategy prioritises congested roads,
and Prim's algorithm gives a minimum-cost network that connects every intersection. Each algorithm was implemented from scratch, analysed for time and space complexity
based on the actual code, and verified with automated tests, including comparison with brute-force search and Kruskal's algorithm.
The project meets its objectives as a simple, correct and demonstrable application of Design and Analysis of Algorithms concepts.

## 21. References

1. T. H. Cormen, C. E. Leiserson, R. L. Rivest and C. Stein, *Introduction to Algorithms*, 3rd ed., MIT Press, 2009. (Graph representation, BFS, DFS, Dijkstra, Prim, greedy algorithms.)
2. E. W. Dijkstra, "A note on two problems in connexion with graphs," *Numerische Mathematik*, vol. 1, pp. 269–271, 1959.
3. R. C. Prim, "Shortest connection networks and some generalizations," *Bell System Technical Journal*, vol. 36, no. 6, pp. 1389–1401, 1957.
4. Python Software Foundation, "heapq — Heap queue algorithm," Python 3 documentation. https://docs.python.org/3/library/heapq.html
5. Python Software Foundation, "collections — deque," Python 3 documentation. https://docs.python.org/3/library/collections.html#collections.deque
6. Pallets Projects, *Flask Documentation*. https://flask.palletsprojects.com/
7. MDN Web Docs, "SVG: Scalable Vector Graphics." https://developer.mozilla.org/en-US/docs/Web/SVG

*[Add your prescribed course textbook(s) here if your department requires it.]*
