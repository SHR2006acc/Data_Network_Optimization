# At the begining , we didn't need this file , until we discovered that we have to make a solution
# for all CSV files , as inputes . That s mean we have to extract first the number of :
#  "number_of_nodes"
#         "number_of_edges":
#         "nodes": 
#         "sources": 
#         "sinks": 
#         "total_capacity": 
#         "average_capacity": 
#         "has_cost":



import pandas as pd


def load_network_data(filepath):
    """
    Read a CSV file and extract basic network information.
    """

    df = pd.read_csv(filepath)

    # Extract unique nodes
    nodes = set(df["source"]) | set(df["target"])

    # Extract source and destination candidates
    sources = set(df["source"]) - set(df["target"])
    sinks = set(df["target"]) - set(df["source"])

    # Extract network information
    info = {
        "number_of_nodes": len(nodes),
        "number_of_edges": len(df),
        "nodes": sorted(nodes),
        "sources": sorted(sources),
        "sinks": sorted(sinks),
        "total_capacity": df["capacity"].sum(),
        "average_capacity": df["capacity"].mean(),
        "has_cost": "cost" in df.columns
    }

    return df, info
