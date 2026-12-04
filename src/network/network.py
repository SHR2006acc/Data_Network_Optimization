
import networkx as nx
from .network_data import load_network_data


def build_network(filepath="data/network.csv"):

    df, info = load_network_data(filepath)

    G = nx.DiGraph()

    # Add nodes extracted from CSV
    G.add_nodes_from(info["nodes"])

    # Add edges and their attributes
    for _, row in df.iterrows():

        attributes = {
            "capacity": int(row["capacity"])
        }

        if "cost" in df.columns:
            attributes["cost"] = float(row["cost"])

        G.add_edge(
            row["source"],
            row["target"],
            **attributes
        )

    return G
