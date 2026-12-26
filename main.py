<<<<<<< HEAD
"""Command line interface for Project 19 network optimization."""
from __future__ import annotations
import argparse, json
from pathlib import Path
from src.workflow import run_workflow
from src.model import load_network, load_parameters
from src.flow.algorithms import ford_fulkerson, edmonds_karp, minimum_cut
from src.economics import solve_economics, optimize_reinforcement
from src.sensitivity import run_sensitivity
from src.reporting import export_results


def main():
    root=Path(__file__).resolve().parent
    p=argparse.ArgumentParser(description="Maximum flow, economic optimization and sensitivity")
    p.add_argument("command",choices=["all","validate","ford-fulkerson","edmonds-karp","min-cut","economics","reinforcement","sensitivity"])
    p.add_argument("--network",type=Path,default=root/"network.csv")
    p.add_argument("--parameters",type=Path,default=root/"parameters.json")
    p.add_argument("--out",type=Path,default=root/"results")
    a=p.parse_args(); params=load_parameters(a.parameters); network=load_network(a.network,params)
    if a.command=="all":
        r=run_workflow(a.network,a.parameters,a.out)
        print(f"Max flow: {r['edmonds_karp'].value:g} Go/hour; min cut: {r['minimum_cut']['capacity']:g} Go/hour")
        print(f"Economic delivery: {r['economics']['delivered_Go_h']:.2f} Go/hour; margin: EUR {r['economics']['margin_EUR_h']:.2f}/hour")
        print(f"Reinforcement: {r['reinforcement']['baseline_max_flow_Go_h']:g} -> {r['reinforcement']['reinforced_max_flow_Go_h']:g} Go/hour; EUR {r['reinforcement']['investment_EUR_day']:g}/day")
        print(f"Results and figures: {a.out.resolve()}"); return
    if a.command=="validate":
        print(json.dumps({"valid":True,"nodes":len(network.nodes),"arcs":len(network.arcs),"source":network.source,"sink":network.sink},indent=2)); return
    if a.command=="ford-fulkerson": result=ford_fulkerson(network); payload={"value_Go_h":result.value,"paths":result.paths}
    elif a.command=="edmonds-karp": result=edmonds_karp(network); payload={"value_Go_h":result.value,"paths":result.paths}
    elif a.command=="min-cut": result=edmonds_karp(network); payload=minimum_cut(network,result)
    elif a.command=="economics": payload=solve_economics(network,params)
    elif a.command=="reinforcement": payload=optimize_reinforcement(network,params)
    else: payload=run_sensitivity(network,params)
    a.out.mkdir(parents=True,exist_ok=True)
    from src.reporting import _jsonable
    (a.out/f"{a.command.replace('-','_')}.json").write_text(json.dumps(_jsonable(payload),indent=2),encoding="utf-8")
    print(json.dumps(_jsonable(payload),indent=2))


if __name__=="__main__": main()
=======
from src.network.network import build_network
from src.network.visualization import draw_network
from src.network.validation import validate_network
from src.network.network_data  import  load_network_data

from src.flow.ford_fulkerson import ford_fulkerson
from src.flow.flow_validation import validate_flow


from src.flow.results import export_flow_results



filepath="data/network.csv" 
# filepath="data/sample_network.csv" # simple database for quick testing
df,info = load_network_data(filepath)

G = build_network(filepath)
draw_network(G,info)
if validate_network(G,filepath):
    print("Ready to apply Ford-Fulkerson!")

# max_flow = ford_fulkerson(G)
# print(max_flow)

    results = ford_fulkerson(G)

    export_flow_results(G, results)

    print("Maximum flow:", results["max_flow"])
    verification = validate_flow(G,results)
    
    



 
>>>>>>> d284e5931f0f9408defd6967b7da31eec83a7bc1
