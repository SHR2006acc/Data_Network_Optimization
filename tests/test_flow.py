import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.model import Arc, Network, load_network, load_parameters, validate_flow
from src.flow.algorithms import ford_fulkerson, edmonds_karp, minimum_cut
from src.ford_fulkerson import FordFulkersonSolver

def test_project_dataset_and_algorithms():
    p=load_parameters(ROOT/"parameters.json"); n=load_network(ROOT/"network.csv",p)
    assert len(n.nodes)==30 and len(n.arcs)==113
    ff,ek=ford_fulkerson(n),edmonds_karp(n)
    assert ff.value==ek.value==379
    assert validate_flow(n,ff.flows)["is_valid"]
    cut=minimum_cut(n,ek)
    assert cut["capacity"]==379 and cut["source_side"]==["S"]
    assert len(cut["arcs"])==5

def test_reverse_residual_cancels_bad_first_choice():
    edges=[("S","A",10),("S","B",10),("A","B",10),("A","T",10),("B","T",10)]
    r=FordFulkersonSolver(edges).solve("S","T")
    assert r.max_flow==20 and r.flows[("A","B")]==0

def test_disconnected_and_validation():
    n=Network([Arc("S","A",2,0),Arc("B","T",2,0)], ["A","B","S","T"])
    assert ford_fulkerson(n).value==0
    bad=validate_flow(n,{("S","A"):3},)
    assert not bad["is_valid"]

def test_duplicate_input_rejected(tmp_path):
    path=tmp_path/"bad.csv"; path.write_text("source,target,capacity,cost\nS,T,1,0\nS,T,2,0\n")
    import pytest
    with pytest.raises(ValueError,match="duplicate"): load_network(path)
