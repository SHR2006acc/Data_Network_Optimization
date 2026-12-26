"""Tests for Capacity Reinforcement — Equal-Split and MILP (Member 5)."""

import pytest
from src.config import load_parameters_obj
from src.data_loader import load_graph
from src.reinforcement import solve_reinforcement_equal_split, solve_reinforcement_milp


def test_equal_split_and_milp_reinforcement():
    G = load_graph()
    original_caps = {(u, v): d["capacity"] for u, v, d in G.edges(data=True)}
    params = load_parameters_obj()

    eq_res, combos = solve_reinforcement_equal_split(G, params)
    milp_res = solve_reinforcement_milp(G, params, integer_additions=True, strictly_positive=True)

    # Original graph must remain untouched
    assert {(u, v): d["capacity"] for u, v, d in G.edges(data=True)} == original_caps

    for res in (eq_res, milp_res):
        assert len(res.selected_arcs) == 2
        assert res.reinforcement_cost <= params.reinforcement_budget + 1e-6
        assert all(a["added_capacity"] >= 1 for a in res.selected_arcs)
        assert res.initial_max_flow == pytest.approx(379.0)
        assert res.new_max_flow == pytest.approx(579.0)
        assert res.verified_max_flow == pytest.approx(579.0)
        assert res.throughput_gain == pytest.approx(200.0)

    assert len(combos) > 0
