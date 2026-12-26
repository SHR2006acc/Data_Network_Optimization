"""Canonical data loader for network.csv and parameters.json (Member 1)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

import networkx as nx
import numpy as np
import pandas as pd

from src.config import DEFAULT_NETWORK_PATH, DEFAULT_PARAMETERS_PATH

REQUIRED_COLUMNS = {"source", "target", "capacity", "cost"}


def load_network_dataframe(csv_path: Path | str = DEFAULT_NETWORK_PATH) -> pd.DataFrame:
    """Load and validate raw edge rows from network.csv without mutating the source file."""
    path = Path(csv_path)
    if not path.exists():
        raise FileNotFoundError(f"Network CSV not found: {path}")

    df = pd.read_csv(path)
    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns in {path}: {sorted(missing)}")

    if df.empty:
        raise ValueError(f"Network CSV is empty: {path}")

    df = df.copy().reset_index(drop=True)
    df["source"] = df["source"].astype(str).str.strip()
    df["target"] = df["target"].astype(str).str.strip()

    if (df["source"] == "").any() or (df["target"] == "").any():
        raise ValueError("Network CSV contains empty node labels.")

    if (df["source"] == df["target"]).any():
        loops = df[df["source"] == df["target"]][["source", "target"]].to_dict("records")
        raise ValueError(f"Self-loops detected in network CSV: {loops}")

    for col in ("capacity", "cost"):
        df[col] = pd.to_numeric(df[col], errors="raise").astype(float)

    if not np.isfinite(df[["capacity", "cost"]].to_numpy()).all():
        raise ValueError("Network CSV contains non-finite numeric values.")

    if (df["capacity"] <= 0).any():
        raise ValueError("All arc capacities must be strictly positive.")

    if (df["cost"] < 0).any():
        raise ValueError("Arc transportation costs must be non-negative.")

    pairs = list(zip(df["source"], df["target"]))
    if len(pairs) != len(set(pairs)):
        seen = set()
        dups = [p for p in pairs if p in seen or seen.add(p)]
        raise ValueError(f"Duplicate directed arcs detected: {dups}")

    return df


def load_edges(csv_path: Path | str = DEFAULT_NETWORK_PATH) -> List[Dict[str, Any]]:
    """Return validated edge records [{source, target, capacity, cost}, ...]."""
    df = load_network_dataframe(csv_path)
    return [
        {
            "source": r.source,
            "target": r.target,
            "capacity": float(r.capacity),
            "cost": float(r.cost),
        }
        for r in df.itertuples(index=False)
    ]


def load_graph(csv_path: Path | str = DEFAULT_NETWORK_PATH) -> nx.DiGraph:
    """Build a directed NetworkX graph from the canonical network CSV."""
    df = load_network_dataframe(csv_path)
    G = nx.DiGraph()
    for row in df.itertuples(index=False):
        G.add_edge(
            row.source,
            row.target,
            capacity=float(row.capacity),
            cost=float(row.cost),
        )
    return G


def load_parameters(json_path: Path | str = DEFAULT_PARAMETERS_PATH) -> Dict[str, Any]:
    """Load project parameters dictionary from parameters.json."""
    path = Path(json_path)
    if not path.exists():
        raise FileNotFoundError(f"Parameters JSON not found: {path}")
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)
