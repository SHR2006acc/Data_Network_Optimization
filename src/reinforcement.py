"""Capacity reinforcement optimization — Equal-split & MILP scenarios (Member 5).

Selects exactly `reinforced_arc_count` (default 2) baseline-saturated arcs under
the daily budget (`reinforcement_budget` = 8,000 EUR/day at 40 EUR per added Go/h
per day) to maximize post-reinforcement throughput.

Provides two distinct, documented scenarios:
1. `solve_reinforcement_equal_split`: enumerates all pairs of baseline-saturated arcs
   with an equal budget split (100 + 100 Go/h).
2. `solve_reinforcement_milp`: solves the exact Mixed-Integer Linear Program using
   `scipy.optimize.milp` (HiGHS), then independently verifies the reinforced flow
   on a copied graph via Edmonds–Karp.
"""

from __future__ import annotations

from itertools import combinations
from typing import Any, Dict, List, Optional, Tuple

import networkx as nx
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

from src.config import ProjectParameters
from src.flow.edmonds_karp import edmonds_karp
from src.flow.results import ReinforcementResult


def _params_dict(params: ProjectParameters | Dict[str, Any]) -> Dict[str, Any]:
    return params.to_dict() if isinstance(params, ProjectParameters) else dict(params)


def get_baseline_saturated_arcs(
    G: nx.DiGraph, source: str = "S", sink: str = "T"
) -> Tuple[float, List[Tuple[str, str]]]:
    """Compute baseline max flow (Edmonds–Karp) and list of saturated arcs."""
    base = edmonds_karp(G, source, sink)
    return base.max_flow, base.saturated_arcs


def solve_reinforcement_equal_split(
    G: nx.DiGraph,
    params: ProjectParameters | Dict[str, Any],
    candidate_arcs: Optional[List[Tuple[str, str]]] = None,
) -> Tuple[ReinforcementResult, List[Dict[str, Any]]]:
    """Scenario A: Test all pairs of baseline-saturated arcs with equal budget split."""
    p = _params_dict(params)
    source = str(p["source"])
    sink = str(p["sink"])
    budget = float(p["reinforcement_budget"])
    ext_cost = float(p["capacity_extension_cost"])
    k_arcs = int(p["reinforced_arc_count"])

    if ext_cost <= 0:
        raise ValueError("Extension cost must be strictly positive.")

    initial_flow, default_candidates = get_baseline_saturated_arcs(G, source, sink)
    candidates = list(candidate_arcs) if candidate_arcs is not None else default_candidates
    if len(candidates) < k_arcs:
        raise ValueError(
            f"Need at least {k_arcs} candidate saturated arcs, found {len(candidates)}."
        )

    total_added = int(budget // ext_cost)
    added_per_arc = total_added // k_arcs
    actual_total_added = added_per_arc * k_arcs
    actual_cost = actual_total_added * ext_cost

    combinations_rows: List[Dict[str, Any]] = []
    for pair in combinations(candidates, k_arcs):
        G_copy = G.copy()
        for u, v in pair:
            G_copy[u][v]["capacity"] = float(G_copy[u][v]["capacity"]) + added_per_arc
        res = edmonds_karp(G_copy, source, sink)
        combinations_rows.append(
            {
                "arc_1": f"{pair[0][0]}-{pair[0][1]}",
                "arc_2": f"{pair[1][0]}-{pair[1][1]}",
                "added_capacity_1": added_per_arc,
                "added_capacity_2": added_per_arc,
                "total_added_capacity": actual_total_added,
                "reinforcement_cost": actual_cost,
                "new_max_flow": res.max_flow,
                "gain": res.max_flow - initial_flow,
                "_pair": pair,
            }
        )

    combinations_rows.sort(
        key=lambda r: (-r["gain"], r["arc_1"], r["arc_2"])
    )
    best = combinations_rows[0]
    best_pair = best["_pair"]

    # Independent verification on fresh copy
    G_verify = G.copy()
    selected_details: List[Dict[str, Any]] = []
    for u, v in best_pair:
        init_cap = float(G[u][v]["capacity"])
        new_cap = init_cap + added_per_arc
        G_verify[u][v]["capacity"] = new_cap
        selected_details.append(
            {
                "source": u,
                "target": v,
                "initial_capacity": init_cap,
                "added_capacity": float(added_per_arc),
                "new_capacity": new_cap,
            }
        )
    verified_flow = edmonds_karp(G_verify, source, sink).max_flow

    clean_rows = [
        {k: v for k, v in row.items() if k != "_pair"} for row in combinations_rows
    ]

    gain = best["new_max_flow"] - initial_flow
    result = ReinforcementResult(
        method="Equal-Split Enumeration (100 + 100 Go/h)",
        status="Best among equal-split pairs",
        initial_max_flow=initial_flow,
        new_max_flow=best["new_max_flow"],
        throughput_gain=gain,
        gain_percentage=(gain / initial_flow * 100.0) if initial_flow > 0 else 0.0,
        selected_arcs=selected_details,
        total_added_capacity=float(actual_total_added),
        reinforcement_cost=float(actual_cost),
        budget=budget,
        verified_max_flow=verified_flow,
        assumptions={
            "exact_arc_count": k_arcs,
            "equal_split": True,
            "integer_additions": True,
            "strictly_positive_per_selected_arc": True,
            "candidate_pool": f"{len(candidates)} baseline-saturated arcs",
        },
    )
    return result, clean_rows


def solve_reinforcement_milp(
    G: nx.DiGraph,
    params: ProjectParameters | Dict[str, Any],
    candidate_arcs: Optional[List[Tuple[str, str]]] = None,
    integer_additions: bool = True,
    strictly_positive: bool = True,
) -> ReinforcementResult:
    """Scenario B: Exact MILP maximizing post-reinforcement max flow (SciPy/HiGHS).

    Decision variables:
      - f_a >= 0 for each network arc a in E (continuous flow)
      - y_c in {0, 1} for each candidate saturated arc c (selection indicator)
      - x_c >= 0 for each candidate saturated arc c (added capacity, integer if configured)
      - F >= 0 (total net flow from S to T)
    """
    p = _params_dict(params)
    source = str(p["source"])
    sink = str(p["sink"])
    budget = float(p["reinforcement_budget"])
    ext_cost = float(p["capacity_extension_cost"])
    k_arcs = int(p["reinforced_arc_count"])
    min_delivery = float(p["minimum_delivery"])

    if ext_cost <= 0:
        raise ValueError("Extension cost must be strictly positive.")

    initial_flow, default_candidates = get_baseline_saturated_arcs(G, source, sink)
    candidates = list(candidate_arcs) if candidate_arcs is not None else default_candidates
    if len(candidates) < k_arcs:
        raise ValueError(
            f"Need at least {k_arcs} candidate saturated arcs, found {len(candidates)}."
        )

    nodes = sorted(G.nodes())
    arcs = list(G.edges())
    n_arcs = len(arcs)
    n_cand = len(candidates)
    cand_map = {arc: idx for idx, arc in enumerate(candidates)}
    max_added = float(int(budget // ext_cost) if integer_additions else (budget / ext_cost))

    # Variable layout: [f_0..f_{n_arcs-1}, y_0..y_{n_cand-1}, x_0..x_{n_cand-1}, F]
    n_vars = n_arcs + 2 * n_cand + 1
    idx_y = n_arcs
    idx_x = n_arcs + n_cand
    idx_F = n_arcs + 2 * n_cand

    # Objective: maximize F  <=>  minimize -F
    c_obj = np.zeros(n_vars, dtype=float)
    c_obj[idx_F] = -1.0

    # Integrality: 0=continuous, 1=integer
    integrality = np.zeros(n_vars, dtype=int)
    integrality[idx_y : idx_y + n_cand] = 1
    if integer_additions:
        integrality[idx_x : idx_x + n_cand] = 1

    # Variable bounds
    lb = np.zeros(n_vars, dtype=float)
    ub = np.full(n_vars, np.inf, dtype=float)
    for a, (u, v) in enumerate(arcs):
        cap = float(G[u][v]["capacity"])
        ub[a] = cap + max_added if (u, v) in cand_map else cap
    ub[idx_y : idx_y + n_cand] = 1.0
    ub[idx_x : idx_x + n_cand] = max_added
    lb[idx_F] = min_delivery

    rows: List[np.ndarray] = []
    lhs_list: List[float] = []
    rhs_list: List[float] = []

    def add_constraint(coeffs: Dict[int, float], lhs: float, rhs: float) -> None:
        row = np.zeros(n_vars, dtype=float)
        for j, val in coeffs.items():
            row[j] += val
        rows.append(row)
        lhs_list.append(lhs)
        rhs_list.append(rhs)

    # 1. Exact number of selected candidate arcs: sum(y_c) == k_arcs
    add_constraint({idx_y + c: 1.0 for c in range(n_cand)}, float(k_arcs), float(k_arcs))

    # 2. Budget constraint: ext_cost * sum(x_c) <= budget
    add_constraint({idx_x + c: ext_cost for c in range(n_cand)}, -np.inf, budget)

    # 3. Linking constraints: x_c <= max_added * y_c  (and x_c >= y_c if strictly_positive)
    for c in range(n_cand):
        add_constraint({idx_x + c: 1.0, idx_y + c: -max_added}, -np.inf, 0.0)
        if strictly_positive:
            add_constraint({idx_x + c: 1.0, idx_y + c: -1.0}, 0.0, np.inf)

    # 4. Arc capacity constraints: f_a - x_c <= cap_a for candidate arcs
    for a, (u, v) in enumerate(arcs):
        cap = float(G[u][v]["capacity"])
        if (u, v) in cand_map:
            c_idx = cand_map[(u, v)]
            add_constraint({a: 1.0, idx_x + c_idx: -1.0}, -np.inf, cap)

    # 5. Flow conservation at intermediate nodes
    for node in nodes:
        if node in (source, sink):
            continue
        coeffs: Dict[int, float] = {}
        for a, (u, v) in enumerate(arcs):
            if v == node:
                coeffs[a] = coeffs.get(a, 0.0) + 1.0
            if u == node:
                coeffs[a] = coeffs.get(a, 0.0) - 1.0
        add_constraint(coeffs, 0.0, 0.0)

    # 6. Total flow F == net outflow from source == net inflow to sink
    src_coeffs: Dict[int, float] = {idx_F: -1.0}
    snk_coeffs: Dict[int, float] = {idx_F: -1.0}
    for a, (u, v) in enumerate(arcs):
        if u == source:
            src_coeffs[a] = src_coeffs.get(a, 0.0) + 1.0
        if v == source:
            src_coeffs[a] = src_coeffs.get(a, 0.0) - 1.0
        if v == sink:
            snk_coeffs[a] = snk_coeffs.get(a, 0.0) + 1.0
        if u == sink:
            snk_coeffs[a] = snk_coeffs.get(a, 0.0) - 1.0
    add_constraint(src_coeffs, 0.0, 0.0)
    add_constraint(snk_coeffs, 0.0, 0.0)

    A = np.vstack(rows)
    constraint = LinearConstraint(A, np.array(lhs_list), np.array(rhs_list))
    bounds = Bounds(lb, ub)

    sol = milp(c=c_obj, integrality=integrality, bounds=bounds, constraints=constraint)
    if not sol.success:
        raise RuntimeError(f"Reinforcement MILP did not reach optimality: {sol.message}")

    x_sol = sol.x
    new_flow = float(x_sol[idx_F])
    selected_details: List[Dict[str, Any]] = []
    G_verify = G.copy()

    for c_idx, (u, v) in enumerate(candidates):
        if x_sol[idx_y + c_idx] > 0.5:
            added = float(round(x_sol[idx_x + c_idx])) if integer_additions else float(x_sol[idx_x + c_idx])
            init_cap = float(G[u][v]["capacity"])
            new_cap = init_cap + added
            G_verify[u][v]["capacity"] = new_cap
            selected_details.append(
                {
                    "source": u,
                    "target": v,
                    "initial_capacity": init_cap,
                    "added_capacity": added,
                    "new_capacity": new_cap,
                }
            )

    total_added = sum(item["added_capacity"] for item in selected_details)
    reinforcement_cost = total_added * ext_cost
    verified_flow = edmonds_karp(G_verify, source, sink).max_flow

    if abs(verified_flow - new_flow) > 1e-6:
        raise AssertionError(
            f"MILP flow ({new_flow}) does not match independent Edmonds–Karp ({verified_flow})."
        )

    gain = new_flow - initial_flow
    return ReinforcementResult(
        method="Exact MILP (SciPy/HiGHS)",
        status="Optimal",
        initial_max_flow=initial_flow,
        new_max_flow=new_flow,
        throughput_gain=gain,
        gain_percentage=(gain / initial_flow * 100.0) if initial_flow > 0 else 0.0,
        selected_arcs=selected_details,
        total_added_capacity=total_added,
        reinforcement_cost=reinforcement_cost,
        budget=budget,
        verified_max_flow=verified_flow,
        assumptions={
            "exact_arc_count": k_arcs,
            "integer_additions": integer_additions,
            "strictly_positive_per_selected_arc": strictly_positive,
            "candidate_pool": f"{len(candidates)} baseline-saturated arcs",
        },
    )
