"""Project configuration, canonical paths, and parameter schema (Member 1)."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
RESULTS_DIR = PROJECT_ROOT / "results"
FIGURES_DIR = PROJECT_ROOT / "figures"
REPORT_DIR = PROJECT_ROOT / "report"

DEFAULT_NETWORK_PATH = DATA_DIR / "network.csv"
DEFAULT_PARAMETERS_PATH = DATA_DIR / "parameters.json"


@dataclass(frozen=True)
class ProjectParameters:
    """Validated parameters for Project 19."""

    source: str = "S"
    sink: str = "T"
    expected_nodes: int = 30
    expected_arcs: int = 113
    selling_price: float = 25.0
    minimum_delivery: float = 225.0
    capacity_extension_cost: float = 40.0
    reinforcement_budget: float = 8000.0
    reinforced_arc_count: int = 2
    selling_price_variation: float = 0.10
    transport_cost_increase: float = 0.10
    hours_per_day: float = 24.0
    units: Dict[str, str] = field(
        default_factory=lambda: {
            "capacity": "Go/h",
            "cost": "EUR/Go",
            "selling_price": "EUR/Go",
            "minimum_delivery": "Go/h",
            "capacity_extension_cost": "EUR per added Go/h per day",
            "reinforcement_budget": "EUR/day",
        }
    )
    assumptions: Dict[str, str] = field(
        default_factory=lambda: {
            "hours_per_day": "24 h/day continuous operation (modeling convention, not explicit in official brief).",
            "unit": "One delivered unit equals 1 Go.",
            "reinforcement": "Exactly 2 baseline-saturated arcs selected; integer extensions >= 1 Go/h per selected arc.",
        }
    )

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ProjectParameters":
        return cls(
            source=str(data["source"]),
            sink=str(data["sink"]),
            expected_nodes=int(data.get("expected_nodes", 30)),
            expected_arcs=int(data.get("expected_arcs", 113)),
            selling_price=float(data["selling_price"]),
            minimum_delivery=float(data["minimum_delivery"]),
            capacity_extension_cost=float(data.get("capacity_extension_cost", 40.0)),
            reinforcement_budget=float(data.get("reinforcement_budget", 8000.0)),
            reinforced_arc_count=int(data.get("reinforced_arc_count", 2)),
            selling_price_variation=float(data.get("selling_price_variation", 0.10)),
            transport_cost_increase=float(data.get("transport_cost_increase", 0.10)),
            hours_per_day=float(data.get("hours_per_day", 24.0)),
            units=dict(data.get("units", {})),
            assumptions=dict(data.get("assumptions", {})),
        )

    def to_dict(self) -> Dict[str, Any]:
        return {
            "source": self.source,
            "sink": self.sink,
            "expected_nodes": self.expected_nodes,
            "expected_arcs": self.expected_arcs,
            "selling_price": self.selling_price,
            "minimum_delivery": self.minimum_delivery,
            "capacity_extension_cost": self.capacity_extension_cost,
            "reinforcement_budget": self.reinforcement_budget,
            "reinforced_arc_count": self.reinforced_arc_count,
            "selling_price_variation": self.selling_price_variation,
            "transport_cost_increase": self.transport_cost_increase,
            "hours_per_day": self.hours_per_day,
            "units": self.units,
            "assumptions": self.assumptions,
        }


def load_parameters_obj(path: Path | str = DEFAULT_PARAMETERS_PATH) -> ProjectParameters:
    """Load parameters.json into a ProjectParameters dataclass."""
    with Path(path).open("r", encoding="utf-8") as f:
        raw = json.load(f)
    return ProjectParameters.from_dict(raw)
