
import math
from pathlib import Path


def validate_flow(G, results, tolerance=1e-9):
    """
    Validate the maximum flow returned by Ford-Fulkerson.

    Checks:
    1. Flow is non-negative.
    2. Flow does not exceed arc capacity.
    3. Flow conservation at intermediate nodes.
    4. Source and sink flow equal the reported maximum flow.

    Returns:
        True if all checks pass, otherwise False.
    """

    errors = []

    source = results["source"]
    sink = results["sink"]
    max_flow = results["max_flow"]
    flows = results["flows"]

    # Check source and sink
    if source not in G or sink not in G:
        print("VALIDATION FAILED: Source or sink does not exist.")
        return False

    if source == sink:
        print("VALIDATION FAILED: Source and sink must be different.")
        return False

    # Check that every original arc has a corresponding flow
    graph_edges = set(G.edges())
    flow_edges = set(flows.keys())

    if graph_edges != flow_edges:
        errors.append("Flow entries do not match the graph arcs.")

    # Check maximum flow value
    if not isinstance(max_flow, (int, float)) or not math.isfinite(max_flow):
        errors.append("Maximum flow must be a finite number.")
        print("\nFLOW VALIDATION FAILED")
        for error in errors:
            print("-", error)
        return False

    # Check flow constraints on every arc
    for u, v in G.edges():

        if (u, v) not in flows:
            continue

        flow = flows[(u, v)]
        capacity = G[u][v].get("capacity")

        if not isinstance(flow, (int, float)) or not math.isfinite(flow):
            errors.append(f"Invalid flow on arc {u} -> {v}.")
            continue

        if not isinstance(capacity, (int, float)) or not math.isfinite(capacity):
            errors.append(f"Invalid capacity on arc {u} -> {v}.")
            continue

        if flow < -tolerance:
            errors.append(f"Negative flow on arc {u} -> {v}.")

        if flow > capacity + tolerance:
            errors.append(
                f"Capacity exceeded on arc {u} -> {v}: "
                f"flow={flow}, capacity={capacity}."
            )

    # Calculate incoming and outgoing flow for every node
    for node in G.nodes():

        incoming_flow = sum(
            flows.get((u, node), 0)
            for u in G.predecessors(node)
        )

        outgoing_flow = sum(
            flows.get((node, v), 0)
            for v in G.successors(node)
        )

        # Check flow conservation at intermediate nodes
        if node != source and node != sink:

            if not math.isclose(
                incoming_flow,
                outgoing_flow,
                rel_tol=0,
                abs_tol=tolerance
            ):
                errors.append(
                    f"Flow conservation violated at {node}: "
                    f"incoming={incoming_flow}, "
                    f"outgoing={outgoing_flow}."
                )

        # Check source flow
        if node == source:

            if not math.isclose(
                outgoing_flow - incoming_flow,
                max_flow,
                rel_tol=0,
                abs_tol=tolerance
            ):
                errors.append(
                    f"Source flow mismatch: "
                    f"net outgoing flow={outgoing_flow - incoming_flow}, "
                    f"reported maximum flow={max_flow}."
                )

        # Check sink flow
        if node == sink:

            if not math.isclose(
                incoming_flow - outgoing_flow,
                max_flow,
                rel_tol=0,
                abs_tol=tolerance
            ):
                errors.append(
                    f"Sink flow mismatch: "
                    f"net incoming flow={incoming_flow - outgoing_flow}, "
                    f"reported maximum flow={max_flow}."
                )

    # Display validation report
    if errors:
        print("\nFLOW VALIDATION FAILED")

        for error in errors:
            print("-", error)

        return False
    report = f"""
    FLOW VALIDATION PASSED
    ----------------------
    Source: {source}
    Sink: {sink}
    Maximum flow: {max_flow}
    Capacity constraints: PASSED
    Non-negative flow: PASSED
    Flow conservation: PASSED
    Source and sink balance: PASSED
    """

    print(report)

    save_validation_report(report)

    return True

def save_validation_report(report, output_path="results/flow_results/flow_validation.txt"):
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as file:
        file.write(report)

    print(f"Validation report saved to: {output_path}")
