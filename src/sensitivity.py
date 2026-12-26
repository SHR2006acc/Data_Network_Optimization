"""Sensitivity analysis for prices, transport costs, arc capacities, and reinforcement (Member 6).

Reuses the canonical validated data loader (`src.data_loader`) and Member 4's
economic LP formulation (`src.economic_model`), while preserving Member 6's
function signatures for test compatibility.

Note on scope:
- Baseline capacities are static within each scenario; every shock operates on a copy.
- `scenario_reinforcement` sweeps allocations across source-layer arcs (S -> D*) in
  `REINFORCE_STEP` (20 Go/h) increments — relevant because the baseline min-cut is {S},
  but not an exhaustive search over all 113 arcs.
"""

from __future__ import annotations

import itertools
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import networkx as nx
import pandas as pd

from src.config import DEFAULT_NETWORK_PATH
from src.data_loader import load_edges as _canonical_load_edges
from src.economic_model import solve_economic_model

SOURCE, SINK = "S", "T"
PRICE = 25.0                    # EUR/Go
MIN_DELIVERY = 225.0            # Go/h
EXT_COST_PER_UNIT_DAY = 40.0    # EUR per added Go/h per day
BUDGET_PER_DAY = 8000.0         # EUR/day
HOURS_PER_DAY = 24.0            # Modeling convention (explicitly labeled)
REINFORCE_STEP = 20             # Grid step (Go/h) for source-arc sweep


def load_edges(path: Path | str = DEFAULT_NETWORK_PATH) -> List[Dict[str, Any]]:
    """Load validated edge records from the canonical CSV loader."""
    return _canonical_load_edges(path)


def max_flow(edges: List[Dict[str, Any]]) -> Tuple[float, List[Tuple[str, str]]]:
    """Compute maximum flow and minimum cut on an edge list via NetworkX."""
    G = nx.DiGraph()
    for e in edges:
        G.add_edge(e["source"], e["target"], capacity=float(e["capacity"]))
    value, (reach, _) = nx.minimum_cut(G, SOURCE, SINK)
    cut = [(u, v) for u, v in G.edges if u in reach and v not in reach]
    return float(value), cut


def solve_margin(
    edges: List[Dict[str, Any]],
    price: float = PRICE,
    min_delivery: float = MIN_DELIVERY,
    cost_factor: float = 1.0,
    hours_per_day: float = HOURS_PER_DAY,
) -> Optional[Dict[str, Any]]:
    """Solve Member 4's economic LP on an edge list copy."""
    df = pd.DataFrame(edges)
    params = {
        "source": SOURCE,
        "sink": SINK,
        "selling_price": float(price),
        "minimum_delivery": float(min_delivery),
        "hours_per_day": float(hours_per_day),
    }
    res = solve_economic_model(df, params, price=price, cost_factor=cost_factor)
    if not res["success"]:
        return None
    return {
        "delivered_Go_h": res["delivered_flow"],
        "revenue_EUR_h": res["revenue"],
        "transport_cost_EUR_h": res["transportation_cost"],
        "margin_EUR_h": res["margin"],
        "margin_EUR_day": res["daily_margin"],
        "flows": res["flows"],
    }


def used_arcs(sol: Dict[str, Any]) -> set[Tuple[str, str]]:
    return {a for a, f in sol["flows"].items() if f > 1e-6}


def scenario_prices_costs(
    edges: List[Dict[str, Any]], base: Optional[Dict[str, Any]] = None
) -> List[Dict[str, Any]]:
    """Evaluate selling price ±10% and transport costs +10%."""
    if base is None:
        base = solve_margin(edges)
    assert base is not None

    cases = [
        ("reference", PRICE, 1.0),
        ("prix -10 %", PRICE * 0.9, 1.0),
        ("prix +10 %", PRICE * 1.1, 1.0),
        ("couts +10 %", PRICE, 1.1),
    ]
    base_arcs = used_arcs(base)
    rows: List[Dict[str, Any]] = []
    for name, price, cf in cases:
        sol = solve_margin(edges, price=price, cost_factor=cf)
        if sol is None:
            rows.append({"scenario": name, "status": "infaisable"})
            continue
        arcs = used_arcs(sol)
        rows.append(
            {
                "scenario": name,
                "price_EUR": round(price, 2),
                "cost_factor": cf,
                "delivered_Go_h": round(sol["delivered_Go_h"], 2),
                "margin_EUR_h": round(sol["margin_EUR_h"], 2),
                "margin_EUR_day": round(sol["margin_EUR_day"], 2),
                "arcs_added": len(arcs - base_arcs),
                "arcs_removed": len(base_arcs - arcs),
            }
        )
    return rows


def scenario_capacity_arcs(edges: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Evaluate single-arc outage (0%), -10%, and +10% capacity shocks on fresh copies."""
    base, _ = max_flow(edges)
    rows: List[Dict[str, Any]] = []
    for k, e in enumerate(edges):
        out: Dict[str, Any] = {
            "arc": f"{e['source']}-{e['target']}",
            "capacity": e["capacity"],
            "base_max_flow_Go_h": base,
        }
        for label, factor in (("panne", 0.0), ("minus10", 0.9), ("plus10", 1.1)):
            mod = [dict(x) for x in edges]
            mod[k]["capacity"] = e["capacity"] * factor
            value, _ = max_flow(mod)
            out[f"flow_{label}_Go_h"] = value
            out[f"delta_{label}_Go_h"] = round(value - base, 2)
        rows.append(out)
    rows.sort(key=lambda r: (r["delta_panne_Go_h"], r["arc"]))
    return rows


def scenario_reinforcement(
    edges: List[Dict[str, Any]],
    budget: float = BUDGET_PER_DAY,
    step: int = REINFORCE_STEP,
) -> List[Dict[str, Any]]:
    """Sweep budget allocations over source-layer arcs (S -> D*) in `step` Go/h increments.

    Scope note: restricts reinforcement to source-layer arcs (the baseline min-cut)
    on a discrete grid of `step` Go/h.
    """
    units_total = int(budget // EXT_COST_PER_UNIT_DAY)
    source_arcs = [k for k, e in enumerate(edges) if e["source"] == SOURCE]
    names = [f"{edges[k]['source']}-{edges[k]['target']}" for k in source_arcs]
    base, _ = max_flow(edges)
    steps = units_total // step
    rows: List[Dict[str, Any]] = []
    for combo in itertools.product(range(steps + 1), repeat=len(source_arcs)):
        if sum(combo) != steps:
            continue
        mod = [dict(x) for x in edges]
        for k, s in zip(source_arcs, combo):
            mod[k]["capacity"] += s * step
        value, _ = max_flow(mod)
        rows.append(
            {
                **{f"add_{n}": s * step for n, s in zip(names, combo)},
                "total_added": sum(combo) * step,
                "cost_EUR_day": sum(combo) * step * EXT_COST_PER_UNIT_DAY,
                "new_max_flow_Go_h": value,
                "gain_Go_h": round(value - base, 2),
            }
        )
    rows.sort(key=lambda r: -r["new_max_flow_Go_h"])
    return rows
