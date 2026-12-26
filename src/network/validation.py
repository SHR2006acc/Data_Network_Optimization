
import networkx as nx
import pandas as pd


def validate_network(G, file_path, source="S", sink="T") -> bool :

    errors = []

    # 1. Read and validate the CSV file
    try:
        df = pd.read_csv(file_path)
    except Exception as e:
        print(f"Could not read CSV file: {e}")
        return False

    required_columns = {"source", "target", "capacity"}

    if not required_columns.issubset(df.columns):
        missing = required_columns - set(df.columns)
        print(f"Missing CSV columns: {missing}")
        return False

    # Normalize node names
    df["source"] = df["source"].astype(str).str.strip()
    df["target"] = df["target"].astype(str).str.strip()

    # 2. Check graph type
    if not G.is_directed():
        errors.append("The graph must be directed.")

    # 3. Check CSV data
    if df[["source", "target"]].isna().any().any():
        errors.append("CSV contains missing node names.")

    if df["capacity"].isna().any():
        errors.append("CSV contains missing capacities.")
    else:
        capacities = pd.to_numeric(df["capacity"], errors="coerce")

        if capacities.isna().any():
            errors.append("CSV contains non-numeric capacities.")
        elif (capacities <= 0).any():
            errors.append("All capacities must be positive.")

    # 4. Compare CSV arcs with graph arcs
    csv_edges = list(zip(df["source"], df["target"])) # CSV edges
    graph_edges = list(G.edges()) # Graph edges 

    if len(csv_edges) != len(set(csv_edges)): # CHECK duplication
        errors.append("CSV contains duplicate directed arcs.")

    if set(csv_edges) != set(graph_edges):
        errors.append("CSV arcs do not match graph arcs.")

    # 5. Compare capacities
    if "capacity" in df.columns:
        for _, row in df.iterrows():

            u = row["source"]
            v = row["target"]

            if G.has_edge(u, v):
                try:
                    csv_capacity = float(row["capacity"])
                    graph_capacity = float(
                        G[u][v].get("capacity")
                    )

                    if csv_capacity != graph_capacity:
                        errors.append(
                            f"Capacity mismatch on {u} -> {v}"
                        )

                except (TypeError, ValueError):
                    errors.append(
                        f"Invalid capacity on graph arc {u} -> {v}"
                    )

    # 6. Check source and sink
    if source not in G:
        errors.append(f"Source {source} is missing.")
    elif G.in_degree(source) != 0:
        errors.append(f"Source {source} must have no incoming arcs.")

    if sink not in G:
        errors.append(f"Sink {sink} is missing.")
    elif G.out_degree(sink) != 0:
        errors.append(f"Sink {sink} must have no outgoing arcs.")

    # 7. Check reachability
    if source in G and sink in G:

        for node in G.nodes():

            if node != source:
                if not nx.has_path(G, source, node):
                    errors.append(
                        f"Node {node} is not reachable from {source}."
                    )

            if node != sink:
                if not nx.has_path(G, node, sink):
                    errors.append(
                        f"Node {node} cannot reach {sink}."
                    )

    # 8. Display results
    if errors:
        print("\nNETWORK VALIDATION FAILED")

        for error in errors:
            print("-", error)

        return False

    print("\nNETWORK VALIDATION PASSED")
    print(f"Nodes: {G.number_of_nodes()}")
    print(f"Arcs: {G.number_of_edges()}")
    print(f"Source: {source}")
    print(f"Sink: {sink}")

    return True
