"""Unified CSV and JSON reporting utilities across Members 1 through 6."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any, Dict, List

import networkx as nx

from src.flow.results import CutResult, EconomicResult, FlowResult, ReinforcementResult


def write_csv_rows(rows: List[Dict[str, Any]], path: Path | str) -> Path:
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        return out
    fieldnames = list(dict.fromkeys(k for r in rows for k in r))
    with out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    return out


def write_json(payload: Dict[str, Any], path: Path | str) -> Path:
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
    return out


def export_flow_table(G: nx.DiGraph, flow_res: FlowResult, path: Path | str) -> Path:
    rows = []
    for u, v, data in G.edges(data=True):
        cap = float(data["capacity"])
        cost = float(data["cost"])
        f = float(flow_res.flows.get((u, v), 0.0))
        rows.append(
            {
                "source": u,
                "target": v,
                "capacity_Go_h": cap,
                "cost_EUR_Go": cost,
                "flow_Go_h": f,
                "utilization_pct": round((f / cap * 100.0) if cap > 0 else 0.0, 2),
                "is_saturated": abs(cap - f) <= 1e-8,
            }
        )
    return write_csv_rows(rows, path)


def export_economic_table(G: nx.DiGraph, econ_res: EconomicResult, path: Path | str) -> Path:
    rows = []
    for u, v, data in G.edges(data=True):
        cap = float(data["capacity"])
        cost = float(data["cost"])
        f = float(econ_res.flows.get((u, v), 0.0))
        rows.append(
            {
                "source": u,
                "target": v,
                "capacity_Go_h": cap,
                "cost_EUR_Go": cost,
                "optimal_flow_Go_h": round(f, 6),
                "utilization_pct": round((f / cap * 100.0) if cap > 0 else 0.0, 2),
                "arc_cost_EUR_h": round(f * cost, 4),
            }
        )
    return write_csv_rows(rows, path)


def build_master_summary(
    network_info: Dict[str, Any],
    ff_res: FlowResult,
    ek_res: FlowResult,
    cut_res: CutResult,
    econ_res: EconomicResult,
    reinf_equal: ReinforcementResult,
    reinf_milp: ReinforcementResult,
    price_cost_rows: List[Dict[str, Any]],
    breakeven_price: float,
    hours_per_day: float,
) -> Dict[str, Any]:
    """Assemble a single machine-readable JSON summary of all verified M1–M6 results."""
    return {
        "project": "Project 19 — Data Network Optimization: Maximum Flow and Minimum Cut",
        "member_1_network": {
            "nodes": network_info["num_nodes"],
            "arcs": network_info["num_arcs"],
            "layer_arc_counts": network_info["layer_arc_counts"],
            "is_dag": network_info["is_dag"],
        },
        "member_2_ford_fulkerson": {
            "algorithm": ff_res.algorithm,
            "max_flow_Go_h": ff_res.max_flow,
            "augmentations": ff_res.num_augmentations,
            "saturated_arcs_count": len(ff_res.saturated_arcs),
            "execution_time_ms": round(ff_res.execution_time_ms, 3),
        },
        "member_3_edmonds_karp_min_cut": {
            "algorithm": ek_res.algorithm,
            "max_flow_Go_h": ek_res.max_flow,
            "augmentations": ek_res.num_augmentations,
            "execution_time_ms": round(ek_res.execution_time_ms, 3),
            "min_cut_capacity_Go_h": cut_res.cut_capacity,
            "reachable_set_X": cut_res.reachable_set,
            "cut_arcs": [
                {"source": u, "target": v, "capacity_Go_h": cap}
                for u, v, cap in cut_res.cut_arcs
            ],
        },
        "member_4_economic_lp": {
            "status": econ_res.status,
            "delivered_flow_Go_h": round(econ_res.delivered_flow, 4),
            "selling_price_EUR_Go": econ_res.selling_price,
            "revenue_EUR_h": round(econ_res.revenue_per_hour, 2),
            "transport_cost_EUR_h": round(econ_res.transport_cost_per_hour, 2),
            "margin_EUR_h": round(econ_res.margin_per_hour, 2),
            "hours_per_day_assumption": hours_per_day,
            "margin_EUR_day": round(econ_res.margin_per_day, 2) if econ_res.margin_per_day is not None else None,
            "breakeven_price_EUR_Go": round(breakeven_price, 4),
            "active_arcs": econ_res.active_arcs,
            "saturated_arcs": econ_res.saturated_arcs,
            "validation": econ_res.validation,
        },
        "member_5_reinforcement": {
            "equal_split": {
                "method": reinf_equal.method,
                "initial_max_flow_Go_h": reinf_equal.initial_max_flow,
                "new_max_flow_Go_h": reinf_equal.new_max_flow,
                "verified_max_flow_Go_h": reinf_equal.verified_max_flow,
                "gain_Go_h": reinf_equal.throughput_gain,
                "gain_pct": round(reinf_equal.gain_percentage, 2),
                "cost_EUR_day": reinf_equal.reinforcement_cost,
                "selected_arcs": reinf_equal.selected_arcs,
                "assumptions": reinf_equal.assumptions,
            },
            "milp": {
                "method": reinf_milp.method,
                "status": reinf_milp.status,
                "initial_max_flow_Go_h": reinf_milp.initial_max_flow,
                "new_max_flow_Go_h": reinf_milp.new_max_flow,
                "verified_max_flow_Go_h": reinf_milp.verified_max_flow,
                "gain_Go_h": reinf_milp.throughput_gain,
                "gain_pct": round(reinf_milp.gain_percentage, 2),
                "cost_EUR_day": reinf_milp.reinforcement_cost,
                "selected_arcs": reinf_milp.selected_arcs,
                "assumptions": reinf_milp.assumptions,
            },
        },
        "member_6_sensitivity": {
            "price_and_cost_scenarios": price_cost_rows,
            "notes": [
                "Capacities are static within each run; shocks operate on fresh copies.",
                "Reinforcement grid sweep explores source-layer arcs (S -> D*) in 20 Go/h steps.",
            ],
        },
    }
