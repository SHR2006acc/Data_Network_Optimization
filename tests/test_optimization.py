import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
from src.model import load_network,load_parameters
from src.economics import solve_economics,optimize_reinforcement
from src.sensitivity import run_sensitivity

def setup():
    p=load_parameters(ROOT/"parameters.json"); return load_network(ROOT/"network.csv",p),p

def test_economic_baseline_and_sensitivity():
    n,p=setup(); r=solve_economics(n,p)
    assert abs(r["delivered_Go_h"]-225)<1e-7
    assert abs(r["transport_cost_EUR_h"]-6560)<1e-7
    assert abs(r["margin_EUR_h"]+935)<1e-7
    s=run_sensitivity(n,p)
    margins={r["scenario"]:r["margin_EUR_h"] for r in s["price_cost_scenarios"]}
    assert abs(margins["price_minus_10pct"]+1497.5)<1e-6
    assert abs(margins["price_plus_10pct"]+372.5)<1e-6
    assert abs(margins["costs_plus_10pct"]+1591)<1e-6
    assert len(s["capacity_scenarios"])==3*len(n.arcs)

def test_reinforcement_exact_two_and_budget():
    n,p=setup(); r=optimize_reinforcement(n,p)
    assert len(r["selected_additions_Go_h"])==2
    assert all(x["added_Go_h"]>0 for x in r["selected_additions_Go_h"])
    assert r["investment_EUR_day"]<=p["reinforcement_budget"]
    assert r["reinforced_max_flow_Go_h"]==579

def test_full_export(tmp_path):
    from src.workflow import run_workflow
    r=run_workflow(ROOT/"network.csv",ROOT/"parameters.json",tmp_path)
    assert (tmp_path/"workflow_results.json").exists()
    assert (tmp_path/"figures"/"minimum_cut.png").exists()
