"""Check dataset integrity without computing a maximum flow."""
from collections import Counter
from src.data_loader import load_edges, load_parameters

def validate():
    edges, p = load_edges(), load_parameters()
    pairs = [(e["source"], e["target"]) for e in edges]
    nodes = {n for pair in pairs for n in pair}
    expected = {"S", "T"} | {f"D{i:02}" for i in range(1,6)} | {f"K{i:02}" for i in range(1,13)} | {f"V{i:02}" for i in range(1,12)}
    assert nodes == expected and len(nodes) == p["expected_nodes"]
    assert len(edges) == len(set(pairs)) == p["expected_arcs"]
    assert all(e["capacity"] > 0 and e["cost"] >= 0 for e in edges)
    counts = Counter((u[0], v[0]) for u,v in pairs)
    assert counts == {("S","D"):5,("D","K"):32,("K","V"):65,("V","T"):11}
    def reachable(start, arcs):
        seen = {start}
        while True:
            expanded = seen | {v for u,v in arcs if u in seen}
            if expanded == seen: return seen
            seen = expanded
    assert reachable(p["source"], pairs) == nodes
    assert reachable(p["sink"], [(v,u) for u,v in pairs]) == nodes
    print(f"PASS: {len(nodes)} nodes, {len(edges)} unique arcs; all nodes lie on source-to-sink paths.")

if __name__ == "__main__":
    validate()
