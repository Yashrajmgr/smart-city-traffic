# Viva Questions and Answers

**Smart City Traffic Management System — DAA Lab Mini Project**

Short answers you can speak in 20–40 seconds. Numbers refer to the sample city in this project
(V = 10 intersections, E = 17 roads).

---

## A. Project and Graph Basics

### 1. What is your project about?
It models a city's road network as a weighted graph. On that graph I run five algorithms I wrote myself:
BFS and DFS for traversal, Dijkstra for the shortest route, a greedy method for traffic prioritisation, and Prim's algorithm for a minimum spanning tree.
The backend is Flask; the frontend is HTML, CSS, JavaScript and SVG.

### 2. What is a graph?
A graph G = (V, E) is a set of vertices connected by edges. Here the vertices are intersections and the edges are roads.

### 3. What is a weighted graph?
It is a graph where every edge has a value called a weight, such as a cost or distance. My roads have distance in km and travel time in minutes, and either can be used as the weight.

### 4. Why did you model roads as a graph?
A road network *is* a set of places joined by connections, so a graph fits it naturally.
Once it is a graph, route finding, exploration and network design become standard graph problems with known, efficient algorithms.

### 5. Is your graph directed or undirected?
Undirected. I assume every road is two-way, so each road is stored in both intersections' adjacency lists.

### 6. How is the graph stored? Why an adjacency list?
As a Python dictionary: each intersection maps to a list of its neighbours with road id, distance and time.
An adjacency list uses O(V + E) memory and lets me loop over only the real neighbours. That is why BFS and DFS run in O(V + E).
An adjacency matrix would need O(V²) space and O(V) time to scan one vertex's neighbours.

### 7. Why are your BFS and DFS outputs always the same?
When the graph is built, each neighbour list is sorted alphabetically once. The data is fixed, and ties in the heaps are broken by name or road id. So every run gives the same result.

## B. BFS and DFS

### 8. What is BFS and how does it work?
Breadth-First Search explores level by level using a queue.
I mark the start as visited and enqueue it. Then I repeatedly dequeue a vertex, record it, and enqueue its unvisited neighbours.
From Central Square it first visits all six direct neighbours (level 1), then Tech Park, Bus Stand and Airport (level 2).

### 9. What is DFS and how does it work?
Depth-First Search goes as deep as possible along one path before trying another. I wrote it recursively:
visit a vertex, then call DFS on the first unvisited neighbour. From Central Square it goes City Mall → City Park → Railway Station → Market, and so on, deeper and deeper.

### 10. What is backtracking in DFS?
When a vertex has no unvisited neighbours left, its recursive call ends and control returns to the vertex we came from. That return is backtracking.
My DFS page shows a trace with 10 visits and 9 backtracks.

### 11. What is the difference between BFS and DFS?
BFS uses a queue (FIFO) and goes level by level. It finds the path with the fewest edges in an unweighted graph.
DFS uses a stack, or recursion, and goes deep first with backtracking. It is useful for connectivity, cycle detection and topological sort.
Both take O(V + E) time.

### 12. Why is the time complexity of BFS and DFS O(V + E)?
Each vertex is visited once, which is O(V).
For each vertex we scan its adjacency list once. In an undirected graph all the lists together have 2E entries, which is O(E).
The space is O(V) for the visited set and the queue or recursion stack.

## C. Dijkstra's Algorithm

### 13. Why did you use Dijkstra for the shortest route?
The roads have different weights, so BFS's "fewest roads" answer is not the shortest distance.
Dijkstra finds minimum-cost paths when all weights are non-negative, and distances and times are always positive.

### 14. Explain how Dijkstra works.
1. Set every distance to infinity and the source distance to 0.
2. Put the source in a min-priority queue.
3. Pop the vertex with the smallest distance. Its distance is now final.
4. Relax all its edges.
5. Repeat until the queue is empty.
6. Follow the previous pointers back from the destination to rebuild the path.

For Central Square to Airport by distance I get Central Square → Hospital → University → Airport = 11.2 km.

### 15. What is edge relaxation?
For an edge u → v with weight w, if dist[u] + w < dist[v], a shorter way to reach v has been found.
So I update dist[v] = dist[u] + w and set previous[v] = u. That check-and-update step is relaxation.

### 16. Why use a priority queue? What are stale entries?
The priority queue gives the minimum-distance vertex in O(log V) instead of scanning all vertices in O(V).
Python's heapq cannot decrease a key, so when a distance improves I simply push a new entry.
Old entries left in the heap are "stale". When one is popped for a vertex that is already final, I skip it. This is called lazy deletion.

### 17. What is the complexity of your Dijkstra?
Time is O((V + E) log V). Every successful relaxation pushes one entry, so there are at most E + 1 pushes and pops.
Each costs O(log E), which equals O(log V) because E ≤ V². Scanning the adjacency lists adds O(V + E).
Space is O(V + E): the distance and previous tables are O(V), and the heap can hold O(E) stale entries.

### 18. What happens with negative edge weights?
Dijkstra can give wrong answers. Once a vertex is final, a negative edge found later could still make it cheaper, but Dijkstra never revisits it.
For negative weights we use Bellman-Ford. My data validation rejects zero or negative distances and times.

### 19. How do you handle disconnected graphs or unreachable destinations?
If the destination's distance is still infinity after Dijkstra finishes, no route exists. The app then shows "No route exists" instead of an error.
You can see this by closing roads R15 and R16, which cuts off the Airport.
For Prim, if the tree cannot reach every vertex, `is_connected` is false and a message is shown.
Invalid names return a friendly HTTP 400 message.

## D. Greedy Method

### 20. What is a greedy algorithm?
A greedy algorithm builds a solution step by step. At each step it takes the choice that looks best right now, the locally optimal choice, and never goes back on it.
It is fast and simple, but it gives the global optimum only for problems with the greedy-choice property.

### 21. Why is your traffic module greedy?
Each road gets a congestion score = traffic level ÷ capacity. At every step the algorithm takes the unconsidered road with the highest score and gives it a traffic-control unit if one is left.
It never reconsiders earlier choices. With 4 units it picks R5 (1.30), R10 (1.20), R4 (1.15) and R2 (1.10).

### 22. Is the greedy traffic result optimal?
Only inside my simplified model, where each road needs exactly one unit and roads are independent. Then taking the K highest scores maximises the total score covered.
Real traffic changes over time and roads affect each other, so this is a demonstration of the greedy approach, not a real traffic-control optimum.

### 23. Are Dijkstra and Prim also greedy?
Yes. Dijkstra always finalises the closest unfinished vertex, and Prim always adds the cheapest edge leaving the tree.
For those two, the greedy choice is proven to give an optimal answer.

## E. Minimum Spanning Tree and Prim's Algorithm

### 24. What is a minimum spanning tree?
A spanning tree connects all V vertices using exactly V − 1 edges and has no cycles. A minimum spanning tree is the one with the smallest total edge weight.
In my city the MST has 9 edges with a total of 30.8 km, compared with 68.5 km for all roads.

### 25. Explain Prim's algorithm.
Start with one vertex in the tree and push its edges into a min-heap.
Pop the cheapest edge. If its other end is already in the tree, skip it, because it would make a cycle. Otherwise add the edge and the new vertex, then push the new vertex's outgoing edges.
Repeat until all vertices are in the tree.
Time is O(E log V) and space is O(V + E).

### 26. What is the difference between Prim and Kruskal?
Prim grows a single tree from a start vertex using a priority queue of edges that cross from the tree to the rest of the graph.
Kruskal sorts all edges first and adds them in order, using union-find to avoid cycles, so it grows a forest that merges into one tree.
Kruskal is O(E log E). Both give a minimum spanning tree.

### 27. Why did you choose Prim?
My graph is already an adjacency list and I already use a heap for Dijkstra. Prim works directly on that structure, and its code looks very similar to Dijkstra's, which makes the two easy to compare.
In my tests I still checked Prim's result against a separate Kruskal implementation.

### 28. Why does the MST have exactly V − 1 edges? Is it unique?
Any tree on V vertices has V − 1 edges: fewer cannot connect everything, and more would create a cycle.
My MST is unique because all 17 road distances are different. That is why starting Prim from any intersection gives the same 9 edges; only the order changes.

### 29. What is the difference between shortest path and MST?
Shortest path minimises the cost between one pair of vertices. MST minimises the total cost of connecting all vertices.
They solve different problems, so their answers can differ.

### 30. Why is the MST not necessarily the shortest route? Give an example.
The MST only cares about total cost, so it may drop a direct road.
In my city the direct Market – Central Square road (3.8 km) is not in the MST. Using only MST roads, Market → Bus Stand → Hospital → Central Square is 9.9 km, while Dijkstra finds 3.8 km.

## F. Complexity, Design Choices and Limitations

### 31. Summarise the time and space complexity of all your algorithms.
- BFS: O(V + E) time, O(V) space
- DFS: O(V + E) time, O(V) space
- Dijkstra with heapq: O((V + E) log V) time, O(V + E) space
- Prim with heapq: O(E log V) time, O(V + E) space
- Greedy: O(E log E) time, O(E) space

The same values are in the code comments, the UI and the README, and a test checks they match.

### 32. What does space complexity mean in your project?
It is the extra memory the algorithm uses as the input grows, apart from the input graph itself.
For example, BFS needs the visited set and the queue, which is O(V). Dijkstra's heap may hold up to O(E) entries.

### 33. Why didn't you use Google Maps or real-time traffic data?
This is a DAA project. The goal is to implement and analyse the algorithms myself on data I control.
External map APIs hide the algorithms, need API keys, and give changing results. A fixed fictional city gives deterministic outputs that I can verify by hand and in tests.

### 34. Why no NetworkX or other graph library?
A library would hide the logic I am supposed to demonstrate. I only used Python's `deque` as a queue and `heapq` as a binary heap. Every algorithm step is in my own code.

### 35. How did you test the project?
I wrote 59 unittest tests. They include:
- expected outputs for each algorithm
- Dijkstra compared with brute force over every source–destination pair
- Prim compared with Kruskal from every start vertex
- invalid input, unreachable routes, malformed JSON and missing data file
- every API endpoint

I also ran the app in a browser and checked there were no console or server errors.

### 36. What are the limitations of your project?
- The data is fixed and fictional, with no real traffic.
- The greedy model is simplified.
- The layout is not geographic.
- The recursive DFS would hit Python's recursion limit on very large graphs.
- Dijkstra needs non-negative weights.
- It runs on the Flask development server, meant for local demos.

### 37. What future improvements are possible?
- Edit the graph from the UI.
- Add Bellman-Ford, Floyd-Warshall, Kruskal and A* for comparison.
- Use time-dependent travel times, such as peak hours.
- Animate Dijkstra relaxations step by step.
- Test on larger generated graphs and measure running time.
