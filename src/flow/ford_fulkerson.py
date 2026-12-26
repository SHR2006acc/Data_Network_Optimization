
import networkx as nx


def ford_fulkerson(G, source="S", sink="T"):

    # # 1. Basic checks
    # if not G.is_directed():
    #     raise ValueError("The graph must be directed.")

    # if source not in G or sink not in G:
    #     raise ValueError("Source or sink does not exist in the graph.")

    # if source == sink:
    #     raise ValueError("Source and sink must be different.")

    # 2. Create the residual graph
    residual = {
        node: [] for node in G.nodes() # initialisation of the residual graph
        }

    # Keep references to the residual edges corresponding
    # to the original graph edges
    forward_edges = {}

    for u, v, data in G.edges(data=True):

        capacity = data.get("capacity")

        if capacity is None or capacity < 0:
            raise ValueError(f"Invalid capacity on arc {u} -> {v}")

        if u == v:
            raise ValueError("Self-loops are not supported.")

        # Forward residual edge
        forward = {
            "to": v,
            "capacity": capacity,
            "reverse": len(residual[v])
        }

        # Reverse residual edge
        backward = {
            "to": u,
            "capacity": 0,
            "reverse": len(residual[u])
        }

        residual[u].append(forward)
        residual[v].append(backward)

        forward_edges[(u, v)] = forward

    # 3. Find an augmenting path using DFS
    def find_path(current, visited):

        if current == sink:
            return []

        visited.add(current)

        for edge in residual[current]:

            neighbor = edge["to"]

            if edge["capacity"] > 0 and neighbor not in visited:

                path = find_path(neighbor, visited)

                if path is not None:
                    return [(current, edge)] + path

        return None

    # 4. Initialize maximum flow
    max_flow = 0
    augmenting_paths = []

    # 5. Repeat while an augmenting path exists
    while True:

        path = find_path(source, set())

        if path is None:
            break

        # Calculate bottleneck capacity
        bottleneck = min(
            edge["capacity"] for _, edge in path
        )

        # Update residual capacities
        path_nodes = [source]

        for u, edge in path:

            v = edge["to"]

            edge["capacity"] -= bottleneck

            reverse_edge = residual[v][edge["reverse"]]
            reverse_edge["capacity"] += bottleneck

            path_nodes.append(v)

        # Update maximum flow
        max_flow += bottleneck

        augmenting_paths.append({
            "path": path_nodes,
            "bottleneck": bottleneck
        })

    # 6. Calculate flow on every original arc
    flows = {}

    for (u, v), edge in forward_edges.items():

        original_capacity = G[u][v]["capacity"]

        flows[(u, v)] = original_capacity - edge["capacity"]

    # 7. Return results

    return {
        "source": source,
        "sink": sink,
        "max_flow": max_flow,
        "flows": flows,
        "augmenting_paths": augmenting_paths
    }