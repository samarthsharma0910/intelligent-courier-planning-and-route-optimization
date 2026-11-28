"""
Loads parcel and road network data from JSON files.
"""

import json
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")


def load_json(filename):
    """Load and return JSON content from the data directory."""
    path = os.path.join(DATA_DIR, filename)
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_parcels():
    """Return the list of parcels from parcels.json."""
    return load_json("parcels.json")


def load_road_network():
    """Return the road network graph from road_network.json."""
    return load_json("road_network.json")
