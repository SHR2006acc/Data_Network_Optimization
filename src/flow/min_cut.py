"""Minimum s-t cut extraction from residual reachability (Member 3)."""

from __future__ import annotations

from collections import deque
from typing import List, Tuple

import networkx as nx

from src.flow.results import CutResult, FlowResult


def find_min_cut(G: nx.DiGraph, flow_result: FlowResult) -> CutResult:
    """Compute minimum cut (X, V\\X) from positive-residual reachability after max flow.

    Verifies the Max-Flow Min-Cut Theorem: cut_capacity == flow_result.max_flow.
    """
    source = flow_result.source
    sink = flow_result.sink
    residual = flow_result.residual_graph

    visited = {source}
    queue = deque([source])

    while queue:
        u = queue.popleft()
        for v, res_cap in sorted(residual.get(u, {}).items()):
            if v not in visited and res_cap > 1e-12:
                visited.add(v)
                queue.append(v)

    all_nodes = set(G.nodes())
    x_set = sorted(visited)
    x_bar_set = sorted(all_nodes - visited)

    cut_arcs: List[Tuple[str, str, float]] = []
    cut_capacity = 0.0
    for u, v, data in G.edges(data=True):
        if u in visited and v not in visited:
            cap = float(data["capacity"])
            cut_arcs.append((u, v, cap))
            cut_capacity += cap

    cut_arcs.sort()

    if abs(cut_capacity - flow_result.max_flow) > 1e-6:
        raise AssertionError(
            f"Max-Flow Min-Cut theorem violated: max_flow={flow_result.max_flow} "
            f"!= cut_capacity={cut_capacity}"
        )

    return CutResult(
        source=source,
        sink=sink,
        reachable_set=x_set,
        unreachable_set=x_bar_set,
        cut_arcs=cut_arcs,
        cut_capacity=cut_capacity,
    )
