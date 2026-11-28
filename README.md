# Intelligent Courier Planning and Route Optimization System

A Design and Analysis of Algorithms capstone project. It decides which parcels go on a delivery vehicle and in what order the locations are visited.

## Problem statement

A courier company has parcels with different weights, priorities, deadlines and destinations. One vehicle has a fixed capacity. We need to order the parcels by urgency, choose the best set that fits, find shortest paths on a weighted road network, and build a round trip from the depot.

## Objectives

- Prioritise parcels with Merge Sort.
- Select parcels with 0/1 Knapsack (dynamic programming).
- Find shortest paths with Dijkstra's algorithm.
- Build an approximate route with the Nearest Neighbour heuristic.
- Measure the runtime of each algorithm.

## Features

- Add, edit, delete, search and filter parcels (changes last until the page is reloaded).
- View the sorted list, the DP table and the selected and pending parcels.
- View the road network, delivery order, shortest paths and distance matrix.
- Run benchmarks, save them to CSV and draw charts.

## Technology stack

Python 3, FastAPI, Uvicorn, Matplotlib, React, Vite, JavaScript, CSS, Recharts, Lucide React, JSON and CSV.

## Algorithms

| Algorithm | File | Idea | Time | Space |
|---|---|---|---|---|
| Merge Sort | `backend/algorithms/sorting.py` | Split, sort each half, merge. Key: priority, deadline, ID | O(n log n) in all cases | O(n) |
| 0/1 Knapsack | `backend/algorithms/knapsack.py` | `dp[i][w] = max(dp[i-1][w], value + dp[i-1][w-weight])`, then backtrack | O(n × W) | O(n × W) |
| Dijkstra | `backend/algorithms/dijkstra.py` | Min-heap of tentative distances, predecessors for paths | O((V + E) log V) per source | O(V + E) |
| Nearest Neighbour | `backend/algorithms/tsp.py` | Always go to the closest unvisited stop, then return | O(k²) | O(k) extra, plus the matrix |

Priority values: High = 3, Medium = 2, Low = 1. Dijkstra runs once for the depot and once for each of the k delivery locations.

Nearest Neighbour is an approximation. It does not guarantee the shortest possible round trip.

## Workflow

Load data → Merge Sort → Knapsack → unique delivery locations → Dijkstra distance matrix → Nearest Neighbour → delivery plan.

The diagram is in [docs/architecture.md](docs/architecture.md).

## Folder structure

```
backend/
  algorithms/   sorting, knapsack, dijkstra, tsp
  services/     courier_service (workflow), benchmark_service
  data/         parcels.json, road_network.json (sample input)
  utils/        data_loader
  tests/        unit and integration tests
  main.py       REST API
frontend/src/   pages, components, services
performance/    runtime_results.csv, charts/
screenshots/    screenshots of the running app
docs/           architecture diagram
```

## Installation and running

Backend (terminal 1):

```
cd backend
pip install -r requirements.txt
python -m uvicorn main:app --port 8000
```

Frontend (terminal 2):

```
cd frontend
npm install
npm run dev
```

Open http://localhost:5173.

Tests (from `backend/`):

```
python -m unittest discover -s tests -v
```

Benchmarks (from `backend/`):

```
python -m services.benchmark_service
```

## API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Check the backend |
| GET | `/api/parcels` | Sample parcels |
| GET | `/api/graph` | Road network |
| POST | `/api/plan` | Run the whole workflow |
| POST | `/api/plan/custom` | Same, with your own parcel list |
| POST | `/api/benchmark` | Run benchmarks |

## Sample output

Sample dataset (18 parcels, 9 delivery locations), capacity 20 kg:

- Selected: P010, P001, P004, P007, P015, P018, P017
- Packed weight 20 kg, total priority value 20, 11 parcels pending
- Delivery order: DEPOT → A → B → D → F → H → I → DEPOT
- Total distance: 51 km

![Route](screenshots/fig07_route_graph.png)

## Performance testing

Each dataset is generated with a fixed random seed, run 5 times and averaged, using `time.perf_counter()`. Vehicle capacity is 50 kg for every dataset. `stops` in the CSV is the number of locations actually visited, which is what Dijkstra and Nearest Neighbour work on.

One measured run, in milliseconds (times differ between machines and runs):

| Dataset | Parcels / Locations / Edges | Stops | Merge Sort | Knapsack | Dijkstra | Nearest Neighbour |
|---|---|---:|---:|---:|---:|---:|
| Small | 10 / 5 / 10 | 4 | 0.090 | 0.055 | 0.028 | 0.017 |
| Medium | 100 / 20 / 50 | 12 | 1.204 | 0.538 | 0.362 | 0.110 |
| Large | 500 / 50 / 150 | 27 | 6.278 | 3.577 | 2.487 | 0.448 |
| Extra Large | 1000 / 100 / 300 | 42 | 9.161 | 6.634 | 6.842 | 0.348 |

![Runtime vs input size](performance/charts/runtime_vs_size.png)

## Limitations

- Deadlines affect the sorted order only. The route minimises distance and does not guarantee that deadlines are met.
- Knapsack maximises priority value; the sorted order only affects which of two equally good selections is chosen.
- Weights and capacity must be whole kilograms.
- One vehicle, one trip, fixed road distances, no live traffic.
- Parcel edits are not saved to disk.

## Future improvements

- Save parcel changes in a file or database.
- Improve the route with 2-opt.
- Consider delivery time windows while routing.
- Plan multiple vehicles and trips.
