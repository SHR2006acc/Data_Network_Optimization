"""Interactive Streamlit dashboard backed by the shared application modules."""
from pathlib import Path
import tempfile
import streamlit as st
from src.workflow import run_loaded_workflow
from src.model import load_network, load_parameters
from src.flow.algorithms import ford_fulkerson, edmonds_karp, minimum_cut
from src.economics import solve_economics, optimize_reinforcement
from src.sensitivity import run_sensitivity

ROOT=Path(__file__).resolve().parent
st.set_page_config(page_title="Data Network Optimization",layout="wide")
st.title("Data Network Optimization")
st.caption("Project 19 · Maximum flow, minimum cut and economic optimization")

with st.sidebar:
    st.header("Input files")
    net_file=st.file_uploader("Network CSV",type=["csv"])
    params_file=st.file_uploader("Parameters JSON",type=["json"])
    command=st.selectbox("Run",["Complete workflow","Validate network","Ford–Fulkerson","Edmonds–Karp","Minimum cut","Economic optimization","Capacity reinforcement","Sensitivity analysis"])
    run=st.button("Run selected analysis",type="primary")

def show_run(command,network,params):
    if command=="Complete workflow":
        result=run_loaded_workflow(network,params,ROOT/"results")
        st.success("Complete workflow finished. Reproducible files are in results/.")
        c1,c2,c3=st.columns(3)
        c1.metric("Maximum flow",f"{result['edmonds_karp'].value:g} Go/hour")
        c2.metric("Minimum cut",f"{result['minimum_cut']['capacity']:g} Go/hour")
        c3.metric("Economic margin",f"€{result['economics']['margin_EUR_h']:,.2f}/hour")
        st.subheader("Reinforcement and sensitivity")
        st.json({"reinforcement":result["reinforcement"],"price_cost_scenarios":result["sensitivity"]["price_cost_scenarios"]})
        for f in sorted((ROOT/"results"/"figures").glob("*.png")): st.image(str(f),caption=f.stem.replace("_"," "))
    elif command=="Validate network": st.success(f"Valid: {len(network.nodes)} nodes and {len(network.arcs)} directed arcs.")
    elif command=="Ford–Fulkerson":
        r=ford_fulkerson(network); st.metric("Maximum flow",f"{r.value:g} Go/hour"); st.dataframe(r.paths)
    elif command=="Edmonds–Karp":
        r=edmonds_karp(network); st.metric("Maximum flow",f"{r.value:g} Go/hour"); st.dataframe(r.paths)
    elif command=="Minimum cut":
        r=minimum_cut(network,edmonds_karp(network)); st.metric("Cut capacity",f"{r['capacity']:g} Go/hour"); st.dataframe(r["arcs"])
    elif command=="Economic optimization": st.json(solve_economics(network,params))
    elif command=="Capacity reinforcement": st.json(optimize_reinforcement(network,params))
    else: st.json(run_sensitivity(network,params))

if run:
    if net_file or params_file:
        with tempfile.TemporaryDirectory() as d:
            npath=Path(d)/"network.csv"; ppath=Path(d)/"parameters.json"
            npath.write_bytes(net_file.getvalue() if net_file else (ROOT/"network.csv").read_bytes())
            ppath.write_bytes(params_file.getvalue() if params_file else (ROOT/"parameters.json").read_bytes())
            params=load_parameters(ppath); network=load_network(npath,params)
            show_run(command,network,params)
    else:
        params=load_parameters(ROOT/"parameters.json"); network=load_network(ROOT/"network.csv",params)
        show_run(command,network,params)
