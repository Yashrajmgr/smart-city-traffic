"""
Greedy Traffic Management (priority allocation)
-----------------------------------------------
Problem (simplified model):
    The city has a limited number of traffic-control units (e.g. traffic police teams).
    One unit can be sent to one road. Which roads should get attention first?

Priority rule (congestion score = volume-to-capacity ratio):
    congestion_score = trafficLevel / capacity
    score > 1.0 means the road carries more vehicles than it was designed for.

Greedy strategy:
    1. Calculate the congestion score of every road.
    2. Select the road with the HIGHEST score that has not been considered yet
       (the locally best choice).
    3. If a unit is still available, allocate it to that road.
    4. Repeat until every road has been considered.

Note: in this simple model (each road needs exactly one unit, roads are independent),
picking the highest scores first maximises the total congestion score covered.
Real traffic is dynamic and roads affect each other, so this is a demonstration of
the GREEDY APPROACH, not a globally optimal real-world traffic-control system.

Time complexity  : O(E log E)
    Scores are computed in O(E), heapify builds the max-heap in O(E), and E pops
    cost O(log E) each.
Space complexity : O(E)
    The heap, the road lookup dictionary and the result list each hold E items.
"""

import heapq

TIME_COMPLEXITY = "O(E log E)"
SPACE_COMPLEXITY = "O(E)"


def congestion_score(road):
    """Volume-to-capacity ratio of one road."""
    return road["trafficLevel"] / road["capacity"]


def congestion_level(score):
    """Convert a score into a readable label."""
    if score > 1.0:
        return "Severe"      # over capacity
    if score >= 0.8:
        return "Heavy"
    if score >= 0.5:
        return "Moderate"
    return "Light"


def greedy_traffic_management(roads, available_units):
    """
    roads           : list of road dictionaries (needs id, trafficLevel, capacity)
    available_units : number of traffic-control units that can be allocated (0 or more)

    Returns a dictionary:
        selection_order : roads in greedy order, each with score and assigned unit (or None)
        units_used      : number of units allocated
        units_left      : units that were not needed
    """
    if not isinstance(available_units, int) or available_units < 0:
        raise ValueError("available_units must be a whole number that is 0 or more.")

    roads_by_id = {}
    max_heap = []

    # Step 1: calculate the priority (congestion score) of every road.
    for road in roads:
        score = congestion_score(road)
        roads_by_id[road["id"]] = road
        # heapq is a MIN-heap, so store -score to pop the HIGHEST score first.
        # The road id breaks ties, so the order is always the same.
        max_heap.append((-score, road["id"]))

    heapq.heapify(max_heap)

    selection_order = []
    units_left = available_units

    # Step 4: continue until every road has been considered.
    while len(max_heap) > 0:
        # Step 2: greedy choice - the road with the highest remaining score.
        negative_score, road_id = heapq.heappop(max_heap)
        road = roads_by_id[road_id]
        score = -negative_score

        # Step 3: allocate a unit if one is still available.
        assigned_unit = None
        if units_left > 0:
            assigned_unit = available_units - units_left + 1     # unit number 1, 2, 3, ...
            units_left = units_left - 1

        selection_order.append({
            "road_id": road_id,
            "source": road["source"],
            "destination": road["destination"],
            "trafficLevel": road["trafficLevel"],
            "capacity": road["capacity"],
            "score": score,
            "level": congestion_level(score),
            "assigned_unit": assigned_unit,
        })

    return {
        "selection_order": selection_order,
        "units_used": available_units - units_left,
        "units_left": units_left,
    }
