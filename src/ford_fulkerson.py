"""Compatibility API reconstructed from member 2's supplied tests."""
from dataclasses import dataclass
from .model import Network, Arc, validate_flow as _validate
from .flow.algorithms import ford_fulkerson


@dataclass
class LegacyFlowResult:
    max_flow: float
    flows: dict
    augmenting_paths: list
    @property
    def num_augmentations(self): return len(self.augmenting_paths)


class FordFulkersonSolver:
    def __init__(self, edges):
        self.edges=list(edges)
        if len({(u,v) for u,v,_ in self.edges}) != len(self.edges):
            raise ValueError("Duplicate directed arcs are not supported")
        self.nodes=sorted({n for u,v,_ in self.edges for n in (u,v)})
    def solve(self, source="S", sink="T"):
        network=Network([Arc(u,v,float(c),0.0) for u,v,c in self.edges],self.nodes,source,sink)
        r=ford_fulkerson(network)
        return LegacyFlowResult(r.value,r.flows,r.paths)


def validate_flow(edges, flows, source="S", sink="T"):
    nodes=sorted({n for u,v,_ in edges for n in (u,v)})
    network=Network([Arc(u,v,float(c),0.0) for u,v,c in edges],nodes,source,sink)
    return _validate(network,flows)
