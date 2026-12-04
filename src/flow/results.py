
import pandas as pd
import os


def export_flow_results(G, results, output_dir="results"):

    os.makedirs(output_dir, exist_ok=True)

    # 1. Export flow on every original arc
    arc_data = []

    for (u, v), flow in results["flows"].items():

        capacity = G[u][v]["capacity"]

        arc_data.append({
            "source": u,
            "target": v,
            "capacity": capacity,
            "flow": flow,
            "remaining_capacity": capacity - flow
        })

    pd.DataFrame(arc_data).to_csv(
        f"{output_dir}/arc_flows.csv",
        index=False
    )

    # 2. Export maximum flow summary
    summary = pd.DataFrame([{
        "source": results.get("source", "S"),
        "sink": results.get("sink", "T"),
        "maximum_flow": results["max_flow"]
    }])

    summary.to_csv(
        f"{output_dir}/maximum_flow.csv",
        index=False
    )

    # 3. Export augmenting paths
    paths_data = []

    for i, step in enumerate(results["augmenting_paths"], start=1):

        paths_data.append({
            "iteration": i,
            "path": " -> ".join(step["path"]),
            "bottleneck": step["bottleneck"]
        })

    pd.DataFrame(paths_data).to_csv(
        f"{output_dir}/augmenting_paths.csv",
        index=False
    )

    print("Results successfully exported!")
