"""Tests for canonical data loading and network validation (Member 1)."""

from pathlib import Path
import pytest

from src.config import DEFAULT_NETWORK_PATH, DEFAULT_PARAMETERS_PATH, load_parameters_obj
from src.data_loader import load_graph, load_network_dataframe
from src.network import analyze_network
from src.validation import validate_network


def test_canonical_dataset_structure():
    params = load_parameters_obj(DEFAULT_PARAMETERS_PATH)
    G = load_graph(DEFAULT_NETWORK_PATH)
    report = validate_network(G, params)
    assert report.is_valid, report.errors

    info = analyze_network(G, params.source, params.sink)
    assert info["num_nodes"] == 30
    assert info["num_arcs"] == 113
    assert info["is_dag"] is True
    assert info["layer_arc_counts"] == {"S->D": 5, "D->K": 32, "K->V": 65, "V->T": 11}


def test_duplicate_arcs_rejected(tmp_path: Path):
    csv_file = tmp_path / "dup.csv"
    csv_file.write_text(
        "source,target,capacity,cost\nS,A,10,1\nS,A,5,2\nA,T,15,1\n", encoding="utf-8"
    )
    with pytest.raises(ValueError, match="Duplicate"):
        load_network_dataframe(csv_file)


def test_non_positive_capacity_rejected(tmp_path: Path):
    csv_file = tmp_path / "bad_cap.csv"
    csv_file.write_text(
        "source,target,capacity,cost\nS,A,0,1\nA,T,10,1\n", encoding="utf-8"
    )
    with pytest.raises(ValueError, match="strictly positive"):
        load_network_dataframe(csv_file)


def test_negative_cost_rejected(tmp_path: Path):
    csv_file = tmp_path / "bad_cost.csv"
    csv_file.write_text(
        "source,target,capacity,cost\nS,A,10,-2\nA,T,10,1\n", encoding="utf-8"
    )
    with pytest.raises(ValueError, match="non-negative"):
        load_network_dataframe(csv_file)
