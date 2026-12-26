"""Network structure analysis and layer inspection (Member 1)."""

from __future__ import annotations

from typing import Any, Dict, List

import networkx as nx


def analyze_network(G: nx.DiGraph, source: str = "S", sink: str = "T") -> Dict[str, Any]:
    """Compute structural summary and layer breakdown of the directed network."""
    sources = sorted(n for n in G.nodes() if G.in_degree(n) == 0)
    sinks = sorted(n for n in G.nodes() if G.out_degree(n) == 0)
    intermediates = sorted(n for n in G.nodes() if n not in (source, sink))

    layers: Dict[int, List[str]] = {}
    for node in G.nodes():
        if source in G and nx.has_path(G, source, node):
            lvl = nx.shortest_path_length(G, source, node)
            layers.setdefault(lvl, []).append(node)
    for lvl in layers:
        layers[lvl].sort()

    layer_arc_counts = {
        "S->D": sum(1 for u, v in G.edges() if u == "S" and v.startswith("D")),
        "D->K": sum(1 for u, v in G.edges() if u.startswith("D") and v.startswith("K")),
        "K->V": sum(1 for u, v in G.edges() if u.startswith("K") and v.startswith("V")),
        "V->T": sum(1 for u, v in G.edges() if u.startswith("V") and v == "T"),
    }

    capacities = [float(d["capacity"]) for _, _, d in G.edges(data=True)]
    costs = [float(d["cost"]) for _, _, d in G.edges(data=True)]

    return {
        "num_nodes": G.number_of_nodes(),
        "num_arcs": G.number_of_edges(),
        "sources": sources,
        "sinks": sinks,
        "intermediate_nodes": intermediates,
        "layers": layers,
        "layer_arc_counts": layer_arc_counts,
        "total_capacity": sum(capacities),
        "min_capacity": min(capacities) if capacities else 0.0,
        "max_capacity": max(capacities) if capacities else 0.0,
        "min_cost": min(costs) if costs else 0.0,
        "max_cost": max(costs) if costs else 0.0,
        "is_dag": nx.is_directed_acyclic_graph(G),
    }
