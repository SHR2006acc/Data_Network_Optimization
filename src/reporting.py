"""Output files and labeled project figures."""
from __future__ import annotations
import csv, json
from dataclasses import is_dataclass, asdict
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from .model import Network, FlowResult


def _jsonable(obj):
    if is_dataclass(obj): return _jsonable(asdict(obj))
    if isinstance(obj, dict): return {str(k[0])+'->'+str(k[1]) if isinstance(k, tuple) else str(k): _jsonable(v) for k,v in obj.items()}
    if isinstance(obj, (list, tuple)): return [_jsonable(v) for v in obj]
    return obj


def write_csv(path: Path, rows: list[dict]) -> None:
    if not rows: return
    keys = list(dict.fromkeys(k for r in rows for k in r))
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=keys); w.writeheader(); w.writerows(rows)


def render_figures(network: Network, ff: FlowResult, cut: dict, econ: dict, sensitivity: dict, out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    layer = {"S":0,"T":4}
    for n in network.nodes:
        layer[n] = 1 if n.startswith("D") else 2 if n.startswith("K") else 3 if n.startswith("V") else layer.get(n, 2)
    groups = {i: sorted(n for n in network.nodes if layer[n] == i) for i in range(5)}
    pos = {n:(i, (len(groups[i])-1)/2-j) for i in groups for j,n in enumerate(groups[i])}
    fig, ax = plt.subplots(figsize=(15,8))
    for a in network.arcs:
        x1,y1=pos[a.source]; x2,y2=pos[a.target]
        ax.annotate("", (x2-.1,y2),(x1+.1,y1), arrowprops={"arrowstyle":"->","color":"#b7c2cc","lw":.8,"alpha":.75})
    for n,(x,y) in pos.items():
        ax.scatter([x],[y],s=600,c="#e76f51" if n in (network.source,network.sink) else "#2a9d8f",zorder=3,edgecolors="white")
        ax.text(x,y,n,ha="center",va="center",color="white",fontsize=8,fontweight="bold",zorder=4)
    ax.set_title(f"Layered network: {len(network.nodes)} nodes, {len(network.arcs)} arcs")
    ax.axis("off"); fig.tight_layout(); fig.savefig(out/"network_structure.png",dpi=180); plt.close(fig)
    cut_edges={(a['source'],a['target']) for a in cut['arcs']}
    fig, ax=plt.subplots(figsize=(15,8))
    for a in network.arcs:
        edge=(a.source,a.target); x1,y1=pos[a.source]; x2,y2=pos[a.target]
        color="#d62828" if edge in cut_edges else "#247ba0" if ff.flows.get(edge,0)>1e-8 else "#c8d0d8"
        width=2.8 if edge in cut_edges else 1.3 if ff.flows.get(edge,0)>1e-8 else .7
        ax.annotate("",(x2-.1,y2),(x1+.1,y1),arrowprops={"arrowstyle":"->","color":color,"lw":width,"alpha":.85})
    for n,(x,y) in pos.items():
        ax.scatter([x],[y],s=600,c="#e76f51" if n in (network.source,network.sink) else "#2a9d8f",zorder=3,edgecolors="white")
        ax.text(x,y,n,ha="center",va="center",color="white",fontsize=8,fontweight="bold",zorder=4)
    ax.set_title(f"Maximum flow {ff.value:g} Go/hour and minimum cut {cut['capacity']:g} Go/hour (red)")
    ax.axis("off"); fig.tight_layout(); fig.savefig(out/"minimum_cut.png",dpi=180); plt.close(fig)
    fig,ax=plt.subplots(figsize=(10,5))
    if ff.paths:
        ax.bar(range(1,len(ff.paths)+1),[x['bottleneck'] for x in ff.paths],color="#457b9d")
    ax.set(xlabel="Augmentation",ylabel="Bottleneck (Go/hour)",title=f"{ff.algorithm.replace('_',' ').title()} augmenting path bottlenecks")
    ax.grid(axis="y",alpha=.25); fig.tight_layout(); fig.savefig(out/"augmenting_paths.png",dpi=180); plt.close(fig)
    fig,ax=plt.subplots(figsize=(8,5))
    ax.bar(["Revenue","Transport cost","Margin"],[econ['revenue_EUR_h'],econ['transport_cost_EUR_h'],econ['margin_EUR_h']],color=["#2a9d8f","#e9c46a","#e76f51"])
    ax.axhline(0,color="black",lw=.8); ax.set_ylabel("EUR/hour"); ax.set_title(f"Economic optimum at {econ['delivered_Go_h']:.1f} Go/hour")
    fig.tight_layout(); fig.savefig(out/"economic_summary.png",dpi=180); plt.close(fig)
    fig,ax=plt.subplots(figsize=(9,5))
    price_rows=sensitivity['price_cost_scenarios']
    ax.bar([r['scenario'].replace('_',' ') for r in price_rows],[r['margin_EUR_h'] for r in price_rows],color="#457b9d")
    ax.axhline(0,color="black",lw=.8); ax.set_ylabel("Optimized margin (EUR/hour)"); ax.set_title("Price and transport cost sensitivity")
    ax.tick_params(axis="x",rotation=20); fig.tight_layout(); fig.savefig(out/"sensitivity_prices_costs.png",dpi=180); plt.close(fig)
    fig,ax=plt.subplots(figsize=(10,5))
    deltas=[r['delta_Go_h'] for r in sensitivity['capacity_scenarios'] if r['scenario']=='outage']
    ax.hist(deltas,bins=20,color="#2a9d8f",edgecolor="white"); ax.set(xlabel="Change in maximum flow (Go/hour)",ylabel="Arc count",title="Single-arc outage sensitivity")
    fig.tight_layout(); fig.savefig(out/"sensitivity_capacity_outages.png",dpi=180); plt.close(fig)


def export_results(results: dict, network: Network, out_dir: str | Path) -> None:
    out=Path(out_dir); out.mkdir(parents=True,exist_ok=True)
    serial={k:v for k,v in results.items() if k not in ('network',)}
    (out/"workflow_results.json").write_text(json.dumps(_jsonable(serial),indent=2),encoding="utf-8")
    ff=results['ford_fulkerson']; ek=results['edmonds_karp']
    write_csv(out/"ford_fulkerson_flows.csv",[{"source":u,"target":v,"flow_Go_h":f,"capacity_Go_h":network.capacities()[(u,v)]} for (u,v),f in ff.flows.items()])
    write_csv(out/"edmonds_karp_flows.csv",[{"source":u,"target":v,"flow_Go_h":f,"capacity_Go_h":network.capacities()[(u,v)]} for (u,v),f in ek.flows.items()])
    write_csv(out/"augmenting_paths.csv",[{"iteration":i,"path":" -> ".join(p['path']),"bottleneck_Go_h":p['bottleneck']} for i,p in enumerate(ek.paths,1)])
    write_csv(out/"minimum_cut.csv",results['minimum_cut']['arcs'])
    write_csv(out/"maximum_flow_summary.csv",[
        {"algorithm":name,"maximum_flow_Go_h":result.value,"augmentations":len(result.paths)}
        for name,result in (("Ford-Fulkerson DFS",results["ford_fulkerson"]),
                            ("Edmonds-Karp BFS",results["edmonds_karp"]))])
    e=results["economics"]
    write_csv(out/"economic_summary.csv",[{k:v for k,v in e.items() if k!="flows"}])
    reinf=results["reinforcement"]
    selected=";".join(f"{x['source']}->{x['target']} +{x['added_Go_h']} Go/h"
                     for x in reinf["selected_additions_Go_h"])
    write_csv(out/"reinforcement_summary.csv",[{
        "selected_arcs_and_additions":selected,
        "baseline_max_flow_Go_h":reinf["baseline_max_flow_Go_h"],
        "reinforced_max_flow_Go_h":reinf["reinforced_max_flow_Go_h"],
        "gain_Go_h":reinf["gain_Go_h"],"investment_EUR_day":reinf["investment_EUR_day"],
        "budget_EUR_day":reinf["budget_EUR_day"],"method":reinf["method"]}])
    write_csv(out/"sensitivity_price_cost.csv",results['sensitivity']['price_cost_scenarios'])
    write_csv(out/"sensitivity_capacity.csv",results['sensitivity']['capacity_scenarios'])
    render_figures(network,ek,results['minimum_cut'],results['economics'],results['sensitivity'],out/"figures")
