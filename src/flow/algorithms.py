"""Ford–Fulkerson DFS, Edmonds–Karp BFS and residual minimum cut."""
from __future__ import annotations

from collections import deque
from typing import Any
from ..model import FlowResult, Network


def _max_flow(network: Network, algorithm: str) -> FlowResult:
    # Residual edges use indices, so genuine antiparallel input arcs remain distinct.
    graph: dict[str, list[list[Any]]] = {n: [] for n in network.nodes}
    original: dict[tuple[str, str], tuple[str, int]] = {}
    for arc in network.arcs:
        ui, vi = len(graph[arc.source]), len(graph[arc.target])
        graph[arc.source].append([arc.target, arc.capacity, vi, True])
        graph[arc.target].append([arc.source, 0.0, ui, False])
        original[(arc.source, arc.target)] = (arc.source, ui)

    paths: list[dict[str, Any]] = []
    while True:
        parent: dict[str, tuple[str, int]] = {}
        if algorithm == "edmonds_karp":
            queue, visited = deque([network.source]), {network.source}
            while queue and network.sink not in visited:
                u = queue.popleft()
                for i, e in enumerate(graph[u]):
                    v, cap = e[0], e[1]
                    if cap > 1e-10 and v not in visited:
                        visited.add(v); parent[v] = (u, i); queue.append(v)
        else:
            visited = set()
            def dfs(u: str) -> bool:
                if u == network.sink:
                    return True
                visited.add(u)
                for i, e in enumerate(graph[u]):
                    v = e[0]
                    if e[1] > 1e-10 and v not in visited:
                        parent[v] = (u, i)
                        if dfs(v):
                            return True
                return False
            dfs(network.source)
        if network.sink not in parent:
            break
        chain, v = [], network.sink
        while v != network.source:
            u, i = parent[v]; chain.append((u, i)); v = u
        chain.reverse()
        bottleneck = min(graph[u][i][1] for u, i in chain)
        nodes = [network.source]
        for u, i in chain:
            e = graph[u][i]; v = e[0]; e[1] -= bottleneck
            graph[v][e[2]][1] += bottleneck
            nodes.append(v)
        paths.append({"path": nodes, "bottleneck": bottleneck})
    flows = {}
    residual = {}
    for edge, (u, i) in original.items():
        forward = graph[u][i]
        flows[edge] = max(0.0, network.capacities()[edge] - forward[1])
        residual[edge] = forward[1]
    value = sum(f for (u, _), f in flows.items() if u == network.source)
    return FlowResult(network.source, network.sink, value, flows, algorithm, paths, residual)


def ford_fulkerson(network: Network) -> FlowResult:
    """DFS augmenting paths; O(E |f*|) for integral capacities (pseudo-polynomial)."""
    return _max_flow(network, "ford_fulkerson")


def edmonds_karp(network: Network) -> FlowResult:
    """BFS shortest augmenting paths; O(V E²)."""
    return _max_flow(network, "edmonds_karp")


def minimum_cut(network: Network, result: FlowResult) -> dict[str, Any]:
    """Return residual reachable partition and original crossing arcs."""
    adj = {n: [] for n in network.nodes}
    for arc in network.arcs:
        u, v = arc.source, arc.target
        if result.residual.get((u, v), 0.0) > 1e-9:
            adj[u].append(v)
        # Reverse residual capacity equals positive flow on the original arc.
        if result.flows.get((u, v), 0.0) > 1e-9:
            adj[v].append(u)
    reach, todo = {network.source}, [network.source]
    while todo:
        u = todo.pop()
        for v in adj[u]:
            if v not in reach:
                reach.add(v); todo.append(v)
    other = set(network.nodes) - reach
    arcs = [{"source": a.source, "target": a.target, "capacity": a.capacity}
            for a in network.arcs if a.source in reach and a.target in other]
    capacity = sum(a["capacity"] for a in arcs)
    if abs(capacity - result.value) > 1e-7:
        raise AssertionError(f"Max-flow/min-cut mismatch: {result.value} vs {capacity}")
    return {"source_side": sorted(reach), "sink_side": sorted(other), "arcs": arcs, "capacity": capacity}
