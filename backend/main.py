"""
FastAPI backend for the Intelligent Courier Planning & Route Optimization System.

Endpoints:
    GET     /api/health       - backend health check
    GET     /api/parcels      - list all available parcels
    GET     /api/graph        - return the road network
    POST    /api/plan         - run the full delivery planning workflow
    POST    /api/plan/custom  - plan with user-provided parcels and capacity
    POST    /api/benchmark    - run performance benchmarks
"""

import math
import os
import sys

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any

# Allow running both as `python main.py` and `uvicorn main:app`
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from services.courier_service import plan_delivery
from services.benchmark_service import run_all_benchmarks
from utils.data_loader import load_parcels, load_road_network

app = FastAPI(title="Intelligent Courier Planning & Route Optimization System")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class PlanRequest(BaseModel):
    capacity: int = Field(default=20, ge=0, le=10000, description="Vehicle capacity in kg")
    depot: str = Field(default="DEPOT", description="Depot node id")
    parcels: Optional[List[Dict[str, Any]]] = None
    road_network: Optional[Dict[str, Any]] = None


def sanitize_for_json(obj):
    """Recursively replace infinity values with None so the result is JSON-safe."""
    if isinstance(obj, float):
        if math.isinf(obj) or math.isnan(obj):
            return None
        return obj
    if isinstance(obj, dict):
        return {k: sanitize_for_json(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [sanitize_for_json(v) for v in obj]
    return obj


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.get("/api/parcels")
def get_parcels():
    try:
        return load_parcels()
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.get("/api/graph")
def get_graph():
    try:
        return load_road_network()
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.post("/api/plan")
def plan(request: PlanRequest):
    try:
        result = plan_delivery(
            capacity=request.capacity,
            depot=request.depot,
            parcels=request.parcels,
            road_network=request.road_network,
        )
        return sanitize_for_json(result)
    except (ValueError, TypeError, IndexError) as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.post("/api/plan/custom")
def plan_custom(request: PlanRequest):
    """Plan a delivery with user-provided parcels and capacity.

    Reuses the same planning logic as /api/plan, so results always come
    from the Python algorithms, not from hardcoded values.
    """
    if request.parcels is None:
        raise HTTPException(
            status_code=400, detail="Custom planning requires a parcels list"
        )
    return plan(request)


@app.post("/api/benchmark")
def benchmark():
    try:
        results = run_all_benchmarks()
        return sanitize_for_json(results)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
