"""End-to-end pipeline for Project 19 — Data Network Optimization (Members 1 -> 6).

Usage:
    python main.py
    python main.py --network data/network.csv --params data/parameters.json --out results --figures figures
"""

from __future__ import annotations

import argparse
from pathlib import Path

from src.config import (
    DEFAULT_NETWORK_PATH,
    DEFAULT_PARAMETERS_PATH,
    FIGURES_DIR,
    RESULTS_DIR,
    load_parameters_obj,
)
from src.data_loader import load_edges, load_graph
from src.economic_model import solve_economic
from src.flow.edmonds_karp import edmonds_karp
from src.flow.ford_fulkerson import ford_fulkerson
from src.flow.min_cut import find_min_cut
from src.network import analyze_network
from src.reinforcement import solve_reinforcement_equal_split, solve_reinforcement_milp
from src.reporting import (
    build_master_summary,
    export_economic_table,
    export_flow_table,
    write_csv_rows,
    write_json,
)
from src.sensitivity import (
    scenario_capacity_arcs,
    scenario_prices_costs,
    scenario_reinforcement,
)
from src.validation import validate_flow_on_graph, validate_network
from src.visualization import (
    plot_economic_routing,
    plot_margin_vs_price,
    plot_max_flow_and_min_cut,
    plot_network_structure,
    plot_reinforcement_comparison,
)


def run_all(
    network_path: Path = DEFAULT_NETWORK_PATH,
    params_path: Path = DEFAULT_PARAMETERS_PATH,
    results_dir: Path = RESULTS_DIR,
    figures_dir: Path = FIGURES_DIR,
) -> dict:
    results_dir.mkdir(parents=True, exist_ok=True)
    figures_dir.mkdir(parents=True, exist_ok=True)

    # ── MEMBER 1: Data Loading, Modeling & Validation ───────────────────────
    params = load_parameters_obj(params_path)
    G = load_graph(network_path)
    edges = load_edges(network_path)
    net_val = validate_network(G, params)
    if not net_val.is_valid:
        raise ValueError(f"Network validation failed: {net_val.errors}")
    net_info = analyze_network(G, params.source, params.sink)
    plot_network_structure(G, figures_dir / "network_structure.png")

    # ── MEMBER 2: Ford–Fulkerson (DFS) ────────────────────────────────────
    ff_res = ford_fulkerson(G, params.source, params.sink)
    ff_val = validate_flow_on_graph(G, ff_res.flows, params.source, params.sink)
    assert ff_val.is_valid, f"Ford–Fulkerson flow invalid: {ff_val.errors}"
    export_flow_table(G, ff_res, results_dir / "ford_fulkerson_flows.csv")

    # ── MEMBER 3: Edmonds–Karp (BFS) & Minimum Cut ────────────────────────
    ek_res = edmonds_karp(G, params.source, params.sink)
    ek_val = validate_flow_on_graph(G, ek_res.flows, params.source, params.sink)
    assert ek_val.is_valid, f"Edmonds–Karp flow invalid: {ek_val.errors}"
    assert abs(ff_res.max_flow - ek_res.max_flow) <= 1e-8, "FF and EK max flows disagree!"

    cut_res = find_min_cut(G, ek_res)
    export_flow_table(G, ek_res, results_dir / "edmonds_karp_flows.csv")
    plot_max_flow_and_min_cut(G, ek_res, cut_res, figures_dir / "max_flow_min_cut.png")

    # ── MEMBER 4: Economic LP Optimization (SciPy/HiGHS) ──────────────────
    econ_res = solve_economic(G, params)
    assert econ_res.success and all(econ_res.validation.values()), "Economic LP failed validation."
    export_economic_table(G, econ_res, results_dir / "optimal_flows.csv")
    plot_economic_routing(G, econ_res, figures_dir / "economic_routing.png")

    # ── MEMBER 5: Capacity Reinforcement (Equal-Split & Exact MILP) ───────
    reinf_equal, combo_rows = solve_reinforcement_equal_split(G, params)
    reinf_milp = solve_reinforcement_milp(G, params, integer_additions=True, strictly_positive=True)
    write_csv_rows(combo_rows, results_dir / "reinforcement_equal_split_combinations.csv")
    plot_reinforcement_comparison(
        reinf_equal, reinf_milp, figures_dir / "reinforcement_comparison.png"
    )

    # ── MEMBER 6: Sensitivity Analysis ────────────────────────────────────
    price_cost_rows = scenario_prices_costs(edges)
    cap_rows = scenario_capacity_arcs(edges)
    reinf_sweep_rows = scenario_reinforcement(edges, budget=params.reinforcement_budget)

    write_csv_rows(price_cost_rows, results_dir / "sensitivity_prix_couts.csv")
    write_csv_rows(cap_rows, results_dir / "sensitivity_capacites_arcs.csv")
    write_csv_rows(reinf_sweep_rows, results_dir / "sensitivity_renforcement.csv")
    _, breakeven = plot_margin_vs_price(edges, figures_dir / "margin_vs_price.png")

    # ── MASTER SUMMARY EXPORT ─────────────────────────────────────────────
    summary = build_master_summary(
        network_info=net_info,
        ff_res=ff_res,
        ek_res=ek_res,
        cut_res=cut_res,
        econ_res=econ_res,
        reinf_equal=reinf_equal,
        reinf_milp=reinf_milp,
        price_cost_rows=price_cost_rows,
        breakeven_price=breakeven,
        hours_per_day=params.hours_per_day,
    )
    write_json(summary, results_dir / "pipeline_summary.json")

    print("=" * 72)
    print("PROJET 19 — PIPELINE COMPLET (MEMBRES 1 -> 6)")
    print("=" * 72)
    print(f"[M1] Réseau validé        : {net_info['num_nodes']} nœuds, {net_info['num_arcs']} arcs (DAG={net_info['is_dag']})")
    print(f"[M2] Ford-Fulkerson (DFS) : {ff_res.max_flow:.0f} Go/h ({ff_res.num_augmentations} augmentations)")
    print(f"[M3] Edmonds-Karp (BFS)   : {ek_res.max_flow:.0f} Go/h ({ek_res.num_augmentations} augmentations) | Coupe min = {cut_res.cut_capacity:.0f} Go/h ({len(cut_res.cut_arcs)} arcs)")
    print(f"[M4] Optimum économique   : {econ_res.delivered_flow:.0f} Go/h | Coût {econ_res.transport_cost_per_hour:.0f} €/h | Marge {econ_res.margin_per_hour:.2f} €/h ({econ_res.margin_per_day:.0f} €/j à 24h/j)")
    print(f"[M5] Renforcement (100/100): {reinf_equal.new_max_flow:.0f} Go/h (+{reinf_equal.throughput_gain:.0f} Go/h, +{reinf_equal.gain_percentage:.2f}%)")
    print(f"[M5] Renforcement (MILP)  : {reinf_milp.new_max_flow:.0f} Go/h (+{reinf_milp.throughput_gain:.0f} Go/h, +{reinf_milp.gain_percentage:.2f}%) | Coût {reinf_milp.reinforcement_cost:.0f} €/j")
    print(f"[M6] Seuil de rentabilité : {breakeven:.2f} €/Go | Scénarios exportés dans {results_dir}")
    print("=" * 72)

    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Project 19 optimization pipeline (M1 -> M6).")
    parser.add_argument("--network", type=Path, default=DEFAULT_NETWORK_PATH)
    parser.add_argument("--params", type=Path, default=DEFAULT_PARAMETERS_PATH)
    parser.add_argument("--out", type=Path, default=RESULTS_DIR)
    parser.add_argument("--figures", type=Path, default=FIGURES_DIR)
    args = parser.parse_args()
    run_all(args.network, args.params, args.out, args.figures)


if __name__ == "__main__":
    main()
