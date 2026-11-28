"""
Central courier planning service.

Integrates the four DAA algorithms into one delivery planning workflow:

1. Load parcels and road network
2. Merge Sort - prioritise parcels by urgency
3. 0/1 Knapsack (DP) - select parcels within vehicle capacity
4. Dijkstra - shortest paths and distance matrix between stops
5. Nearest Neighbour - approximate delivery route back to depot
"""

from algorithms.sorting import prioritize_parcels
from algorithms.knapsack import knapsack, PRIORITY_MAP
from algorithms.dijkstra import build_distance_matrix, validate_graph
from algorithms.tsp import nearest_neighbour
from utils.data_loader import load_parcels, load_road_network


def validate_input(depot, parcels, graph):
    """Check the input up front so bad data gives a clear error."""
    if depot not in graph:
        raise ValueError(f"Depot '{depot}' does not exist in the road network")

    seen_ids = set()
    for parcel in parcels:
        for field in ("id", "weight", "priority", "location"):
            if field not in parcel:
                raise ValueError(f"A parcel is missing the '{field}' field")
        if parcel["id"] in seen_ids:
            raise ValueError(f"Duplicate parcel ID: {parcel['id']}")
        seen_ids.add(parcel["id"])
        if parcel["priority"] not in PRIORITY_MAP:
            raise ValueError(f"Parcel {parcel['id']} has an invalid priority")
        if parcel["location"] not in graph:
            raise ValueError(
                f"Parcel {parcel['id']} has an unknown location '{parcel['location']}'"
            )


def plan_delivery(capacity, depot, parcels=None, road_network=None):
    """Run the complete courier planning workflow.

    Args:
        capacity: vehicle capacity in kg (int)
        depot: depot node id (str)
        parcels: optional list of parcel dicts (loads from file if None)
        road_network: optional adjacency list dict (loads from file if None)

    Returns a dict with every intermediate and final result of the workflow.
    """
    capacity = int(capacity)
    if capacity < 0:
        raise ValueError("Vehicle capacity cannot be negative")

    if parcels is None:
        parcels = load_parcels()
    if road_network is None:
        road_network = load_road_network()

    # Convert JSON edge lists [["A", 5], ...] into tuples expected by Dijkstra.
    graph = {}
    for node, edges in road_network.items():
        graph[node] = [(e[0], e[1]) for e in edges]

    validate_graph(graph)
    validate_input(depot, parcels, graph)

    # Step 1: Merge Sort - prioritise parcels
    sort_result = prioritize_parcels(parcels)
    sorted_parcels = sort_result["sorted_parcels"]
    sort_time = sort_result["execution_time"]

    # Step 2: Knapsack DP - select parcels within capacity
    knapsack_result = knapsack(sorted_parcels, capacity)
    selected = knapsack_result["selected"]
    pending = knapsack_result["pending"]

    # Step 3: Extract unique delivery locations from selected parcels.
    selected_locations = []
    seen = set()
    for parcel in selected:
        loc = parcel["location"]
        if loc != depot and loc not in seen:
            seen.add(loc)
            selected_locations.append(loc)

    # Step 4 & 5: Dijkstra distance matrix + Nearest Neighbour route
    route_result = {
        "route": [],
        "full_route": [depot],
        "expanded_path": [],
        "legs": [],
        "total_distance": 0,
        "unreachable": [],
    }
    distance_matrix = {}
    dijkstra_time = 0
    tsp_time = 0

    # With nothing to deliver outside the depot the vehicle does not move.
    if selected_locations:
        matrix_result = build_distance_matrix(
            graph, [depot] + selected_locations
        )
        distance_matrix = matrix_result["matrix"]
        dijkstra_time = matrix_result["execution_time"]

        route_result = nearest_neighbour(
            depot, selected_locations, distance_matrix,
            matrix_result["predecessors"],
        )
        tsp_time = route_result["execution_time"]

        if route_result["unreachable"]:
            raise ValueError(
                "No valid round trip. Unreachable: "
                + ", ".join(route_result["unreachable"])
            )

    return {
        "depot": depot,
        "capacity": capacity,
        "sorted_parcels": sorted_parcels,
        "selected_parcels": selected,
        "pending_parcels": pending,
        "dp_table": knapsack_result["dp_table"],
        "total_packed_weight": knapsack_result["total_weight"],
        "remaining_capacity": knapsack_result["remaining_capacity"],
        "total_priority_value": knapsack_result["total_value"],
        "selected_locations": selected_locations,
        "distance_matrix": distance_matrix,
        "ordered_delivery_locations": route_result["route"],
        "full_route": route_result["full_route"],
        "expanded_road_path": route_result["expanded_path"],
        "route_legs": route_result["legs"],
        "total_route_distance": route_result["total_distance"],
        "unreachable_locations": route_result["unreachable"],
        "execution_times": {
            "merge_sort": sort_time,
            "knapsack": knapsack_result["execution_time"],
            "dijkstra": dijkstra_time,
            "nearest_neighbour": tsp_time,
        },
    }
