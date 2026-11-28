"""
Nearest Neighbour heuristic for the Travelling Salesman Problem.

Starting from the depot, repeatedly jump to the nearest unvisited delivery
location until all locations are visited, then return to the depot.

This is an approximation technique: it produces a valid route quickly but
does not guarantee the optimal TSP route.

The distance matrix and predecessor maps come from Dijkstra's algorithm.
"""

import time


def nearest_neighbour(depot, locations, distance_matrix, predecessors):
    """Build an approximate delivery route.

    Args:
        depot: starting and ending node id
        locations: list of delivery location node ids
        distance_matrix: dict of dicts from Dijkstra (matrix[u][v] = distance)
        predecessors: dict of dicts from Dijkstra (predecessors[u][v] = parent)

    Returns a dict with:
        - route: ordered list of location ids (depot excluded at ends)
        - full_route: ordered list including depot at start and end
        - expanded_path: list of road segments [{from, to, distance}]
        - legs: stop-to-stop hops [{from, to, path, distance}]
        - total_distance: total route distance
        - unreachable: list of locations that could not be reached
        - execution_time: seconds taken
    """
    start = time.perf_counter()

    unvisited = set(locations)
    route = []
    expanded_path = []
    legs = []  # one entry per stop-to-stop hop, with the roads used
    total_distance = 0
    unreachable = []

    current = depot

    def travel(source, target, path):
        """Record the roads used to go from source to target."""
        # `source` is a Dijkstra source, so its matrix row holds the distance
        # to every node on the path. A road's length is the difference between
        # the distances at its two ends. This also works for roads that pass
        # through junctions which are not delivery stops.
        row = distance_matrix[source]
        for u, v in zip(path, path[1:]):
            expanded_path.append({"from": u, "to": v, "distance": row[v] - row[u]})
        legs.append({
            "from": source,
            "to": target,
            "path": path,
            "distance": row[target],
        })
        return row[target]

    while unvisited:
        nearest = None
        nearest_dist = float("inf")

        # sorted() makes ties come out the same way on every run
        for location in sorted(unvisited):
            dist = distance_matrix.get(current, {}).get(location, float("inf"))
            if dist < nearest_dist:
                nearest_dist = dist
                nearest = location

        if nearest is None:
            # Remaining locations are unreachable from the current node.
            unreachable.extend(sorted(unvisited))
            break

        segment_path = reconstruct_path(
            predecessors.get(current, {}), current, nearest
        )
        if segment_path is None:
            unreachable.append(nearest)
            unvisited.discard(nearest)
            continue

        total_distance += travel(current, nearest, segment_path)
        route.append(nearest)
        current = nearest
        unvisited.discard(nearest)

    # Return to the depot if we visited at least one location.
    if route:
        segment_path = reconstruct_path(
            predecessors.get(current, {}), current, depot
        )
        if segment_path is None:
            unreachable.append("depot (return)")
        else:
            total_distance += travel(current, depot, segment_path)

    full_route = [depot] + route + [depot] if route else [depot]

    end = time.perf_counter()

    return {
        "route": route,
        "full_route": full_route,
        "expanded_path": expanded_path,
        "legs": legs,
        "total_distance": total_distance,
        "unreachable": unreachable,
        "execution_time": end - start,
    }


def reconstruct_path(predecessors, source, target):
    """Reconstruct the node path from source to target.

    Returns a list of nodes [source, ..., target] or None if unreachable.
    """
    if source == target:
        return [source]

    if predecessors.get(target) is None:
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
