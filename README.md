<<<<<<< HEAD
# Project 19 — Data Network Optimization

A reproducible Python application for maximum flow, minimum cut, economic flow optimization, capacity reinforcement, and sensitivity analysis. The CLI and Streamlit dashboard use the same calculations in `src/`.

## Install and run

Use Python 3.13 or newer. From this directory:

```powershell
py -3.13 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pytest
python main.py all
streamlit run app.py
```

Individual CLI commands:

```powershell
python main.py validate
python main.py ford-fulkerson
python main.py edmonds-karp
python main.py min-cut
python main.py economics
python main.py reinforcement
python main.py sensitivity
```

Override the inputs and results folder with `--network path\network.csv --parameters path\parameters.json --out path\results`. The dashboard accepts optional CSV and JSON uploads. Its complete workflow writes the reproducible result package to `results/`.

## Input, units, and modeling choices

`network.csv` is the supplied dataset (`source,target,capacity,cost`), and `parameters.json` is the supplied parameter set. Loading rejects missing columns, duplicate directed arcs, self loops, non-finite or nonpositive capacities, negative costs, and invalid source/sink definitions. The network uses Go/hour capacities and EUR/Go transportation and sale prices. Flow times unit cost is EUR/hour.

The baseline economic model maximizes sales revenue less all arc transportation costs, with continuous arc flows, flow conservation at intermediate nodes, capacity bounds, and minimum delivery. Daily margin is reported only under the configured 24-hour continuous-operation assumption; the official brief does not specify operating hours.

Reinforcement uses a mixed integer linear model, exactly two baseline-saturated eligible arcs, positive integer additions to both selected arcs, the configured EUR per added Go/hour per day cost, and a budget cap. It maximizes post-reinforcement flow. The CLI reports the chosen arcs and additions. This integer/positive interpretation is explicit because the official brief does not settle it. Source arc candidate results in the member 5 material are preserved as comparison context, not forced as the optimizer answer.

Sensitivity re-solves economic scenarios for price ±10% and costs +10%. It also tests each input arc individually at outage, −10%, and +10% capacity. Every case starts from original capacities. The figure for outages summarizes the per-arc sweep; it is not an exhaustive multi-arc failure study.

## Application structure

| File | Purpose |
|---|---|
| `main.py` | CLI and individual analyses |
| `app.py` | Streamlit dashboard |
| `src/model.py` | Validated canonical input model and flow validation |
| `src/flow/algorithms.py` | DFS Ford–Fulkerson, BFS Edmonds–Karp, residual min cut |
| `src/economics.py` | SciPy/HiGHS economic LP and reinforcement MILP |
| `src/sensitivity.py` | Price, cost, and individual capacity scenarios |
| `src/reporting.py` | JSON/CSV exports and reproducible figures |
| `src/workflow.py` | Shared end-to-end orchestration |
| `tests/` | Mathematical, input, and integration tests |

## Verification targets

The supplied inputs should produce 30 nodes, 113 arcs, maximum flow 379 Go/hour, and a minimum cut of five source arcs with capacity 379 Go/hour. The economic solution should deliver 225 Go/hour at €6,560/hour transport cost and −€935/hour margin (−€22,440/day under the 24-hour assumption). Price −10%, price +10%, and transport costs +10% yield −€1,497.50/hour, −€372.50/hour, and −€1,591/hour respectively. Figures and result tables are calculated at runtime rather than embedded as answer constants.

`python main.py all` writes JSON summaries, CSV summaries, per-arc flows, augmenting paths, minimum-cut arcs, sensitivity tables, and PNG figures under `results/`.

## Member contribution mapping

See [`docs/contributions.md`](docs/contributions.md) for the evidence, integration decisions, and gaps for each of the six members. The original ZIPs remain the source of record; empty PDFs and missing code are recorded rather than represented as reviewed implementations.
=======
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
>>>>>>> d284e5931f0f9408defd6967b7da31eec83a7bc1
