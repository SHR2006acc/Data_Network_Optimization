"""Shared calculations used by CLI and Streamlit."""
from pathlib import Path
from .model import load_network, load_parameters, validate_flow
from .flow.algorithms import ford_fulkerson, edmonds_karp, minimum_cut
from .economics import solve_economics, optimize_reinforcement
from .sensitivity import run_sensitivity
from .reporting import export_results


def run_workflow(network_path: str | Path, parameters_path: str | Path,
                 output_dir: str | Path | None = None) -> dict:
    params = load_parameters(parameters_path)
    network = load_network(network_path, params)
    return run_loaded_workflow(network, params, output_dir)


def run_loaded_workflow(network, params: dict, output_dir: str | Path | None = None) -> dict:
    if len(network.nodes) != int(params.get("expected_nodes", len(network.nodes))):
        raise ValueError("Node count does not match parameters.json")
    if len(network.arcs) != int(params.get("expected_arcs", len(network.arcs))):
        raise ValueError("Arc count does not match parameters.json")
    ff, ek = ford_fulkerson(network), edmonds_karp(network)
    if abs(ff.value-ek.value)>1e-8: raise AssertionError("Maximum-flow algorithms disagree")
    cut=minimum_cut(network,ek)
    if not validate_flow(network,ff.flows)["is_valid"] or not validate_flow(network,ek.flows)["is_valid"]:
        raise AssertionError("Maximum-flow algorithm returned an infeasible flow")
    economics=solve_economics(network,params)
    reinforcement=optimize_reinforcement(network,params)
    sensitivity=run_sensitivity(network,params)
    results={"parameters":params,"ford_fulkerson":ff,"edmonds_karp":ek,"minimum_cut":cut,
             "economics":economics,"reinforcement":reinforcement,"sensitivity":sensitivity}
    if output_dir is not None: export_results(results,network,output_dir)
    results["network"]=network
    return results
