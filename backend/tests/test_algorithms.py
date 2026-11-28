"""
Unit tests for the DAA algorithms and the integrated courier workflow.

Run with:  python -m pytest backend/tests
           (or:  python -m unittest backend.tests.test_algorithms)
"""

import sys
import os

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

import unittest

from algorithms.sorting import prioritize_parcels, merge_sort, parse_deadline
from algorithms.knapsack import knapsack
from algorithms.dijkstra import dijkstra, build_distance_matrix, reconstruct_path
from algorithms.tsp import nearest_neighbour
from services.courier_service import plan_delivery
from utils.data_loader import load_road_network


class TestSorting(unittest.TestCase):
    def test_empty_list(self):
        result = prioritize_parcels([])
        self.assertEqual(result["sorted_parcels"], [])

    def test_priority_order(self):
        parcels = [
            {"id": "P1", "priority": "Low", "deadline": "2026-12-01"},
            {"id": "P2", "priority": "High", "deadline": "2026-12-05"},
            {"id": "P3", "priority": "Medium", "deadline": "2026-12-03"},
        ]
        sorted_ = prioritize_parcels(parcels)["sorted_parcels"]
        ids = [p["id"] for p in sorted_]
        self.assertEqual(ids, ["P2", "P3", "P1"])

    def test_deadline_tie_breaking(self):
        parcels = [
            {"id": "P2", "priority": "High", "deadline": "2026-12-05"},
            {"id": "P1", "priority": "High", "deadline": "2026-12-01"},
        ]
        sorted_ = prioritize_parcels(parcels)["sorted_parcels"]
        ids = [p["id"] for p in sorted_]
        self.assertEqual(ids, ["P1", "P2"])

    def test_id_tie_breaker(self):
        parcels = [
            {"id": "P2", "priority": "High", "deadline": "2026-12-01"},
            {"id": "P1", "priority": "High", "deadline": "2026-12-01"},
        ]
        sorted_ = prioritize_parcels(parcels)["sorted_parcels"]
        ids = [p["id"] for p in sorted_]
        self.assertEqual(ids, ["P1", "P2"])

    def test_original_list_preserved(self):
        parcels = [
            {"id": "P2", "priority": "Low", "deadline": "2026-12-05"},
            {"id": "P1", "priority": "High", "deadline": "2026-12-01"},
        ]
        original = list(parcels)
        prioritize_parcels(parcels)
        self.assertEqual(parcels, original)

    def test_already_sorted(self):
        parcels = [
            {"id": "P1", "priority": "High", "deadline": "2026-12-01"},
            {"id": "P2", "priority": "Medium", "deadline": "2026-12-02"},
        ]
        sorted_ = prioritize_parcels(parcels)["sorted_parcels"]
        self.assertEqual([p["id"] for p in sorted_], ["P1", "P2"])


class TestKnapsack(unittest.TestCase):
    def test_capacity_zero(self):
        parcels = [{"id": "P1", "weight": 2, "priority": "High"}]
        result = knapsack(parcels, 0)
        self.assertEqual(result["selected"], [])
        self.assertEqual(result["total_weight"], 0)

    def test_empty_parcel_list(self):
        result = knapsack([], 10)
        self.assertEqual(result["selected"], [])
        self.assertEqual(result["pending"], [])
        self.assertEqual(result["total_value"], 0)

    def test_one_parcel_fits(self):
        parcels = [{"id": "P1", "weight": 3, "priority": "High"}]
        result = knapsack(parcels, 5)
        self.assertEqual(len(result["selected"]), 1)
        self.assertEqual(result["total_weight"], 3)

    def test_one_parcel_too_heavy(self):
        parcels = [{"id": "P1", "weight": 10, "priority": "High"}]
        result = knapsack(parcels, 5)
        self.assertEqual(result["selected"], [])
        self.assertEqual(result["pending"], parcels)

    def test_all_parcels_fit(self):
        parcels = [
            {"id": "P1", "weight": 2, "priority": "High"},
            {"id": "P2", "weight": 3, "priority": "Medium"},
        ]
        result = knapsack(parcels, 10)
        self.assertEqual(len(result["selected"]), 2)
        self.assertEqual(result["total_weight"], 5)

    def test_weight_does_not_exceed_capacity(self):
        parcels = [
            {"id": "P1", "weight": 10, "priority": "High"},
            {"id": "P2", "weight": 10, "priority": "High"},
            {"id": "P3", "weight": 10, "priority": "High"},
        ]
        result = knapsack(parcels, 15)
        self.assertLessEqual(result["total_weight"], 15)

    def test_optimal_combination(self):
        parcels = [
            {"id": "P1", "weight": 5, "priority": "High"},
            {"id": "P2", "weight": 4, "priority": "Medium"},
            {"id": "P3", "weight": 3, "priority": "Medium"},
        ]
        result = knapsack(parcels, 7)
        selected_ids = {p["id"] for p in result["selected"]}
        self.assertEqual(selected_ids, {"P2", "P3"})
        self.assertEqual(result["total_value"], 4)

    def test_negative_weight_rejected(self):
        parcels = [{"id": "P1", "weight": -2, "priority": "High"}]
        with self.assertRaises(ValueError):
            knapsack(parcels, 10)


class TestDijkstra(unittest.TestCase):
    graph = {
        "A": [("B", 4), ("C", 2)],
        "B": [("A", 4), ("C", 1), ("D", 5)],
        "C": [("A", 2), ("B", 1), ("D", 8), ("E", 10)],
        "D": [("B", 5), ("C", 8), ("E", 2)],
        "E": [("C", 10), ("D", 2)],
        "F": [],
    }

    def test_basic_shortest_path(self):
        result = dijkstra(self.graph, "A")
        self.assertEqual(result["distances"]["D"], 8)
        self.assertEqual(result["distances"]["E"], 10)

    def test_path_reconstruction(self):
        result = dijkstra(self.graph, "A")
        path = reconstruct_path(result["predecessors"], "A", "E")
        self.assertEqual(path, ["A", "C", "B", "D", "E"])

    def test_unreachable_node(self):
        result = dijkstra(self.graph, "A")
        self.assertEqual(result["distances"]["F"], float("inf"))
        self.assertIsNone(reconstruct_path(result["predecessors"], "A", "F"))

    def test_zero_weight_edge(self):
        graph = {"A": [("B", 0)], "B": [("A", 0)]}
        result = dijkstra(graph, "A")
        self.assertEqual(result["distances"]["B"], 0)

    def test_negative_edge_rejected(self):
        graph = {"A": [("B", -1)], "B": [("A", -1)]}
        with self.assertRaises(ValueError):
            dijkstra(graph, "A")

    def test_distance_matrix(self):
        nodes = ["A", "B", "C"]
        result = build_distance_matrix(self.graph, nodes)
        self.assertIn("A", result["matrix"])
        self.assertIn("B", result["matrix"])


class TestTSP(unittest.TestCase):
    def test_no_locations(self):
        matrix = {"DEPOT": {"DEPOT": 0}}
        preds = {"DEPOT": {"DEPOT": None}}
        result = nearest_neighbour("DEPOT", [], matrix, preds)
        self.assertEqual(result["route"], [])
        self.assertEqual(result["total_distance"], 0)
        self.assertEqual(result["unreachable"], [])

    def test_one_location(self):
        matrix = {
            "DEPOT": {"DEPOT": 0, "A": 5},
            "A": {"DEPOT": 5, "A": 0},
        }
        preds = {
            "DEPOT": {"DEPOT": None, "A": "DEPOT"},
            "A": {"DEPOT": "A", "A": None},
        }
        result = nearest_neighbour("DEPOT", ["A"], matrix, preds)
        self.assertEqual(result["route"], ["A"])
        self.assertEqual(result["full_route"], ["DEPOT", "A", "DEPOT"])
        self.assertEqual(result["total_distance"], 10)

    def test_unreachable_location(self):
        matrix = {
            "DEPOT": {"DEPOT": 0, "A": float("inf")},
            "A": {"DEPOT": float("inf"), "A": 0},
        }
        preds = {"DEPOT": {"DEPOT": None, "A": None}, "A": {"DEPOT": None, "A": None}}
        result = nearest_neighbour("DEPOT", ["A"], matrix, preds)
        self.assertIn("A", result["unreachable"])


class TestIntegration(unittest.TestCase):
    parcels = [
        {"id": "P1", "weight": 2, "priority": "High", "deadline": "2026-12-01", "location": "A"},
        {"id": "P2", "weight": 5, "priority": "Medium", "deadline": "2026-12-02", "location": "B"},
        {"id": "P3", "weight": 3, "priority": "Low", "deadline": "2026-12-03", "location": "A"},
        {"id": "P4", "weight": 4, "priority": "High", "deadline": "2026-12-01", "location": "C"},
    ]
    graph = {
        "DEPOT": [("A", 5), ("B", 8), ("C", 12)],
        "A": [("DEPOT", 5), ("B", 3)],
        "B": [("DEPOT", 8), ("A", 3), ("C", 4)],
        "C": [("DEPOT", 12), ("B", 4)],
    }

    def test_full_workflow(self):
        result = plan_delivery(10, "DEPOT", self.parcels, self.graph)
        self.assertLessEqual(result["total_packed_weight"], 10)
        self.assertEqual(
            result["total_packed_weight"] + result["remaining_capacity"], 10
        )
        if result["ordered_delivery_locations"]:
            self.assertEqual(result["full_route"][0], "DEPOT")
            self.assertEqual(result["full_route"][-1], "DEPOT")

    def test_duplicate_locations_visited_once(self):
        result = plan_delivery(100, "DEPOT", self.parcels, self.graph)
        route = result["ordered_delivery_locations"]
        self.assertEqual(len(route), len(set(route)))

    def test_no_selected_parcels(self):
        result = plan_delivery(0, "DEPOT", self.parcels, self.graph)
        self.assertEqual(result["selected_parcels"], [])
        self.assertEqual(result["ordered_delivery_locations"], [])
        self.assertEqual(result["total_route_distance"], 0)

    def test_invalid_capacity(self):
        with self.assertRaises(ValueError):
            plan_delivery(-1, "DEPOT", self.parcels, self.graph)


class TestExtraCases(unittest.TestCase):
    # DEPOT - J - A, where J is a junction with no parcels. Z has no roads.
    line = {
        "DEPOT": [("J", 4)],
        "J": [("DEPOT", 4), ("A", 6)],
        "A": [("J", 6)],
        "Z": [],
    }

    def parcel(self, **changes):
        parcel = {"id": "P1", "weight": 1, "priority": "High",
                  "deadline": "2026-12-01", "location": "A"}
        parcel.update(changes)
        return parcel

    def test_reverse_sorted_and_equal_priority(self):
        parcels = [self.parcel(id=f"P{d}", deadline=f"2026-12-0{d}")
                   for d in (5, 4, 3, 2, 1)]
        result = prioritize_parcels(parcels)["sorted_parcels"]
        self.assertEqual([p["id"] for p in result], ["P1", "P2", "P3", "P4", "P5"])

    def test_route_through_junction(self):
        result = plan_delivery(5, "DEPOT", [self.parcel()], self.line)
        self.assertEqual(result["total_route_distance"], 20)
        self.assertEqual([s["distance"] for s in result["expanded_road_path"]],
                         [4, 6, 6, 4])

    def test_expanded_path_matches_real_roads(self):
        graph = load_road_network()
        roads = {(u, v): w for u, edges in graph.items() for v, w in edges}
        for capacity in range(0, 70, 5):
            result = plan_delivery(capacity, "DEPOT")
            path = result["expanded_road_path"]
            for s in path:
                self.assertEqual(s["distance"], roads[(s["from"], s["to"])])
            self.assertEqual(sum(s["distance"] for s in path),
                             result["total_route_distance"])
            self.assertEqual(sum(leg["distance"] for leg in result["route_legs"]),
                             result["total_route_distance"])

    def test_multiple_locations_return_to_depot(self):
        result = plan_delivery(100, "DEPOT")
        self.assertEqual(result["full_route"][0], "DEPOT")
        self.assertEqual(result["full_route"][-1], "DEPOT")
        self.assertEqual(len(result["ordered_delivery_locations"]), 9)

    def test_all_parcels_at_depot(self):
        result = plan_delivery(5, "DEPOT", [self.parcel(location="DEPOT")], self.line)
        self.assertEqual(result["total_route_distance"], 0)

    def test_invalid_input_rejected(self):
        bad = [
            [self.parcel(location="NOWHERE")],
            [self.parcel(location="Z")],      # not connected
            [self.parcel(weight=2.7)],
            [self.parcel(priority="Urgent")],
            [self.parcel(), self.parcel()],   # duplicate ID
        ]
        for parcels in bad:
            with self.assertRaises(ValueError):
                plan_delivery(10, "DEPOT", parcels, self.line)


if __name__ == "__main__":
    unittest.main()
