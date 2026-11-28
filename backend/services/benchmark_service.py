"""
Performance benchmarking for the courier planning algorithms.

Generates datasets of different sizes, runs the full planning workflow,
measures execution time with time.perf_counter(), repeats each test,
averages the results and writes them to performance/runtime_results.csv.
Charts are drawn with Matplotlib into performance/charts/.

Run from the backend folder:  python -m services.benchmark_service
"""

import csv
import os
import random
from datetime import datetime, timedelta

import matplotlib
matplotlib.use("Agg")  # draw to files, no window needed
import matplotlib.pyplot as plt

from services.courier_service import plan_delivery

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RESULTS_DIR = os.path.join(PROJECT_ROOT, "performance")
CSV_PATH = os.path.join(RESULTS_DIR, "runtime_results.csv")
CHARTS_DIR = os.path.join(RESULTS_DIR, "charts")

ALGORITHMS = [
    ("merge_sort", "Merge Sort"),
    ("knapsack", "Knapsack DP"),
    ("dijkstra", "Dijkstra"),
    ("nearest_neighbour", "Nearest Neighbour"),
]

DATASETS = [
    {"name": "Small", "parcels": 10, "locations": 5, "edges": 10},
    {"name": "Medium", "parcels": 100, "locations": 20, "edges": 50},
    {"name": "Large", "parcels": 500, "locations": 50, "edges": 150},
    {"name": "Extra Large", "parcels": 1000, "locations": 100, "edges": 300},
]

REPEATS = 5
SEED = 42  # same generated data on every run
VEHICLE_CAPACITY = 50
DEPOT = "DEPOT"


def generate_road_network(num_locations, num_edges):
    """Generate a connected, non-negative weighted road network.

    Nodes are DEPOT plus L1..Ln. The ring DEPOT-L1-...-Ln-DEPOT guarantees
    connectivity, then random extra edges are added up to num_edges.
    """
    locations = [f"L{i}" for i in range(1, num_locations + 1)]
    all_nodes = [DEPOT] + locations
    graph = {node: [] for node in all_nodes}

    def add_edge(u, v, weight):
        graph[u].append([v, weight])
        graph[v].append([u, weight])

    # Ring to guarantee connectivity.
    prev = DEPOT
    for loc in locations:
        add_edge(prev, loc, random.randint(1, 10))
        prev = loc
    add_edge(prev, DEPOT, random.randint(1, 10))

    existing = set()
    for u in all_nodes:
        for v, _ in graph[u]:
            existing.add(tuple(sorted((u, v))))

    # Add random extra edges until we reach roughly num_edges.
    attempts = 0
    while len(existing) < num_edges and attempts < num_edges * 10:
        attempts += 1
        u = random.choice(all_nodes)
        v = random.choice(all_nodes)
        if u == v:
            continue
        key = tuple(sorted((u, v)))
        if key in existing:
            continue
        add_edge(u, v, random.randint(1, 15))
        existing.add(key)

    return graph, locations


def generate_parcels(num_parcels, locations):
    """Generate random parcel data."""
    priorities = ["High", "Medium", "Low"]
    parcels = []
    base = datetime(2026, 12, 10, 8, 0)
    for i in range(num_parcels):
        pid = f"B{i + 1:04d}"
        weight = random.randint(1, 10)
        priority = random.choice(priorities)
        deadline = base + timedelta(minutes=random.randint(0, 720))
        location = random.choice(locations)
        parcels.append({
            "id": pid,
            "weight": weight,
            "priority": priority,
            "deadline": deadline.strftime("%Y-%m-%d %H:%M"),
            "location": location,
        })
    return parcels


def run_benchmark(dataset, repeats=REPEATS):
    """Run the planning workflow `repeats` times and return averaged times."""
    random.seed(SEED)
    graph, locations = generate_road_network(
        dataset["locations"], dataset["edges"]
    )
    parcels = generate_parcels(dataset["parcels"], locations)

    totals = {
        "merge_sort": 0.0,
        "knapsack": 0.0,
        "dijkstra": 0.0,
        "nearest_neighbour": 0.0,
    }

    for _ in range(repeats):
        result = plan_delivery(
            VEHICLE_CAPACITY, DEPOT, parcels, graph
        )
        times = result["execution_times"]
        totals["merge_sort"] += times["merge_sort"]
        totals["knapsack"] += times["knapsack"]
        totals["dijkstra"] += times["dijkstra"]
        totals["nearest_neighbour"] += times["nearest_neighbour"]

    averages = {key: value / repeats for key, value in totals.items()}
    return {
        "dataset": dataset["name"],
        "parcels": dataset["parcels"],
        "locations": dataset["locations"],
        "edges": dataset["edges"],
        "capacity": VEHICLE_CAPACITY,
        "stops": len(result["ordered_delivery_locations"]),
        "merge_sort": averages["merge_sort"],
        "knapsack": averages["knapsack"],
        "dijkstra": averages["dijkstra"],
        "nearest_neighbour": averages["nearest_neighbour"],
        "total": sum(averages.values()),
    }


def run_all_benchmarks():
    """Run benchmarks for all dataset sizes and save results to CSV."""
    os.makedirs(RESULTS_DIR, exist_ok=True)
    results = []
    for dataset in DATASETS:
        print(f"Running benchmark: {dataset['name']} ...")
        result = run_benchmark(dataset)
        results.append(result)
        print(
            f"  {dataset['name']}: sort={result['merge_sort']:.6f}s, "
            f"knapsack={result['knapsack']:.6f}s, "
            f"dijkstra={result['dijkstra']:.6f}s, "
            f"tsp={result['nearest_neighbour']:.6f}s"
        )

    write_csv(results)
    save_charts(results)
    return results


def write_csv(results):
    """Write benchmark results to the CSV file."""
    fieldnames = [
        "dataset", "parcels", "locations", "edges", "capacity", "stops",
        "merge_sort", "knapsack", "dijkstra", "nearest_neighbour", "total",
    ]
    with open(CSV_PATH, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)


def save_charts(results):
    """Draw the two runtime charts from the measured results."""
    os.makedirs(CHARTS_DIR, exist_ok=True)
    names = [r["dataset"] for r in results]

    # Grouped bar chart: one group per dataset, one bar per algorithm.
    plt.figure(figsize=(9, 5))
    width = 0.2
    for i, (key, label) in enumerate(ALGORITHMS):
        positions = [x + (i - 1.5) * width for x in range(len(results))]
        plt.bar(positions, [r[key] * 1000 for r in results], width, label=label)
    plt.xticks(range(len(results)), names)
    plt.yscale("log")
    plt.ylabel("Average time (ms, log scale)")
    plt.title("Algorithm execution times")
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(CHARTS_DIR, "algorithm_times.png"), dpi=150)
    plt.close()

    plt.figure(figsize=(9, 5))
    sizes = [r["parcels"] for r in results]
    for key, label in ALGORITHMS:
        plt.plot(sizes, [r[key] * 1000 for r in results], marker="o", label=label)
    plt.yscale("log")
    plt.xlabel("Number of parcels")
    plt.ylabel("Average time (ms, log scale)")
    plt.title("Runtime vs input size")
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(CHARTS_DIR, "runtime_vs_size.png"), dpi=150)
    plt.close()

    # Shortest paths against the route heuristic, on a linear scale.
    plt.figure(figsize=(8, 5))
    plt.plot(sizes, [r["dijkstra"] * 1000 for r in results], marker="o",
             label="Dijkstra (matrix build)")
    plt.plot(sizes, [r["nearest_neighbour"] * 1000 for r in results],
             marker="s", label="Nearest Neighbour")
    plt.xlabel("Number of parcels")
    plt.ylabel("Average time (ms)")
    plt.title("Shortest paths vs route heuristic")
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(CHARTS_DIR, "path_vs_route.png"), dpi=150)
    plt.close()


if __name__ == "__main__":
    run_all_benchmarks()
