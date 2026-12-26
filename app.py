"""Interactive Streamlit dashboard backed by the unified Project 19 modules.

Usage:
    streamlit run app.py
"""

from __future__ import annotations

import tempfile
from pathlib import Path

import pandas as pd
import streamlit as st

from main import run_all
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
from src.sensitivity import scenario_capacity_arcs, scenario_prices_costs
from src.validation import validate_flow_on_graph, validate_network
from src.visualization import (
    plot_economic_routing,
    plot_margin_vs_price,
    plot_max_flow_and_min_cut,
    plot_network_structure,
    plot_reinforcement_comparison,
)

st.set_page_config(page_title="Data Network Optimization — Project 19", layout="wide")
st.title("Data Network Optimization — Project 19")
st.caption(
    "Maximum Flow, Minimum Cut, Economic LP, MILP Reinforcement & Sensitivity Analysis "
    "(ENSAM Casablanca · IAGI)"
)

with st.sidebar:
    st.header("Inputs")
    net_file = st.file_uploader("Network CSV (optional)", type=["csv"])
    params_file = st.file_uploader("Parameters JSON (optional)", type=["json"])
    command = st.selectbox(
        "Analysis Stage",
        [
            "Complete Pipeline",
            "Htalal Mohamed Rayan · Network Structure & Validation",
            "Marouan Ahmed · Ford–Fulkerson (DFS)",
            "Koukab Wiam · Edmonds–Karp (BFS) & Min-Cut",
            "Akioud Rayan · Economic Optimization (LP)",
            "Harir Ibtissam · Capacity Reinforcement (Equal-Split & MILP)",
            "Ilyasse Makaoui · Sensitivity Analysis",
        ],
    )
    run_btn = st.button("Re-run Analysis", type="primary")


def execute_view(cmd: str, net_path: Path, params_path: Path) -> None:
    params = load_parameters_obj(params_path)
    G = load_graph(net_path)
    edges = load_edges(net_path)

    with tempfile.TemporaryDirectory() as fig_tmp:
        tmp_dir = Path(fig_tmp)

        if cmd == "Complete Pipeline":
            summary = run_all(net_path, params_path, RESULTS_DIR, FIGURES_DIR)
            econ = solve_economic(G, params)
            plot_economic_routing(G, econ, FIGURES_DIR / "economic_routing.png")

            st.success("Full pipeline completed. Verified CSV/JSON outputs written to results/ and figures/.")
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Max Flow", f"{summary['member_3_edmonds_karp_min_cut']['max_flow_Go_h']:.0f} Go/h")
            c2.metric("Min Cut", f"{summary['member_3_edmonds_karp_min_cut']['min_cut_capacity_Go_h']:.0f} Go/h")
            c3.metric("Economic Margin", f"{summary['member_4_economic_lp']['margin_EUR_h']:.2f} €/h")
            c4.metric("Reinforced Flow", f"{summary['member_5_reinforcement']['milp']['new_max_flow_Go_h']:.0f} Go/h")

            for fig_name in [
                "network_structure.png",
                "max_flow_min_cut.png",
                "economic_routing.png",
                "reinforcement_comparison.png",
                "margin_vs_price.png",
            ]:
                fig_path = FIGURES_DIR / fig_name
                if fig_path.exists():
                    st.image(str(fig_path), caption=fig_path.stem.replace("_", " ").title(), width="stretch")

            with st.expander("Full Pipeline JSON Summary"):
                st.json(summary)

        elif cmd == "Htalal Mohamed Rayan · Network Structure & Validation":
            st.subheader("Htalal Mohamed Rayan · Network Structure & Validation")
            report = validate_network(G, params)
            info = analyze_network(G, params.source, params.sink)

            if report.is_valid:
                st.success(
                    f"Valid directed network: {info['num_nodes']} nodes, {info['num_arcs']} arcs "
                    f"(DAG={info['is_dag']})."
                )
            else:
                st.error(f"Validation errors: {report.errors}")

            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Nodes", info["num_nodes"])
            c2.metric("Directed Arcs", info["num_arcs"])
            c3.metric("Total Capacity", f"{info['total_capacity']:,.0f} Go/h")
            c4.metric("Acyclic (DAG)", "Yes" if info["is_dag"] else "No")

            fig_path = plot_network_structure(G, tmp_dir / "network_structure.png")
            st.image(str(fig_path), caption="Layered directed network (30 nodes, 113 arcs)", width="stretch")

            st.subheader("Arcs per Layer")
            layer_df = pd.DataFrame(
                [{"Layer": k, "Arc Count": v} for k, v in info["layer_arc_counts"].items()]
            )
            st.dataframe(layer_df, width="stretch")

            with st.expander("Detailed Network Metadata (JSON)"):
                st.json(info)

        elif cmd == "Marouan Ahmed · Ford–Fulkerson (DFS)":
            st.subheader("Marouan Ahmed · Ford–Fulkerson (DFS)")
            res = ford_fulkerson(G, params.source, params.sink)
            val = validate_flow_on_graph(G, res.flows, params.source, params.sink)

            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Maximum Flow (DFS)", f"{res.max_flow:.0f} Go/h")
            c2.metric("Augmentations", res.num_augmentations)
            c3.metric("Above Contract (225)", f"+{res.max_flow - params.minimum_delivery:.0f} Go/h")
            c4.metric("Flow Validation", "VALID" if val.is_valid else "INVALID")

            aug_df = pd.DataFrame(
                [
                    {
                        "Iteration": a.iteration,
                        "Augmenting Path": " -> ".join(a.path),
                        "Bottleneck (Go/h)": a.bottleneck,
                        "Cumulative Flow (Go/h)": a.cumulative_flow,
                    }
                    for a in res.augmentations
                ]
            )
            st.subheader("Cumulative Flow Progression (DFS)")
            st.line_chart(aug_df.set_index("Iteration")[["Cumulative Flow (Go/h)"]])
            st.subheader("Augmenting Paths Trace")
            st.dataframe(aug_df, width="stretch")

        elif cmd == "Koukab Wiam · Edmonds–Karp (BFS) & Min-Cut":
            st.subheader("Koukab Wiam · Edmonds–Karp (BFS) & Minimum Cut")
            ek = edmonds_karp(G, params.source, params.sink)
            cut = find_min_cut(G, ek)

            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Maximum Flow (BFS)", f"{ek.max_flow:.0f} Go/h")
            c2.metric("BFS Augmentations", ek.num_augmentations)
            c3.metric("Min-Cut Capacity", f"{cut.cut_capacity:.0f} Go/h")
            c4.metric("Critical Cut Arcs", len(cut.cut_arcs))

            fig_path = plot_max_flow_and_min_cut(G, ek, cut, tmp_dir / "max_flow_min_cut.png")
            st.image(
                str(fig_path),
                caption="Maximum flow and 5-arc minimum cut partition X = {S}",
                width="stretch",
            )

            st.subheader("Minimum Cut Arcs (Absolute Bottleneck)")
            st.dataframe(
                pd.DataFrame(
                    [
                        {
                            "Source": u,
                            "Target": v,
                            "Capacity (Go/h)": cap,
                            "Unit Cost (€/Go)": G[u][v]["cost"],
                        }
                        for u, v, cap in cut.cut_arcs
                    ]
                ),
                width="stretch",
            )

        elif cmd == "Akioud Rayan · Economic Optimization (LP)":
            st.subheader("Akioud Rayan · Economic Optimization (SciPy / HiGHS LP)")
            econ = solve_economic(G, params)

            c1, c2, c3, c4, c5 = st.columns(5)
            c1.metric("Delivered Flow", f"{econ.delivered_flow:.0f} Go/h")
            c2.metric("Revenue", f"{econ.revenue_per_hour:,.0f} €/h")
            c3.metric("Transport Cost", f"{econ.transport_cost_per_hour:,.0f} €/h")
            c4.metric("Hourly Margin", f"{econ.margin_per_hour:,.2f} €/h")
            c5.metric("Daily Margin (24h*)", f"{econ.margin_per_day:,.0f} €/day")

            fig_path = plot_economic_routing(G, econ, tmp_dir / "economic_routing.png")
            st.image(
                str(fig_path),
                caption="Optimal economic routing (25 active low-cost arcs carrying 225 Go/h)",
                width="stretch",
            )

            st.subheader("Active Arcs in Optimal LP Solution")
            active_rows = [
                {
                    "Source": u,
                    "Target": v,
                    "Capacity (Go/h)": float(G[u][v]["capacity"]),
                    "Unit Cost (€/Go)": float(G[u][v]["cost"]),
                    "Optimal Flow (Go/h)": round(f, 4),
                    "Arc Cost (€/h)": round(f * float(G[u][v]["cost"]), 2),
                }
                for (u, v), f in econ.flows.items()
                if f > 1e-6
            ]
            st.dataframe(pd.DataFrame(active_rows), width="stretch")

            with st.expander("Independent LP Feasibility & Objective Verification"):
                st.json(
                    {
                        "status": econ.status,
                        "active_arcs": econ.active_arcs,
                        "saturated_arcs": econ.saturated_arcs,
                        "hours_per_day_assumption": econ.hours_per_day,
                        "validation": econ.validation,
                    }
                )

        elif cmd == "Harir Ibtissam · Capacity Reinforcement (Equal-Split & MILP)":
            st.subheader("Harir Ibtissam · Capacity Reinforcement (Budget 8,000 €/day)")
            eq_res, _ = solve_reinforcement_equal_split(G, params)
            milp_res = solve_reinforcement_milp(G, params)

            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Initial Max Flow", f"{milp_res.initial_max_flow:.0f} Go/h")
            c2.metric("Equal-Split (100+100)", f"{eq_res.new_max_flow:.0f} Go/h", f"+{eq_res.throughput_gain:.0f} Go/h")
            c3.metric("Exact MILP (HiGHS)", f"{milp_res.new_max_flow:.0f} Go/h", f"+{milp_res.gain_percentage:.2f}%")
            c4.metric("Investment", f"{milp_res.reinforcement_cost:,.0f} €/day")

            fig_path = plot_reinforcement_comparison(eq_res, milp_res, tmp_dir / "reinforcement_comparison.png")
            st.image(str(fig_path), caption="Throughput gain before vs after reinforcement", width="stretch")

            col_a, col_b = st.columns(2)
            with col_a:
                st.subheader("MILP Selected Arcs")
                st.dataframe(pd.DataFrame(milp_res.selected_arcs), width="stretch")
            with col_b:
                st.subheader("Equal-Split Selected Arcs")
                st.dataframe(pd.DataFrame(eq_res.selected_arcs), width="stretch")

        else:
            st.subheader("Ilyasse Makaoui · Sensitivity Analysis")
            pc_rows = scenario_prices_costs(edges)
            cap_rows = scenario_capacity_arcs(edges)
            fig_path, breakeven = plot_margin_vs_price(edges, tmp_dir / "margin_vs_price.png")

            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Breakeven Price", f"{breakeven:.2f} €/Go")
            c2.metric("Price −10% (22.50 €)", f"{pc_rows[1]['margin_EUR_h']:.2f} €/h")
            c3.metric("Price +10% (27.50 €)", f"{pc_rows[2]['margin_EUR_h']:.2f} €/h")
            c4.metric("Transport Costs +10%", f"{pc_rows[3]['margin_EUR_h']:.2f} €/h")

            st.image(str(fig_path), caption="Economic margin and delivered flow vs selling price", width="stretch")

            st.subheader("Price & Cost Scenarios")
            st.dataframe(pd.DataFrame(pc_rows), width="stretch")
            st.subheader("Top 10 Most Critical Arcs (Single-Arc Outage Impact)")
            st.dataframe(pd.DataFrame(cap_rows[:10]), width="stretch")


# Render selected view immediately (and re-run on button click or file upload)
if net_file or params_file:
    with tempfile.TemporaryDirectory() as tmp:
        npath = Path(tmp) / "network.csv"
        ppath = Path(tmp) / "parameters.json"
        npath.write_bytes(net_file.getvalue() if net_file else DEFAULT_NETWORK_PATH.read_bytes())
        ppath.write_bytes(params_file.getvalue() if params_file else DEFAULT_PARAMETERS_PATH.read_bytes())
        execute_view(command, npath, ppath)
else:
    execute_view(command, DEFAULT_NETWORK_PATH, DEFAULT_PARAMETERS_PATH)
