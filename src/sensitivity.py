"""Reproducible price, cost and per-arc capacity sensitivity."""
from __future__ import annotations
from .economics import solve_economics
from .flow.algorithms import ford_fulkerson
from .model import Network, Arc


def _copy_with(network, arcs):
    return Network(arcs, list(network.nodes), network.source, network.sink)


def run_sensitivity(network: Network, params: dict) -> dict:
    price = float(params["selling_price"])
    cases = [("baseline", price, 1.0), ("price_minus_10pct", .9*price, 1.0),
             ("price_plus_10pct", 1.1*price, 1.0), ("costs_plus_10pct", price, 1.1)]
    economics = []
    for name, p, cf in cases:
        r = solve_economics(network, params, p, cf)
        economics.append({"scenario": name, "price_EUR_Go": p, "cost_factor": cf,
                          "delivered_Go_h": r["delivered_Go_h"], "margin_EUR_h": r["margin_EUR_h"],
                          "margin_EUR_day": r["margin_EUR_day"]})
    base = ford_fulkerson(network).value
    capacities = []
    for i, arc in enumerate(network.arcs):
        for name, factor in [("outage", 0.0), ("minus_10pct", .9), ("plus_10pct", 1.1)]:
            arcs = list(network.arcs)
            arcs[i] = Arc(arc.source, arc.target, arc.capacity*factor, arc.cost)
            # The loader forbids zero capacity, but scenario networks may contain outages.
            scenario = _copy_with(network, arcs)
            value = ford_fulkerson(scenario).value
            capacities.append({"arc": f"{arc.source}->{arc.target}", "scenario": name,
                               "capacity_Go_h": arc.capacity*factor, "max_flow_Go_h": value,
                               "delta_Go_h": value-base})
    return {"baseline_max_flow_Go_h": base, "price_cost_scenarios": economics,
            "capacity_scenarios": capacities,
            "assumption": "Capacities are fixed during each run; each scenario starts from original input."}
