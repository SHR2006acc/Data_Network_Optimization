"""Shared result dataclasses across Members 1 through 6."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple


@dataclass
class AugmentationRecord:
    """Single augmenting-path iteration record."""

    iteration: int
    path: List[str]
    bottleneck: float
    cumulative_flow: float


@dataclass
class FlowResult:
    """Normalized maximum-flow result returned by Ford–Fulkerson and Edmonds–Karp."""

    algorithm: str
    source: str
    sink: str
    max_flow: float
    flows: Dict[Tuple[str, str], float]
    residual_graph: Dict[str, Dict[str, float]]
    augmentations: List[AugmentationRecord] = field(default_factory=list)
    saturated_arcs: List[Tuple[str, str]] = field(default_factory=list)
    execution_time_ms: float = 0.0
    unit: str = "Go/h"

    @property
    def num_augmentations(self) -> int:
        return len(self.augmentations)


@dataclass
class CutResult:
    """Minimum s-t cut derived from residual reachability."""

    source: str
    sink: str
    reachable_set: List[str]
    unreachable_set: List[str]
    cut_arcs: List[Tuple[str, str, float]]
    cut_capacity: float
    unit: str = "Go/h"


@dataclass
class EconomicResult:
    """Economic LP optimization result (Member 4)."""

    status: str
    success: bool
    delivered_flow: float
    selling_price: float
    cost_factor: float
    revenue_per_hour: float
    transport_cost_per_hour: float
    margin_per_hour: float
    hours_per_day: Optional[float]
    margin_per_day: Optional[float]
    flows: Dict[Tuple[str, str], float]
    active_arcs: int
    saturated_arcs: int
    validation: Dict[str, bool] = field(default_factory=dict)


@dataclass
class ReinforcementResult:
    """Capacity reinforcement optimization result (Member 5)."""

    method: str
    status: str
    initial_max_flow: float
    new_max_flow: float
    throughput_gain: float
    gain_percentage: float
    selected_arcs: List[Dict[str, Any]]
    total_added_capacity: float
    reinforcement_cost: float
    budget: float
    verified_max_flow: float
    assumptions: Dict[str, Any] = field(default_factory=dict)
