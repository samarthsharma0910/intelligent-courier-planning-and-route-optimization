# Architecture

```mermaid
flowchart TD
    UI[React frontend] -->|REST / JSON| API[FastAPI: main.py]
    API --> S[courier_service.py]
    API --> B[benchmark_service.py]
    D[(parcels.json<br/>road_network.json)] --> S
    S --> M[Merge Sort]
    M --> K[0/1 Knapsack DP]
    K --> L[Unique delivery locations]
    L --> DJ[Dijkstra distance matrix]
    DJ --> NN[Nearest Neighbour route]
    NN --> P[Delivery plan]
    P --> API
    B -->|runs repeatedly| S
    B --> R[(runtime_results.csv<br/>charts)]
```
