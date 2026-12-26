"""Economic Linear Programming optimization model (Member 4).

Maximizes net economic margin (selling_price * delivered_flow - transport_cost)
subject to intermediate flow conservation, arc capacity bounds, and minimum
contractual delivery, solved with SciPy's HiGHS LP solver.

Preserves Member 4's original helper functions (`load_data`, `get_intermediate_nodes`,
`build_objective`, `build_conservation_matrix`, `build_contract_constraint`,
`build_bounds`, `validate_solution`, `solve_economic_model`) and exposes
`solve_economic(...) -> EconomicResult` for the unified pipeline and Member 6.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import networkx as nx
import numpy as np
import pandas as pd
from scipy.optimize import linprog

from src.config import DEFAULT_NETWORK_PATH, DEFAULT_PARAMETERS_PATH, ProjectParameters
from src.data_loader import load_network_dataframe
from src.flow.results import EconomicResult

TOLERANCE = 1e-7


def load_data(
    network_path: Path | str = DEFAULT_NETWORK_PATH,
    parameters_path: Path | str = DEFAULT_PARAMETERS_PATH,
) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """Load and validate network.csv and parameters.json (Member 4 API)."""
    edges = load_network_dataframe(network_path)
    with Path(parameters_path).open("r", encoding="utf-8") as file:
        params = json.load(file)

    required_parameters = {"source", "sink", "selling_price", "minimum_delivery"}
    missing_params = required_parameters - set(params)
    if missing_params:
        raise ValueError(f"Missing parameters: {missing_params}")

    return edges, params


def get_intermediate_nodes(edges: pd.DataFrame, source: str, sink: str) -> List[str]:
    """Identify all intermediate nodes (D, K, V) excluding source and sink."""
    all_nodes = set(edges["source"]) | set(edges["target"])
    return sorted(all_nodes - {source, sink})


def build_objective(
    edges: pd.DataFrame, selling_price: float, sink: str, cost_factor: float = 1.0
) -> np.ndarray:
    """Construct objective vector c for linprog minimizing (transport_cost - revenue)."""
    c = edges["cost"].to_numpy(dtype=float).copy() * float(cost_factor)
    destination_arcs = edges["target"].to_numpy() == sink
    c[destination_arcs] -= float(selling_price)
    return c


def build_conservation_matrix(
    edges: pd.DataFrame, nodes: List[str]
) -> Tuple[np.ndarray, np.ndarray]:
    """Construct flow-conservation equality constraints A_eq @ x == 0."""
    n_nodes = len(nodes)
    n_arcs = len(edges)
    A_eq = np.zeros((n_nodes, n_arcs), dtype=float)

    sources = edges["source"].to_numpy()
    targets = edges["target"].to_numpy()

    for i, node in enumerate(nodes):
        A_eq[i, targets == node] += 1.0
        A_eq[i, sources == node] -= 1.0

    b_eq = np.zeros(n_nodes, dtype=float)
    return A_eq, b_eq


def build_contract_constraint(
    edges: pd.DataFrame, sink: str, minimum_delivery: float
) -> Tuple[np.ndarray, np.ndarray]:
    """Construct -sum(x_{i,T}) <= -minimum_delivery."""
    n_arcs = len(edges)
    A_ub = np.zeros((1, n_arcs), dtype=float)
    destination_arcs = edges["target"].to_numpy() == sink
    A_ub[0, destination_arcs] = -1.0
    b_ub = np.array([-float(minimum_delivery)], dtype=float)
    return A_ub, b_ub


def build_bounds(edges: pd.DataFrame) -> List[Tuple[float, float]]:
    """Construct individual arc capacity bounds 0 <= x_j <= capacity_j."""
    return [(0.0, float(cap)) for cap in edges["capacity"].to_numpy(dtype=float)]


def validate_solution(
    x: np.ndarray,
    A_eq: np.ndarray,
    b_eq: np.ndarray,
    A_ub: np.ndarray,
    b_ub: np.ndarray,
    capacities: np.ndarray,
    objective_value: float,
    margin: float,
    revenue: float,
    transportation_cost: float,
) -> Dict[str, bool]:
    """Independently verify LP feasibility and objective consistency."""
    conservation_ok = bool(np.allclose(A_eq @ x, b_eq, atol=TOLERANCE, rtol=0))
    contract_ok = bool(np.all(A_ub @ x <= b_ub + TOLERANCE))
    capacity_ok = bool(
        np.all(x >= -TOLERANCE) and np.all(x <= capacities + TOLERANCE)
    )
    objective_ok = bool(
        np.isclose(objective_value, transportation_cost - revenue, atol=TOLERANCE)
        and np.isclose(margin, revenue - transportation_cost, atol=TOLERANCE)
    )
    return {
        "conservation": conservation_ok,
        "contract": contract_ok,
        "capacity": capacity_ok,
        "objective": objective_ok,
    }


def solve_economic_model(
    edges: pd.DataFrame,
    params: Dict[str, Any],
    price: Optional[float] = None,
    cost_factor: float = 1.0,
) -> Dict[str, Any]:
    """Build and solve Member 4's economic LP model using SciPy/HiGHS."""
    source = str(params["source"])
    sink = str(params["sink"])
    selling_price = float(params["selling_price"] if price is None else price)
    minimum_delivery = float(params["minimum_delivery"])
    hours_per_day = params.get("hours_per_day")

    nodes = get_intermediate_nodes(edges, source, sink)
    c = build_objective(edges, selling_price, sink, cost_factor=cost_factor)
    A_eq, b_eq = build_conservation_matrix(edges, nodes)
    A_ub, b_ub = build_contract_constraint(edges, sink, minimum_delivery)
    bounds = build_bounds(edges)

    res = linprog(
        c=c,
        A_ub=A_ub,
        b_ub=b_ub,
        A_eq=A_eq,
        b_eq=b_eq,
        bounds=bounds,
        method="highs",
    )

    if not res.success:
        return {
            "success": False,
            "status": res.message,
            "delivered_flow": 0.0,
            "revenue": 0.0,
            "transportation_cost": 0.0,
            "margin": 0.0,
            "daily_margin": None,
            "hours_per_day": hours_per_day,
            "flows_df": None,
            "validation": {
                "conservation": False,
                "contract": False,
                "capacity": False,
                "objective": False,
            },
        }

    x = np.maximum(res.x, 0.0)
    capacities = edges["capacity"].to_numpy(dtype=float)
    unit_costs = edges["cost"].to_numpy(dtype=float) * float(cost_factor)
    dest_mask = edges["target"].to_numpy() == sink

    delivered = float(np.sum(x[dest_mask]))
    revenue = selling_price * delivered
    transport_cost = float(np.dot(unit_costs, x))
    margin = revenue - transport_cost
    daily_margin = margin * float(hours_per_day) if hours_per_day is not None else None

    validation = validate_solution(
        x=x,
        A_eq=A_eq,
        b_eq=b_eq,
        A_ub=A_ub,
        b_ub=b_ub,
        capacities=capacities,
        objective_value=float(res.fun),
        margin=margin,
        revenue=revenue,
        transportation_cost=transport_cost,
    )

    flows_df = edges.copy()
    flows_df["optimal_flow"] = x
    flows_df["utilization_pct"] = np.where(capacities > 0, (x / capacities) * 100.0, 0.0)
    flows_df["arc_cost_EUR_h"] = x * unit_costs
    flows_df["is_active"] = x > 1e-6
    flows_df["is_saturated"] = (capacities - x) <= 1e-6

    return {
        "success": True,
        "status": "Optimal",
        "solver_message": res.message,
        "delivered_flow": delivered,
        "selling_price": selling_price,
        "cost_factor": float(cost_factor),
        "revenue": revenue,
        "transportation_cost": transport_cost,
        "margin": margin,
        "hours_per_day": float(hours_per_day) if hours_per_day is not None else None,
        "daily_margin": daily_margin,
        "active_arcs": int(flows_df["is_active"].sum()),
        "saturated_arcs": int(flows_df["is_saturated"].sum()),
        "flows_df": flows_df,
        "flows": {
            (r.source, r.target): float(r.optimal_flow)
            for r in flows_df.itertuples(index=False)
        },
        "validation": validation,
    }


def solve_economic(
    network: pd.DataFrame | nx.DiGraph,
    params: ProjectParameters | Dict[str, Any],
    price: Optional[float] = None,
    cost_factor: float = 1.0,
) -> EconomicResult:
    """Unified pipeline wrapper returning a typed EconomicResult."""
    if isinstance(network, nx.DiGraph):
        edges_df = pd.DataFrame(
            [
                {
                    "source": u,
                    "target": v,
                    "capacity": float(d["capacity"]),
                    "cost": float(d["cost"]),
                }
                for u, v, d in network.edges(data=True)
            ]
        )
    else:
        edges_df = network.copy()

    param_dict = params.to_dict() if isinstance(params, ProjectParameters) else dict(params)
    raw = solve_economic_model(edges_df, param_dict, price=price, cost_factor=cost_factor)

    return EconomicResult(
        status=str(raw["status"]),
        success=bool(raw["success"]),
        delivered_flow=float(raw["delivered_flow"]),
        selling_price=float(raw.get("selling_price", param_dict["selling_price"])),
        cost_factor=float(raw.get("cost_factor", cost_factor)),
        revenue_per_hour=float(raw["revenue"]),
        transport_cost_per_hour=float(raw["transportation_cost"]),
        margin_per_hour=float(raw["margin"]),
        hours_per_day=raw["hours_per_day"],
        margin_per_day=raw["daily_margin"],
        flows=raw.get("flows", {}),
        active_arcs=int(raw.get("active_arcs", 0)),
        saturated_arcs=int(raw.get("saturated_arcs", 0)),
        validation=dict(raw["validation"]),
    )
