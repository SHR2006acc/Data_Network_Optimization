"""Economic flow optimization and exact-two capacity reinforcement."""
from __future__ import annotations

import numpy as np
from scipy.optimize import linprog, milp, Bounds, LinearConstraint
from scipy.sparse import lil_matrix
from .model import Network, validate_flow


def solve_economics(network: Network, params: dict, price: float | None = None,
                    cost_factor: float = 1.0) -> dict:
    n, m = len(network.nodes), len(network.arcs)
    source, sink = network.source, network.sink
    price = float(params["selling_price"] if price is None else price)
    node_idx = {v: i for i, v in enumerate(network.nodes)}
    # Flow on each original arc; objective is transport cost less sales revenue at sink.
    c = np.array([a.cost * cost_factor - (price if a.target == sink else 0.0) for a in network.arcs])
    eq_nodes = [v for v in network.nodes if v not in (source, sink)]
    aeq = np.zeros((len(eq_nodes), m))
    for r, v in enumerate(eq_nodes):
        for k, a in enumerate(network.arcs):
            aeq[r, k] = (1.0 if a.target == v else 0.0) - (1.0 if a.source == v else 0.0)
    delivery = np.array([1.0 if a.target == sink else 0.0 for a in network.arcs])
    result = linprog(c, A_ub=-delivery.reshape(1, -1),
                     b_ub=[-float(params["minimum_delivery"])], A_eq=aeq,
                     b_eq=np.zeros(len(eq_nodes)),
                     bounds=[(0.0, a.capacity) for a in network.arcs], method="highs")
    if not result.success:
        raise ValueError(f"Economic optimization failed: {result.message}")
    flows = {(a.source, a.target): float(result.x[k]) for k, a in enumerate(network.arcs)}
    check = validate_flow(network, flows)
    if not check["is_valid"] or check["flow_in_sink"] + 1e-7 < params["minimum_delivery"]:
        raise AssertionError("Economic solver returned an infeasible flow")
    delivered = sum(flows[(a.source, a.target)] for a in network.arcs if a.target == sink)
    transport = sum(a.cost * cost_factor * flows[(a.source, a.target)] for a in network.arcs)
    revenue, margin = price * delivered, price * delivered - transport
    hours = params.get("hours_per_day")
    return {"status": "optimal", "delivered_Go_h": delivered, "price_EUR_Go": price,
            "revenue_EUR_h": revenue, "transport_cost_EUR_h": transport,
            "margin_EUR_h": margin, "hours_per_day_assumption": hours,
            "margin_EUR_day": margin * hours if hours is not None else None,
            "flows": flows}


def optimize_reinforcement(network: Network, params: dict, eligible=None) -> dict:
    """MILP: choose exactly two saturated arcs and positive integer additions."""
    from .flow.algorithms import ford_fulkerson
    base_result = ford_fulkerson(network)
    eps = 1e-8
    eligible = eligible or [edge for edge, f in base_result.flows.items()
                            if abs(f - network.capacities()[edge]) <= eps]
    if len(eligible) < 2:
        raise ValueError("At least two saturated eligible arcs are required")
    m, q, n = len(network.arcs), len(eligible), len(network.nodes)
    arc_index = {(a.source, a.target): i for i, a in enumerate(network.arcs)}
    cap = float(params["reinforcement_budget"]) / float(params["capacity_extension_cost"])
    # x[0:m]=arc flows, z[m:m+q]=added capacities, y[m+q:m+2q]=binary selection.
    size = m + 2*q
    objective = np.zeros(size)
    for k, a in enumerate(network.arcs):
        if a.target == network.sink:
            objective[k] = -1.0
    rows, lows, highs = [], [], []
    for node in network.nodes:
        if node in (network.source, network.sink):
            continue
        row = np.zeros(size)
        for k, a in enumerate(network.arcs):
            if a.target == node: row[k] += 1
            if a.source == node: row[k] -= 1
        rows.append(row); lows.append(0); highs.append(0)
    # For each arc x - z <= original capacity.
    for j, edge in enumerate(eligible):
        k = arc_index[edge]
        row = np.zeros(size); row[k] = 1; row[m+j] = -1
        rows.append(row); lows.append(-np.inf); highs.append(network.capacities()[edge])
        row = np.zeros(size); row[m+j] = 1; row[m+q+j] = -cap
        rows.append(row); lows.append(-np.inf); highs.append(0)
        row = np.zeros(size); row[m+j] = -1; row[m+q+j] = 1
        rows.append(row); lows.append(-np.inf); highs.append(0)  # z >= y
    row = np.zeros(size); row[m+q:] = 1
    rows.append(row); lows.append(2); highs.append(2)
    row = np.zeros(size); row[m:m+q] = float(params["capacity_extension_cost"])
    rows.append(row); lows.append(-np.inf); highs.append(float(params["reinforcement_budget"]))
    constraint = LinearConstraint(np.array(rows), np.array(lows), np.array(highs))
    lb = np.zeros(size); ub = np.full(size, np.inf)
    for k, a in enumerate(network.arcs): ub[k] = a.capacity + cap
    for j in range(q): ub[m+j] = cap; ub[m+q+j] = 1
    integrality = np.zeros(size, dtype=int); integrality[m:] = 1
    result = milp(objective, integrality=integrality, bounds=Bounds(lb, ub), constraints=constraint,
                  options={"time_limit": 60})
    if not result.success:
        raise ValueError(f"Reinforcement MILP failed: {result.message}")
    additions = {edge: int(round(result.x[m+j])) for j, edge in enumerate(eligible)
                 if result.x[m+q+j] > .5}
    modified = type(network)([
        type(a)(a.source, a.target, a.capacity + additions.get((a.source, a.target), 0), a.cost)
        for a in network.arcs], list(network.nodes), network.source, network.sink)
    post = ford_fulkerson(modified)
    cost = sum(additions.values()) * float(params["capacity_extension_cost"])
    return {"status": "optimal", "method": "integer MILP; exact two arcs; positive additions",
            "eligible_arcs": [list(e) for e in eligible], "selected_additions_Go_h":
            [{"source": u, "target": v, "added_Go_h": amount} for (u, v), amount in additions.items()],
            "investment_EUR_day": cost, "budget_EUR_day": params["reinforcement_budget"],
            "baseline_max_flow_Go_h": base_result.value, "reinforced_max_flow_Go_h": post.value,
            "gain_Go_h": post.value-base_result.value, "flows": post.flows}
