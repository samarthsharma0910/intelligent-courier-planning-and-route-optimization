"""
0/1 Knapsack implemented with dynamic programming.

Objective: pick the combination of parcels that maximises total priority
value without exceeding the vehicle capacity.

Parcel priority is used as the item value:
    High = 3, Medium = 2, Low = 1

The full DP table is built and the selected parcels are reconstructed
by backtracking through the table.
"""

import time

PRIORITY_MAP = {
    "High": 3,
    "Medium": 2,
    "Low": 1,
}


def knapsack(parcels, capacity):
    """Solve the 0/1 knapsack problem for the given parcels and capacity.

    Returns a dict with:
        - dp_table: the full (n+1) x (capacity+1) DP table
        - selected: list of selected parcel dicts
        - pending: list of parcels not selected
        - total_weight: total weight of selected parcels
        - remaining_capacity: capacity - total_weight
        - total_value: total priority value of selected parcels
        - execution_time: seconds taken to run the algorithm
    """
    start = time.perf_counter()

    # Work on a copy so the caller's list is not mutated.
    items = list(parcels)
    n = len(items)
    W = int(capacity)

    # The DP table is indexed by weight, so weights must be whole numbers.
    # int() alone would turn 2.7 into 2 and could overload the vehicle.
    for item in items:
        weight = item.get("weight")
        if (isinstance(weight, bool) or not isinstance(weight, (int, float))
                or weight != int(weight) or weight < 0):
            raise ValueError(
                f"Parcel {item.get('id')} needs a non-negative whole-number "
                f"weight, got {weight!r}"
            )

    # dp[i][w] = max value using first i parcels with capacity w
    dp = [[0] * (W + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        weight = int(items[i - 1]["weight"])
        value = PRIORITY_MAP.get(str(items[i - 1].get("priority", "Low")), 1)
        for w in range(W + 1):
            if weight <= w:
                take = dp[i - 1][w - weight] + value
                skip = dp[i - 1][w]
                dp[i][w] = take if take > skip else skip
            else:
                dp[i][w] = dp[i - 1][w]

    # Backtrack to reconstruct which parcels were selected.
    selected_indices = []
    w = W
    for i in range(n, 0, -1):
        if dp[i][w] != dp[i - 1][w]:
            selected_indices.append(i - 1)
            w -= int(items[i - 1]["weight"])

    selected_indices.reverse()
    selected = [items[i] for i in selected_indices]
    selected_ids = {item["id"] for item in selected}
    pending = [item for item in items if item["id"] not in selected_ids]

    total_weight = sum(int(item.get("weight", 0)) for item in selected)
    total_value = sum(
        PRIORITY_MAP.get(str(item.get("priority", "Low")), 1) for item in selected
    )

    end = time.perf_counter()

    return {
        "dp_table": dp,
        "selected": selected,
        "pending": pending,
        "total_weight": total_weight,
        "remaining_capacity": W - total_weight,
        "total_value": total_value,
        "execution_time": end - start,
    }
