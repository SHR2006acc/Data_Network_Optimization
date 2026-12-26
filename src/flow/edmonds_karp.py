"""Edmonds–Karp (BFS) maximum-flow algorithm (Member 3).

Complexity: O(V * E^2), strongly polynomial (independent of arc capacities).
"""

from __future__ import annotations

import time
from collections import defaultdict, deque
from typing import Dict, List, Optional, Tuple

import networkx as nx

from src.flow.results import AugmentationRecord, FlowResult


def _bfs_shortest_path(
    adjacency: Dict[str, List[str]],
    residual: Dict[str, Dict[str, float]],
    source: str,
    sink: str,
) -> Optional[Tuple[List[str], float]]:
    """Find shortest augmenting path in number of edges using BFS."""
    parent: Dict[str, Optional[str]] = {source: None}
    queue = deque([source])

    while queue:
        u = queue.popleft()
        if u == sink:
            break
        for v in adjacency[u]:
            if v not in parent and residual[u].get(v, 0.0) > 1e-12:
                parent[v] = u
                queue.append(v)

    if sink not in parent:
        return None

    path_nodes: List[str] = []
    bottleneck = float("inf")
    curr: Optional[str] = sink
    while curr is not None:
        path_nodes.append(curr)
        prev = parent[curr]
        if prev is not None:
            bottleneck = min(bottleneck, residual[prev][curr])
        curr = prev

    path_nodes.reverse()
    return path_nodes, bottleneck


def edmonds_karp(G: nx.DiGraph, source: str = "S", sink: str = "T") -> FlowResult:
    """Execute Edmonds–Karp BFS maximum-flow algorithm on a validated NetworkX DiGraph."""
    if not G.is_directed():
        raise ValueError("Graph must be directed.")
    if source not in G or sink not in G:
        raise ValueError(f"Source ({source}) or sink ({sink}) absent from graph.")

    t0 = time.perf_counter()

    adjacency: Dict[str, List[str]] = defaultdict(list)
    residual: Dict[str, Dict[str, float]] = {u: {} for u in G.nodes()}
    original_caps: Dict[Tuple[str, str], float] = {}

    for u, v, data in G.edges(data=True):
        cap = float(data["capacity"])
        if cap < 0:
            raise ValueError(f"Negative capacity on arc ({u} -> {v}): {cap}")
        original_caps[(u, v)] = cap
        residual[u][v] = residual[u].get(v, 0.0) + cap
        residual[v].setdefault(u, 0.0)
        if v not in adjacency[u]:
            adjacency[u].append(v)
        if u not in adjacency[v]:
            adjacency[v].append(u)

    for u in adjacency:
        adjacency[u].sort()

    max_flow = 0.0
    augmentations: List[AugmentationRecord] = []
    iteration = 0

    while True:
        found = _bfs_shortest_path(adjacency, residual, source, sink)
        if found is None:
            break

        path, bottleneck = found
        iteration += 1
        max_flow += bottleneck

        for u, v in zip(path[:-1], path[1:]):
            residual[u][v] -= bottleneck
            residual[v][u] = residual[v].get(u, 0.0) + bottleneck

        augmentations.append(
            AugmentationRecord(
                iteration=iteration,
                path=path,
                bottleneck=bottleneck,
                cumulative_flow=max_flow,
            )
        )

    elapsed_ms = (time.perf_counter() - t0) * 1000.0

    flows: Dict[Tuple[str, str], float] = {
        (u, v): max(0.0, cap - residual[u][v]) for (u, v), cap in original_caps.items()
    }
    saturated = sorted(
        (u, v)
        for (u, v), cap in original_caps.items()
        if abs(flows[(u, v)] - cap) <= 1e-8
    )

    return FlowResult(
        algorithm="Edmonds-Karp (BFS)",
        source=source,
        sink=sink,
        max_flow=max_flow,
        flows=flows,
        residual_graph=residual,
        augmentations=augmentations,
        saturated_arcs=saturated,
        execution_time_ms=elapsed_ms,
    )
