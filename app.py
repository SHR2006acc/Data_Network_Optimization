"""Interactive Streamlit dashboard backed by the unified Project 19 modules (M1 -> M6).

Usage:
    streamlit run app.py
"""

from __future__ import annotations

import tempfile
from pathlib import Path

import pandas as pd
import streamlit as st

from main import run_all
from src.config import DEFAULT_NETWORK_PATH, DEFAULT_PARAMETERS_PATH, FIGURES_DIR, RESULTS_DIR, load_parameters_obj
from src.data_loader import load_edges, load_graph
from src.economic_model import solve_economic
from src.flow.edmonds_karp import edmonds_karp
from src.flow.ford_fulkerson import ford_fulkerson
from src.flow.min_cut import find_min_cut
from src.network import analyze_network
from src.reinforcement import solve_reinforcement_equal_split, solve_reinforcement_milp
from src.sensitivity import scenario_capacity_arcs, scenario_prices_costs
from src.validation import validate_network

st.set_page_config(page_title="Data Network Optimization — Project 19", layout="wide")
st.title("Data Network Optimization — Project 19")
st.caption("Maximum Flow, Minimum Cut, Economic LP, MILP Reinforcement & Sensitivity Analysis (ENSAM Casablanca · IAGI)")

with st.sidebar:
    st.header("Inputs")
    net_file = st.file_uploader("Network CSV (optional)", type=["csv"])
    params_file = st.file_uploader("Parameters JSON (optional)", type=["json"])
    command = st.selectbox(
        "Analysis Stage",
        [
            "Complete Pipeline",
            "Htalal Mohamed Rayan · Validate Network",
            "Marouan Ahmed · Ford–Fulkerson (DFS)",
            "Koukab Wiam · Edmonds–Karp (BFS) & Min-Cut",
            "Akioud Rayan · Economic Optimization (LP)",
            "Harir Ibtissam · Capacity Reinforcement (Equal-Split & MILP)",
            "Ilyasse Makaoui · Sensitivity Analysis",
        ],
    )
    run_btn = st.button("Run Analysis", type="primary")


def execute_view(cmd: str, net_path: Path, params_path: Path) -> None:
    params = load_parameters_obj(params_path)
    G = load_graph(net_path)
    edges = load_edges(net_path)

    if cmd == "Complete Pipeline":
        summary = run_all(net_path, params_path, RESULTS_DIR, FIGURES_DIR)
        st.success("Full pipeline completed. Verified CSV/JSON outputs written to results/ and figures/.")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Max Flow", f"{summary['member_3_edmonds_karp_min_cut']['max_flow_Go_h']:.0f} Go/h")
        c2.metric("Min Cut", f"{summary['member_3_edmonds_karp_min_cut']['min_cut_capacity_Go_h']:.0f} Go/h")
        c3.metric("Economic Margin", f"{summary['member_4_economic_lp']['margin_EUR_h']:.2f} €/h")
        c4.metric("Reinforced Flow", f"{summary['member_5_reinforcement']['milp']['new_max_flow_Go_h']:.0f} Go/h")
        st.json(summary)
        for fig in sorted(FIGURES_DIR.glob("*.png")):
            st.image(str(fig), caption=fig.stem.replace("_", " ").title())

    elif cmd == "Htalal Mohamed Rayan · Validate Network":
        report = validate_network(G, params)
        info = analyze_network(G, params.source, params.sink)
        if report.is_valid:
            st.success(f"Valid directed network: {info['num_nodes']} nodes, {info['num_arcs']} arcs (DAG={info['is_dag']}).")
        else:
            st.error(f"Validation errors: {report.errors}")
        st.json(info)

    elif cmd == "Marouan Ahmed · Ford–Fulkerson (DFS)":
        res = ford_fulkerson(G, params.source, params.sink)
        st.metric("Maximum Flow (DFS)", f"{res.max_flow:.0f} Go/h", f"{res.num_augmentations} augmentations")
        st.dataframe(
            pd.DataFrame(
                [
                    {"iteration": a.iteration, "path": " -> ".join(a.path), "bottleneck": a.bottleneck, "cumulative": a.cumulative_flow}
                    for a in res.augmentations
                ]
            )
        )

    elif cmd == "Koukab Wiam · Edmonds–Karp (BFS) & Min-Cut":
        ek = edmonds_karp(G, params.source, params.sink)
        cut = find_min_cut(G, ek)
        c1, c2 = st.columns(2)
        c1.metric("Maximum Flow (BFS)", f"{ek.max_flow:.0f} Go/h", f"{ek.num_augmentations} augmentations")
        c2.metric("Minimum Cut Capacity", f"{cut.cut_capacity:.0f} Go/h", f"{len(cut.cut_arcs)} cut arcs")
        st.dataframe(pd.DataFrame([{"source": u, "target": v, "capacity_Go_h": cap} for u, v, cap in cut.cut_arcs]))

    elif cmd == "Akioud Rayan · Economic Optimization (LP)":
        econ = solve_economic(G, params)
        c1, c2, c3 = st.columns(3)
        c1.metric("Delivered Flow", f"{econ.delivered_flow:.0f} Go/h")
        c2.metric("Transport Cost", f"{econ.transport_cost_per_hour:.0f} €/h")
        c3.metric("Hourly Margin", f"{econ.margin_per_hour:.2f} €/h")
        st.json(
            {
                "status": econ.status,
                "revenue_EUR_h": econ.revenue_per_hour,
                "margin_EUR_day_24h": econ.margin_per_day,
                "active_arcs": econ.active_arcs,
                "validation": econ.validation,
            }
        )

    elif cmd == "Harir Ibtissam · Capacity Reinforcement (Equal-Split & MILP)":
        eq_res, _ = solve_reinforcement_equal_split(G, params)
        milp_res = solve_reinforcement_milp(G, params)
        c1, c2 = st.columns(2)
        c1.metric("Equal-Split (100+100)", f"{eq_res.new_max_flow:.0f} Go/h", f"+{eq_res.throughput_gain:.0f} Go/h")
        c2.metric("Exact MILP (HiGHS)", f"{milp_res.new_max_flow:.0f} Go/h", f"+{milp_res.throughput_gain:.0f} Go/h")
        st.subheader("MILP Selected Arcs")
        st.dataframe(pd.DataFrame(milp_res.selected_arcs))

    else:
        st.subheader("Price & Cost Scenarios")
        st.dataframe(pd.DataFrame(scenario_prices_costs(edges)))
        st.subheader("Top 10 Most Critical Arcs (Outage Impact)")
        st.dataframe(pd.DataFrame(scenario_capacity_arcs(edges)[:10]))


if run_btn:
    if net_file or params_file:
        with tempfile.TemporaryDirectory() as tmp:
            npath = Path(tmp) / "network.csv"
            ppath = Path(tmp) / "parameters.json"
            npath.write_bytes(net_file.getvalue() if net_file else DEFAULT_NETWORK_PATH.read_bytes())
            ppath.write_bytes(params_file.getvalue() if params_file else DEFAULT_PARAMETERS_PATH.read_bytes())
            execute_view(command, npath, ppath)
    else:
        execute_view(command, DEFAULT_NETWORK_PATH, DEFAULT_PARAMETERS_PATH)
