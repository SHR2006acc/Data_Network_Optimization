"""Tests for Sensitivity Analysis (Member 6)."""

import pytest
from src.config import DEFAULT_NETWORK_PATH
from src.sensitivity import (
    MIN_DELIVERY,
    PRICE,
    load_edges,
    max_flow,
    scenario_capacity_arcs,
    scenario_reinforcement,
    solve_margin,
)


@pytest.fixture(scope="module")
def edges():
    return load_edges(DEFAULT_NETWORK_PATH)


@pytest.fixture(scope="module")
def reference(edges):
    return solve_margin(edges)


def test_network_size(edges):
    nodes = {e["source"] for e in edges} | {e["target"] for e in edges}
    assert len(nodes) == 30
    assert len(edges) == 113


def test_max_flow_value(edges):
    value, _ = max_flow(edges)
    assert value == pytest.approx(379)


def test_min_cut_is_source_arcs(edges):
    _, cut = max_flow(edges)
    assert len(cut) == 5
    assert all(u == "S" for u, _ in cut)


def test_reference_delivers_contractual_minimum(reference):
    assert reference["delivered_Go_h"] == pytest.approx(MIN_DELIVERY)


def test_reference_margin(reference):
    assert reference["margin_EUR_h"] == pytest.approx(-935, abs=0.5)


def test_price_sensitivity_is_linear(edges, reference):
    up = solve_margin(edges, price=PRICE * 1.1)
    delta = up["margin_EUR_h"] - reference["margin_EUR_h"]
    assert delta == pytest.approx(MIN_DELIVERY * PRICE * 0.1, abs=0.5)


def test_cost_increase_matches_10_percent(edges, reference):
    up = solve_margin(edges, cost_factor=1.1)
    delta = up["margin_EUR_h"] - reference["margin_EUR_h"]
    assert delta == pytest.approx(-0.1 * reference["transport_cost_EUR_h"], abs=0.5)


def test_arc_failure_on_source_arc(edges):
    rows = {r["arc"]: r for r in scenario_capacity_arcs(edges)}
    assert rows["S-D01"]["delta_panne_Go_h"] == pytest.approx(-86)
    assert rows["D01-K02"]["delta_panne_Go_h"] == pytest.approx(0)


def test_reinforcement_respects_budget(edges):
    rows = scenario_reinforcement(edges)
    assert all(r["cost_EUR_day"] <= 8000 for r in rows)
    assert max(r["total_added"] for r in rows) == 200


def test_best_reinforcement_gain(edges):
    rows = scenario_reinforcement(edges)
    assert rows[0]["new_max_flow_Go_h"] == pytest.approx(579)
    assert rows[0]["gain_Go_h"] == pytest.approx(200)
