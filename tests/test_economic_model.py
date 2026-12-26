"""Tests for Economic LP Optimization (Member 4)."""

import pytest
from src.config import load_parameters_obj
from src.data_loader import load_graph
from src.economic_model import solve_economic


def test_baseline_economic_optimum():
    G = load_graph()
    params = load_parameters_obj()
    res = solve_economic(G, params)

    assert res.success is True
    assert all(res.validation.values())
    assert res.delivered_flow == pytest.approx(225.0, abs=1e-6)
    assert res.revenue_per_hour == pytest.approx(5625.0, abs=1e-4)
    assert res.transport_cost_per_hour == pytest.approx(6560.0, abs=1e-4)
    assert res.margin_per_hour == pytest.approx(-935.0, abs=1e-4)
    assert res.margin_per_day == pytest.approx(-22440.0, abs=1e-2)


def test_infeasible_minimum_delivery_returns_failure():
    G = load_graph()
    params = load_parameters_obj().to_dict()
    params["minimum_delivery"] = 500.0  # Exceeds max flow of 379 Go/h
    res = solve_economic(G, params)
    assert res.success is False
