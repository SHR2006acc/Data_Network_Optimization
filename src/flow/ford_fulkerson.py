"""Ford–Fulkerson (DFS) maximum-flow solver (Member 2, unified with Member 1).

Complexity: O(E * |f*|) for integral capacities (pseudo-polynomial, value-dependent).
Preserves Member 2's full public API (`FordFulkersonSolver`, `validate_flow`,
`load_network_csv`, `compare_with_networkx`, `export_flows_csv`) and provides
`ford_fulkerson(G, source, sink) -> FlowResult` for the unified pipeline.
"""

from __future__ import annotations

import os
import time
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

import networkx as nx
import pandas as pd

from src.data_loader import load_network_dataframe
from src.flow.results import AugmentationRecord, FlowResult


@dataclass
class AugmentationStep:
    """Single DFS augmenting-path iteration."""

    iteration: int
    path: List[str]
    bottleneck: float
    cumulative_flow: float


@dataclass
class FordFulkersonResult:
    """Member 2 native result dataclass."""

    max_flow: float
    flows: Dict[Tuple[str, str], float]
    residual_graph: Dict[str, Dict[str, float]]
    augmentations: List[AugmentationStep] = field(default_factory=list)
    execution_time_ms: float = 0.0

    @property
    def num_augmentations(self) -> int:
        return len(self.augmentations)


class FordFulkersonSolver:
    """Iterative DFS Ford–Fulkerson solver on a deterministic residual graph."""

    def __init__(self, edges: List[Tuple[str, str, float]]) -> None:
        self.original_edges: Dict[Tuple[str, str], float] = {}
        self.nodes: set[str] = set()
        self.adjacency: Dict[str, List[str]] = defaultdict(list)

        for u, v, cap in edges:
            if cap < 0:
                raise ValueError(f"Negative capacity forbidden on arc ({u} -> {v}): {cap}")
            if (u, v) in self.original_edges:
                raise ValueError(f"Duplicate directed arc detected: ({u} -> {v})")
            self.original_edges[(u, v)] = float(cap)
            self.nodes.add(u)
            self.nodes.add(v)
            if v not in self.adjacency[u]:
                self.adjacency[u].append(v)
            if u not in self.adjacency[v]:
                self.adjacency[v].append(u)

        for u in self.adjacency:
            self.adjacency[u].sort()

    def _build_residual_graph(self) -> Dict[str, Dict[str, float]]:
        residual: Dict[str, Dict[str, float]] = {u: {} for u in self.nodes}
        for (u, v), cap in self.original_edges.items():
            residual[u][v] = residual[u].get(v, 0.0) + cap
            residual[v].setdefault(u, 0.0)
        return residual

    def _dfs_find_path(
        self,
        residual: Dict[str, Dict[str, float]],
        source: str,
        sink: str,
    ) -> Optional[Tuple[List[str], float]]:
        stack: List[Tuple[str, List[str], float]] = [(source, [source], float("inf"))]
        visited: set[str] = {source}

        while stack:
            u, path, bottleneck = stack.pop()
            if u == sink:
                return path, bottleneck

            for v in reversed(self.adjacency[u]):
                res_cap = residual[u].get(v, 0.0)
                if v not in visited and res_cap > 1e-12:
                    visited.add(v)
                    stack.append((v, path + [v], min(bottleneck, res_cap)))

        return None

    def solve(self, source: str = "S", sink: str = "T") -> FordFulkersonResult:
        if source not in self.nodes or sink not in self.nodes:
            raise ValueError(f"Source ({source}) or sink ({sink}) absent from graph.")

        t0 = time.perf_counter()
        residual = self._build_residual_graph()
        max_flow = 0.0
        augmentations: List[AugmentationStep] = []
        iteration = 0

        while True:
            found = self._dfs_find_path(residual, source, sink)
            if found is None:
                break

            path, delta = found
            iteration += 1

            for u, v in zip(path[:-1], path[1:]):
                residual[u][v] -= delta
                residual[v][u] = residual[v].get(u, 0.0) + delta

            max_flow += delta
            augmentations.append(
                AugmentationStep(
                    iteration=iteration,
                    path=path,
                    bottleneck=delta,
                    cumulative_flow=max_flow,
                )
            )

        elapsed_ms = (time.perf_counter() - t0) * 1000.0

        flows: Dict[Tuple[str, str], float] = {}
        for (u, v), cap in self.original_edges.items():
            flows[(u, v)] = max(0.0, cap - residual[u][v])

        return FordFulkersonResult(
            max_flow=max_flow,
            flows=flows,
            residual_graph=residual,
            augmentations=augmentations,
            execution_time_ms=elapsed_ms,
        )


def validate_flow(
    edges: List[Tuple[str, str, float]],
    flows: Dict[Tuple[str, str], float],
    source: str = "S",
    sink: str = "T",
    tol: float = 1e-9,
) -> Dict[str, object]:
    """Verify non-negativity, capacity bounds, intermediate conservation, and S/T balance."""
    in_flow: Dict[str, float] = defaultdict(float)
    out_flow: Dict[str, float] = defaultdict(float)
    nodes: set[str] = set()
    capacity_violations = []
    non_negativity_violations = []

    for u, v, cap in edges:
        nodes.add(u)
        nodes.add(v)
        f = flows.get((u, v), 0.0)
        if f < -tol:
            non_negativity_violations.append((u, v, f))
        if f > cap + tol:
            capacity_violations.append((u, v, f, cap))
        out_flow[u] += f
        in_flow[v] += f

    conservation_violations = []
    for n in sorted(nodes):
        if n in (source, sink):
            continue
        diff = abs(in_flow[n] - out_flow[n])
        if diff > tol:
            conservation_violations.append((n, in_flow[n], out_flow[n], diff))

    flow_out_source = out_flow[source] - in_flow[source]
    flow_in_sink = in_flow[sink] - out_flow[sink]
    global_balance_ok = abs(flow_out_source - flow_in_sink) <= tol

    is_valid = (
        len(non_negativity_violations) == 0
        and len(capacity_violations) == 0
        and len(conservation_violations) == 0
        and global_balance_ok
    )

    return {
        "is_valid": is_valid,
        "flow_out_source": flow_out_source,
        "flow_in_sink": flow_in_sink,
        "global_balance_ok": global_balance_ok,
        "non_negativity_violations": non_negativity_violations,
        "capacity_violations": capacity_violations,
        "conservation_violations": conservation_violations,
    }


def load_network_csv(csv_path: str) -> pd.DataFrame:
    """Load network CSV via the canonical validated loader."""
    return load_network_dataframe(csv_path)


def compare_with_networkx(
    df: pd.DataFrame, source: str = "S", sink: str = "T"
) -> Tuple[float, float]:
    """Compute reference maximum flow via NetworkX."""
    G = nx.DiGraph()
    for row in df.itertuples(index=False):
        G.add_edge(row.source, row.target, capacity=float(row.capacity), cost=float(row.cost))
    t0 = time.perf_counter()
    nx_flow_value, _ = nx.maximum_flow(G, source, sink)
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    return float(nx_flow_value), elapsed_ms


def export_flows_csv(
    df: pd.DataFrame, flows: Dict[Tuple[str, str], float], output_path: str
) -> pd.DataFrame:
    """Export per-arc flows table."""
    out_df = df.copy()
    out_df["flow"] = [flows[(r.source, r.target)] for r in out_df.itertuples(index=False)]
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    out_df.to_csv(output_path, index=False)
    return out_df


def ford_fulkerson(G: nx.DiGraph, source: str = "S", sink: str = "T") -> FlowResult:
    """Unified pipeline wrapper returning a normalized FlowResult."""
    if not G.is_directed():
        raise ValueError("Graph must be directed.")
    edges = [(u, v, float(d["capacity"])) for u, v, d in G.edges(data=True)]
    solver = FordFulkersonSolver(edges)
    res = solver.solve(source=source, sink=sink)
    saturated = sorted(
        (u, v)
        for (u, v), cap in solver.original_edges.items()
        if abs(res.flows[(u, v)] - cap) <= 1e-8
    )
    records = [
        AugmentationRecord(
            iteration=step.iteration,
            path=step.path,
            bottleneck=step.bottleneck,
            cumulative_flow=step.cumulative_flow,
        )
        for step in res.augmentations
    ]
    return FlowResult(
        algorithm="Ford-Fulkerson (DFS)",
        source=source,
        sink=sink,
        max_flow=res.max_flow,
        flows=res.flows,
        residual_graph=res.residual_graph,
        augmentations=records,
        saturated_arcs=saturated,
        execution_time_ms=res.execution_time_ms,
    )
