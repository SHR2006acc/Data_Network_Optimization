"""Unit and integration tests for Ford–Fulkerson DFS solver (Member 2)."""

import networkx as nx
from src.config import DEFAULT_NETWORK_PATH
from src.flow.ford_fulkerson import (
    FordFulkersonSolver,
    compare_with_networkx,
    load_network_csv,
    validate_flow,
)


def test_simple_diamond_with_reverse_edge():
    edges = [
        ("S", "A", 10),
        ("S", "B", 10),
        ("A", "B", 10),
        ("A", "T", 10),
        ("B", "T", 10),
    ]
    solver = FordFulkersonSolver(edges)
    res = solver.solve("S", "T")
    val = validate_flow(edges, res.flows, "S", "T")

    assert res.max_flow == 20.0
    assert val["is_valid"] is True
    assert val["flow_out_source"] == 20.0
    assert val["flow_in_sink"] == 20.0
    assert res.flows[("A", "B")] == 0.0


def test_worked_example_from_report():
    edges = [
        ("S", "A", 10),
        ("S", "B", 10),
        ("A", "B", 2),
        ("A", "C", 4),
        ("A", "D", 8),
        ("B", "D", 9),
        ("C", "T", 10),
        ("D", "C", 6),
        ("D", "T", 10),
    ]
    solver = FordFulkersonSolver(edges)
    res = solver.solve("S", "T")
    val = validate_flow(edges, res.flows, "S", "T")

    G = nx.DiGraph()
    for u, v, c in edges:
        G.add_edge(u, v, capacity=c)
    nx_val, _ = nx.maximum_flow(G, "S", "T")

    assert res.max_flow == 19.0
    assert res.max_flow == float(nx_val)
    assert val["is_valid"] is True


def test_disconnected_graph():
    edges = [("S", "A", 15), ("B", "T", 15)]
    solver = FordFulkersonSolver(edges)
    res = solver.solve("S", "T")
    assert res.max_flow == 0.0
    assert res.num_augmentations == 0


def test_invalid_flow_detection():
    edges = [("S", "A", 10), ("A", "T", 10)]
    bad_cap = {("S", "A"): 12.0, ("A", "T"): 12.0}
    val_cap = validate_flow(edges, bad_cap, "S", "T")
    assert val_cap["is_valid"] is False
    assert len(val_cap["capacity_violations"]) == 2

    bad_cons = {("S", "A"): 10.0, ("A", "T"): 7.0}
    val_cons = validate_flow(edges, bad_cons, "S", "T")
    assert val_cons["is_valid"] is False
    assert len(val_cons["conservation_violations"]) == 1


def test_real_project19_dataset():
    df = load_network_csv(str(DEFAULT_NETWORK_PATH))
    assert len(df) == 113

    edges = [(r.source, r.target, float(r.capacity)) for r in df.itertuples(index=False)]
    solver = FordFulkersonSolver(edges)
    assert len(solver.nodes) == 30

    res = solver.solve("S", "T")
    val = validate_flow(edges, res.flows, "S", "T")
    nx_max, _ = compare_with_networkx(df, "S", "T")

    assert res.max_flow == 379.0
    assert res.max_flow == nx_max
    assert val["is_valid"] is True
    assert res.max_flow >= 225.0
