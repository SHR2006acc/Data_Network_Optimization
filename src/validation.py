"""Network and flow validation diagnostics (Member 1 & Member 2)."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

import networkx as nx

from src.config import ProjectParameters


@dataclass
class ValidationReport:
    """Structured validation outcome with actionable error diagnostics."""

    is_valid: bool
    errors: List[str] = field(default_factory=list)
    metrics: Dict[str, Any] = field(default_factory=dict)


def validate_network(
    G: nx.DiGraph,
    params: Optional[ProjectParameters | Dict[str, Any]] = None,
    source: str = "S",
    sink: str = "T",
) -> ValidationReport:
    """Validate directed graph topology, attributes, degrees, and reachability."""
    errors: List[str] = []

    if params is not None:
        if isinstance(params, dict):
            source = str(params.get("source", source))
            sink = str(params.get("sink", sink))
            expected_nodes = params.get("expected_nodes")
            expected_arcs = params.get("expected_arcs")
        else:
            source = params.source
            sink = params.sink
            expected_nodes = params.expected_nodes
            expected_arcs = params.expected_arcs
    else:
        expected_nodes = None
        expected_arcs = None

    if not G.is_directed():
        errors.append("Graph must be directed.")

    if expected_nodes is not None and G.number_of_nodes() != expected_nodes:
        errors.append(
            f"Expected {expected_nodes} nodes, found {G.number_of_nodes()}."
        )

    if expected_arcs is not None and G.number_of_edges() != expected_arcs:
        errors.append(
            f"Expected {expected_arcs} arcs, found {G.number_of_edges()}."
        )

    for u, v, data in G.edges(data=True):
        cap = data.get("capacity")
        cost = data.get("cost")
        if cap is None or cap <= 0:
            errors.append(f"Arc ({u}->{v}) has non-positive or missing capacity: {cap}")
        if cost is None or cost < 0:
            errors.append(f"Arc ({u}->{v}) has negative or missing cost: {cost}")

    if source not in G:
        errors.append(f"Source node '{source}' missing from graph.")
    elif G.in_degree(source) != 0:
        errors.append(f"Source node '{source}' must have in-degree 0.")

    if sink not in G:
        errors.append(f"Sink node '{sink}' missing from graph.")
    elif G.out_degree(sink) != 0:
        errors.append(f"Sink node '{sink}' must have out-degree 0.")

    if source in G and sink in G:
        for node in sorted(G.nodes()):
            if node != source and not nx.has_path(G, source, node):
                errors.append(f"Node '{node}' is not reachable from '{source}'.")
            if node != sink and not nx.has_path(G, node, sink):
                errors.append(f"Node '{node}' cannot reach '{sink}'.")

    return ValidationReport(
        is_valid=len(errors) == 0,
        errors=errors,
        metrics={
            "num_nodes": G.number_of_nodes(),
            "num_arcs": G.number_of_edges(),
            "source": source,
            "sink": sink,
        },
    )


def validate_flow_on_graph(
    G: nx.DiGraph,
    flows: Dict[Tuple[str, str], float],
    source: str = "S",
    sink: str = "T",
    tol: float = 1e-8,
) -> ValidationReport:
    """Verify non-negativity, capacity bounds, intermediate conservation, and S/T balance."""
    errors: List[str] = []
    in_flow: Dict[str, float] = defaultdict(float)
    out_flow: Dict[str, float] = defaultdict(float)

    for u, v, data in G.edges(data=True):
        cap = float(data["capacity"])
        f = float(flows.get((u, v), 0.0))
        if f < -tol:
            errors.append(f"Negative flow on ({u}->{v}): {f}")
        if f > cap + tol:
            errors.append(f"Capacity exceeded on ({u}->{v}): {f} > {cap}")
        out_flow[u] += f
        in_flow[v] += f

    for node in sorted(G.nodes()):
        if node in (source, sink):
            continue
        diff = abs(in_flow[node] - out_flow[node])
        if diff > tol:
            errors.append(
                f"Conservation violated at {node}: in={in_flow[node]:.6f}, out={out_flow[node]:.6f}"
            )

    net_source = out_flow[source] - in_flow[source]
    net_sink = in_flow[sink] - out_flow[sink]
    if abs(net_source - net_sink) > tol:
        errors.append(
            f"Global flow mismatch: out({source})={net_source:.6f} != in({sink})={net_sink:.6f}"
        )

    return ValidationReport(
        is_valid=len(errors) == 0,
        errors=errors,
        metrics={
            "net_source_flow": net_source,
            "net_sink_flow": net_sink,
        },
    )
