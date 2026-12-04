"""Shared input helpers; no optimization algorithms."""
import csv
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]

def load_parameters():
    return json.loads((ROOT / "data/parameters.json").read_text())

def load_edges():
    with (ROOT / "data/network.csv").open(newline="") as file:
        return [dict(source=r["source"], target=r["target"], capacity=int(r["capacity"]), cost=int(r["cost"])) for r in csv.DictReader(file)]

def load_graph():
    import networkx as nx
    graph = nx.DiGraph()
    for r in load_edges():
        graph.add_edge(r["source"], r["target"], capacity=r["capacity"], cost=r["cost"])
    return graph
