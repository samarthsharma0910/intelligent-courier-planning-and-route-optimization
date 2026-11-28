"""
Dijkstra's shortest-path algorithm using a min-heap (heapq).

The road network is a weighted adjacency list:
    {
        "A": [("B", 4), ("C", 2)],
        "B": [("A", 4), ("C", 1), ("D", 5)],
        ...
    }

Supports:
- shortest distances from a source node
- path reconstruction via a predecessor dictionary
- rejection of negative edge weights
- handling of unreachable nodes (distance = infinity)
"""

import heapq
import time

INF = float("inf")


def validate_graph(graph):
    """Reject the graph if any edge weight is negative."""
    for node, edges in graph.items():
        for neighbour, weight in edges:
            if neighbour not in graph:
                raise ValueError(f"Road from {node} leads to unknown location {neighbour}")
            if weight < 0:
                raise ValueError(
                    f"Negative edge weight {weight} from {node} to {neighbour}"
                )


def dijkstra(graph, source):
    """Run Dijkstra from source.

    Returns:
        distances: dict mapping node -> shortest distance from source
        predecessors: dict mapping node -> previous node on shortest path
        execution_time: seconds taken
    """
    validate_graph(graph)

    if source not in graph:
        raise ValueError(f"Source node '{source}' does not exist in the graph")

    start = time.perf_counter()

    distances = {node: INF for node in graph}
    predecessors = {node: None for node in graph}
    distances[source] = 0

    # Min-heap of (distance, node)
    heap = [(0, source)]
    finalized = set()

    while heap:
        current_dist, node = heapq.heappop(heap)

        if node in finalized:
            continue
        finalized.add(node)

        for neighbour, weight in graph.get(node, []):
            if neighbour in finalized:
                continue
            new_dist = current_dist + weight
            if new_dist < distances[neighbour]:
                distances[neighbour] = new_dist
                predecessors[neighbour] = node
                heapq.heappush(heap, (new_dist, neighbour))

    end = time.perf_counter()

    return {
        "distances": distances,
        "predecessors": predecessors,
        "execution_time": end - start,
    }


def reconstruct_path(predecessors, source, target):
    """Reconstruct the shortest path from source to target using predecessors.

    Returns a list of nodes from source to target, or None if unreachable.
    """
    if predecessors.get(target) is None and target != source:
        return None

    path = []
    current = target
    while current is not None:
        path.append(current)
        current = predecessors.get(current)
    path.reverse()

    if not path or path[0] != source:
        return None
    return path


def build_distance_matrix(graph, nodes):
    """Run Dijkstra from every node in `nodes` and build a distance matrix.

    Returns:
        matrix: dict of dicts, matrix[u][v] = shortest distance u -> v
        all_predecessors: dict of predecessors per source node
        total_time: total seconds spent running Dijkstra
    """
    matrix = {}
    all_predecessors = {}
    total_time = 0.0

    for source in nodes:
        result = dijkstra(graph, source)
        matrix[source] = result["distances"]
        all_predecessors[source] = result["predecessors"]
        total_time += result["execution_time"]

    return {
        "matrix": matrix,
        "predecessors": all_predecessors,
        "execution_time": total_time,
    }
