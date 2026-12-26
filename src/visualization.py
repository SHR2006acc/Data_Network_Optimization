"""Reproducible Matplotlib figure generation across Members 1, 3, 5, and 6."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np

from src.flow.results import CutResult, EconomicResult, FlowResult, ReinforcementResult
from src.sensitivity import PRICE, solve_margin


def _layered_positions(G: nx.DiGraph, source: str = "S") -> Dict[str, Tuple[float, float]]:
    """Compute clean deterministic left-to-right layered positions for S -> D -> K -> V -> T."""
    levels: Dict[int, List[str]] = {}
    for node in G.nodes():
        lvl = nx.shortest_path_length(G, source, node) if nx.has_path(G, source, node) else 0
        levels.setdefault(lvl, []).append(node)
    for nodes in levels.values():
        nodes.sort()

    pos: Dict[str, Tuple[float, float]] = {}
    for lvl, nodes in levels.items():
        offset = (len(nodes) - 1) / 2.0
        for i, node in enumerate(nodes):
            pos[node] = (lvl * 3.2, offset - i)
    return pos


def plot_network_structure(G: nx.DiGraph, output_path: Path | str) -> Path:
    """Member 1 figure: 5-layer directed network topology."""
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    pos = _layered_positions(G, "S")

    colors = []
    for n in G.nodes():
        if n in ("S", "T"):
            colors.append("#DC2626")
        elif n.startswith("D"):
            colors.append("#2563EB")
        elif n.startswith("K"):
            colors.append("#0891B2")
        else:
            colors.append("#4F46E5")

    fig, ax = plt.subplots(figsize=(18, 10))
    nx.draw_networkx_nodes(
        G, pos, node_color=colors, node_size=1050, edgecolors="#0F172A", linewidths=1.0, ax=ax
    )
    nx.draw_networkx_labels(G, pos, font_size=8.5, font_weight="bold", font_color="white", ax=ax)
    nx.draw_networkx_edges(
        G, pos, arrows=True, arrowsize=11, width=0.9, alpha=0.42, edge_color="#475569",
        connectionstyle="arc3,rad=0.04", node_size=1050, ax=ax,
    )

    layer_titles = ["Source (S)", "Couche D (5)", "Couche K (12)", "Couche V (11)", "Puits (T)"]
    y_top = max(y for _, y in pos.values()) + 1.3
    for i, label in enumerate(layer_titles):
        ax.text(i * 3.2, y_top, label, ha="center", fontsize=11, fontweight="bold", color="#0F172A")

    ax.set_title("Projet 19 — Structure du réseau orienté (30 nœuds, 113 arcs)", fontsize=15, fontweight="bold")
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(out, dpi=200, bbox_inches="tight")
    plt.close(fig)
    return out


def plot_max_flow_and_min_cut(
    G: nx.DiGraph, flow_res: FlowResult, cut_res: CutResult, output_path: Path | str
) -> Path:
    """Member 3 figure: Maximum flow with minimum-cut arcs highlighted."""
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    pos = _layered_positions(G, flow_res.source)
    cut_set = {(u, v) for u, v, _ in cut_res.cut_arcs}

    active_edges = [(u, v) for (u, v), f in flow_res.flows.items() if f > 1e-6 and (u, v) not in cut_set]
    inactive_edges = [(u, v) for (u, v), f in flow_res.flows.items() if f <= 1e-6 and (u, v) not in cut_set]
    cut_edges = list(cut_set)

    fig, ax = plt.subplots(figsize=(18, 10))
    node_colors = ["#DC2626" if n in cut_res.reachable_set else "#1E293B" for n in G.nodes()]
    nx.draw_networkx_nodes(G, pos, node_color=node_colors, node_size=1000, edgecolors="white", linewidths=1.2, ax=ax)
    nx.draw_networkx_labels(G, pos, font_size=8.5, font_weight="bold", font_color="white", ax=ax)

    nx.draw_networkx_edges(G, pos, edgelist=inactive_edges, edge_color="#CBD5E1", width=0.6, alpha=0.35, arrows=True, arrowsize=8, node_size=1000, ax=ax)
    nx.draw_networkx_edges(G, pos, edgelist=active_edges, edge_color="#0284C7", width=1.8, alpha=0.75, arrows=True, arrowsize=11, node_size=1000, ax=ax)
    nx.draw_networkx_edges(G, pos, edgelist=cut_edges, edge_color="#DC2626", width=3.4, alpha=0.95, arrows=True, arrowsize=14, node_size=1000, ax=ax)

    edge_labels = {(u, v): f"{int(cap)} Go/h" for u, v, cap in cut_res.cut_arcs}
    nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, font_size=9, font_color="#B91C1C", font_weight="bold", ax=ax)

    ax.set_title(
        f"Flot maximal ({flow_res.max_flow:.0f} Go/h) et coupe minimale ({len(cut_edges)} arcs, capacité = {cut_res.cut_capacity:.0f} Go/h)",
        fontsize=14, fontweight="bold",
    )
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(out, dpi=200, bbox_inches="tight")
    plt.close(fig)
    return out


def plot_economic_routing(
    G: nx.DiGraph, econ_res: EconomicResult, output_path: Path | str
) -> Path:
    """Member 4 figure: Optimal 225 Go/h minimum-cost economic routing subgraph."""
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    pos = _layered_positions(G, "S")

    active_edges = [(u, v) for (u, v), f in econ_res.flows.items() if f > 1e-6]
    inactive_edges = [(u, v) for (u, v), f in econ_res.flows.items() if f <= 1e-6]
    active_widths = [1.4 + (econ_res.flows[(u, v)] / 86.0) * 3.0 for (u, v) in active_edges]

    fig, ax = plt.subplots(figsize=(18, 10))
    node_colors = [
        "#B45309" if n in ("S", "T") else "#1E293B"
        for n in G.nodes()
    ]
    nx.draw_networkx_nodes(
        G, pos, node_color=node_colors, node_size=1000, edgecolors="white", linewidths=1.1, ax=ax
    )
    nx.draw_networkx_labels(G, pos, font_size=8.5, font_weight="bold", font_color="white", ax=ax)

    nx.draw_networkx_edges(
        G, pos, edgelist=inactive_edges, edge_color="#CBD5E1", width=0.6, alpha=0.25,
        arrows=True, arrowsize=8, node_size=1000, ax=ax,
    )
    nx.draw_networkx_edges(
        G, pos, edgelist=active_edges, edge_color="#D97706", width=active_widths, alpha=0.92,
        arrows=True, arrowsize=12, node_size=1000, ax=ax,
    )

    edge_labels = {(u, v): f"{econ_res.flows[(u, v)]:.0f}" for (u, v) in active_edges}
    nx.draw_networkx_edge_labels(
        G, pos, edge_labels=edge_labels, font_size=8, font_color="#92400E", font_weight="bold", ax=ax
    )

    ax.set_title(
        f"Routage économique optimal ({len(active_edges)} arcs actifs / 113) — "
        f"{econ_res.delivered_flow:.0f} Go/h | Coût {econ_res.transport_cost_per_hour:.0f} €/h | "
        f"Marge {econ_res.margin_per_hour:.2f} €/h",
        fontsize=13.5,
        fontweight="bold",
    )
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(out, dpi=200, bbox_inches="tight")
    plt.close(fig)
    return out


def plot_reinforcement_comparison(
    equal_res: ReinforcementResult, milp_res: ReinforcementResult, output_path: Path | str
) -> Path:
    """Member 5 figure: Before vs After reinforcement throughput comparison."""
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    labels = [
        "Contrat minimal",
        "Flot initial\n(référence)",
        "Renforcement\n(partage égal 100/100)",
        "Renforcement\n(MILP exact)",
    ]
    values = [225.0, equal_res.initial_max_flow, equal_res.new_max_flow, milp_res.new_max_flow]
    colors = ["#64748B", "#2563EB", "#0891B2", "#16A34A"]

    fig, ax = plt.subplots(figsize=(9, 5.2))
    bars = ax.bar(labels, values, color=colors, width=0.55, edgecolor="#0F172A", linewidth=0.8)
    for bar, val in zip(bars, values):
        ax.text(
            bar.get_x() + bar.get_width() / 2.0,
            val + 12,
            f"{val:.0f} Go/h",
            ha="center",
            va="bottom",
            fontsize=10.5,
            fontweight="bold",
        )
    ax.set_ylim(0, max(values) * 1.18)
    ax.set_ylabel("Débit (Go/h)")
    ax.set_title("Impact du renforcement de 2 arcs saturés (budget 8 000 €/jour)")
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(out, dpi=180)
    plt.close(fig)
    return out


def plot_margin_vs_price(edges: List[Dict], output_path: Path | str) -> Tuple[Path, float]:
    """Member 6 figure: Economic margin and delivered flow vs selling price."""
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    ref = solve_margin(edges)
    assert ref is not None
    breakeven = ref["transport_cost_EUR_h"] / ref["delivered_Go_h"]

    prices = np.arange(20.0, 35.01, 0.25)
    margins, delivered = [], []
    for p in prices:
        sol = solve_margin(edges, price=float(p))
        assert sol is not None
        margins.append(sol["margin_EUR_h"])
        delivered.append(sol["delivered_Go_h"])

    fig, ax1 = plt.subplots(figsize=(9, 5.2))
    ax1.plot(prices, margins, color="#1D4ED8", lw=2.2, label="Marge horaire (€/h)")
    ax1.axhline(0, color="#64748B", lw=0.9)
    ax1.axvline(breakeven, color="#DC2626", ls="--", lw=1.4, label=f"Seuil de rentabilité ({breakeven:.2f} €/Go)")
    ax1.axvline(PRICE, color="#475569", ls=":", lw=1.4, label=f"Prix actuel ({PRICE:.0f} €/Go)")
    ax1.set_xlabel("Prix de vente (€/Go)")
    ax1.set_ylabel("Marge économique (€/h)")
    ax1.grid(alpha=0.3)

    ax2 = ax1.twinx()
    ax2.plot(prices, delivered, color="#EA580C", lw=1.6, ls="-.", label="Débit livré (Go/h)")
    ax2.set_ylabel("Débit livré (Go/h)")

    handles = [ax1.get_lines()[0], ax1.get_lines()[2], ax1.get_lines()[3], ax2.get_lines()[0]]
    ax1.legend(handles, [h.get_label() for h in handles], loc="upper left")
    ax1.set_title("Sensibilité de la marge au prix de vente (livraison min. 225 Go/h)")
    fig.tight_layout()
    fig.savefig(out, dpi=180)
    plt.close(fig)
    return out, breakeven
