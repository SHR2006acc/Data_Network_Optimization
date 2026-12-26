"""Tests for Edmonds–Karp (BFS) and Minimum Cut (Member 3)."""

import networkx as nx
from src.data_loader import load_graph
from src.flow.edmonds_karp import edmonds_karp
from src.flow.ford_fulkerson import ford_fulkerson
from src.flow.min_cut import find_min_cut
from src.validation import validate_flow_on_graph


def test_edmonds_karp_and_min_cut_real_dataset():
    G = load_graph()
    ek = edmonds_karp(G, "S", "T")
    ff = ford_fulkerson(G, "S", "T")
    cut = find_min_cut(G, ek)

    assert ek.max_flow == 379.0
    assert ek.max_flow == ff.max_flow
    assert validate_flow_on_graph(G, ek.flows, "S", "T").is_valid
    assert cut.cut_capacity == 379.0
    assert cut.reachable_set == ["S"]
    assert len(cut.cut_arcs) == 5
    assert all(u == "S" for u, _, _ in cut.cut_arcs)


def test_edmonds_karp_reverse_residual_edge():
    G = nx.DiGraph()
    for u, v, cap in [("S", "A", 10), ("S", "B", 10), ("A", "B", 10), ("A", "T", 10), ("B", "T", 10)]:
        G.add_edge(u, v, capacity=cap, cost=1.0)
    ek = edmonds_karp(G, "S", "T")
    cut = find_min_cut(G, ek)
    assert ek.max_flow == 20.0
    assert cut.cut_capacity == 20.0
