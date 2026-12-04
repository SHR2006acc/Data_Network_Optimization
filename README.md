# Project 19 — Data network optimization
ENSAM IAGI | Six-member starter kit

## Setup
Python 3.10 or newer. From this folder:
```bash
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python validate_data.py
python -m pytest
```
The validation script requires only the Python standard library.

## Data
`data/network.csv` transcribes all 113 arcs from the professor's printed pages 64–65. Each directed arc has source, target, capacity (Go/h), cost (EUR/Go). `data/parameters.json` stores the contractual and economic parameters. The 24-hour operating day is a modeling assumption, and one unit is interpreted as one Go; confirm these assumptions as a team. Do not overwrite original capacities when testing scenarios.

Shared helpers:
```python
from src.data_loader import load_edges, load_parameters, load_graph
edges = load_edges()
params = load_parameters()
graph = load_graph()
```

## Work packages
| Member | Own module(s) | Main output |
|---|---|---|
| 1 | network.py, validation.py | Graph, statistics, flow validation |
| 2 | ford_fulkerson.py | Maximum flow and per-arc flow |
| 3 | edmonds_karp.py, min_cut.py | Minimum cut, saturated arcs, comparison |
| 4 | economic_model.py | Optimal flow, revenue, costs, margin |
| 5 | reinforcement.py | Reinforcement scenarios and throughput gains |
| 6 | sensitivity.py | Price/cost scenarios and recommendations |

Create your modules under `src/`, tests under `tests/`, figures under `figures/`, numerical outputs under `results/`, and individual report drafts under `report/`. Use one Git branch per member. No solution algorithms are included.

## Shared interfaces
Input graph uses NetworkX DiGraph edge attributes `capacity` and `cost`. For custom algorithms, the list of edge dictionaries is available via `load_edges()`. Export per-arc results as CSV with columns `source,target,capacity,cost,flow` (Go/h). Export scenario summaries separately with clearly labeled units. Proposed shared function interfaces: `max_flow(graph, source, sink)` returns `(value, flows)` where `flows` is a dictionary keyed by `(source,target)`; `solve_economic(edges, params)` returns a dictionary with `status`, `flow_value`, `flows`, `revenue_per_hour`, `cost_per_hour`, `margin_per_hour`, `margin_per_day`. These interfaces are recommendations, not professor requirements. Agree on changes before integrating. Use independent library baselines while teammates develop their own modules.

## Source and scope
Professor's Project 19 brief, printed pages 63–65 and 69. Dataset validation does not establish optimal flows or profitability. All six members must implement and interpret their own results.
