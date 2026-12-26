"""Validated network loading and shared result types."""
from __future__ import annotations

import csv
import json
import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class Arc:
    source: str
    target: str
    capacity: float
    cost: float


@dataclass
class Network:
    arcs: list[Arc]
    nodes: list[str]
    source: str = "S"
    sink: str = "T"

    def capacities(self) -> dict[tuple[str, str], float]:
        return {(a.source, a.target): a.capacity for a in self.arcs}


@dataclass
class FlowResult:
    source: str
    sink: str
    value: float
    flows: dict[tuple[str, str], float]
    algorithm: str
    paths: list[dict[str, Any]] = field(default_factory=list)
    residual: dict[tuple[str, str], float] = field(default_factory=dict)


def load_parameters(path: str | Path) -> dict[str, Any]:
    with Path(path).open(encoding="utf-8") as f:
        return json.load(f)


def load_network(path: str | Path, parameters: dict[str, Any] | None = None) -> Network:
    """Load the one canonical edge schema and reject ambiguous input."""
    path = Path(path)
    with path.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        required = {"source", "target", "capacity", "cost"}
        if not reader.fieldnames or not required.issubset(reader.fieldnames):
            raise ValueError(f"CSV must contain columns {sorted(required)}")
        arcs, seen = [], set()
        for line, row in enumerate(reader, 2):
            u, v = (row.get("source") or "").strip(), (row.get("target") or "").strip()
            if not u or not v:
                raise ValueError(f"Line {line}: source and target must be nonempty")
            if u == v:
                raise ValueError(f"Line {line}: self-loop {u}->{v} is not supported")
            if (u, v) in seen:
                raise ValueError(f"Line {line}: duplicate directed arc {u}->{v}")
            seen.add((u, v))
            try:
                cap, cost = float(row["capacity"]), float(row["cost"])
            except (TypeError, ValueError) as exc:
                raise ValueError(f"Line {line}: capacity and cost must be numeric") from exc
            if not math.isfinite(cap) or cap <= 0:
                raise ValueError(f"Line {line}: capacity must be finite and positive")
            if not math.isfinite(cost) or cost < 0:
                raise ValueError(f"Line {line}: cost must be finite and nonnegative")
            arcs.append(Arc(u, v, cap, cost))
    nodes = sorted({n for a in arcs for n in (a.source, a.target)})
    params = parameters or {}
    source, sink = params.get("source", "S"), params.get("sink", "T")
    if source not in nodes or sink not in nodes or source == sink:
        raise ValueError("Configured source and sink must be distinct network nodes")
    if any(a.target == source for a in arcs) or any(a.source == sink for a in arcs):
        raise ValueError("Source must have no incoming arcs and sink no outgoing arcs")
    return Network(arcs, nodes, source, sink)


def validate_flow(network: Network, flows: dict[tuple[str, str], float], tol: float = 1e-7) -> dict[str, Any]:
    cap = network.capacities()
    capacity_violations, conservation_violations = [], []
    net = {n: 0.0 for n in network.nodes}
    for edge, value in flows.items():
        if edge not in cap:
            capacity_violations.append(f"Unknown arc {edge}")
            continue
        if value < -tol or value > cap[edge] + tol:
            capacity_violations.append(f"{edge}: flow {value} outside [0, {cap[edge]}]")
        net[edge[0]] -= value
        net[edge[1]] += value
    for n in network.nodes:
        if n not in (network.source, network.sink) and abs(net[n]) > tol:
            conservation_violations.append(f"{n}: net inflow {net[n]}")
    source_value, sink_value = -net[network.source], net[network.sink]
    if abs(source_value - sink_value) > tol:
        conservation_violations.append("Source and sink flow values differ")
    return {"is_valid": not capacity_violations and not conservation_violations,
            "flow_value": source_value, "flow_out_source": source_value, "flow_in_sink": sink_value,
            "capacity_violations": capacity_violations, "conservation_violations": conservation_violations}
