# Member Contributions & Integration Record

| Member | Name | Contribution | Integrated Module(s) |
|---|---|---|---|
| 1 | Htalal Mohamed Rayan | Network data, layered DAG modeling, validation & topology visualization | `src/config.py`, `src/data_loader.py`, `src/network.py`, `src/validation.py` |
| 2 | Marouan Ahmed | Iterative DFS Ford–Fulkerson solver, flow validation & unit tests | `src/flow/ford_fulkerson.py`, `tests/test_ford_fulkerson.py` |
| 3 | Koukab Wiam | BFS Edmonds–Karp solver & residual-graph minimum cut | `src/flow/edmonds_karp.py`, `src/flow/min_cut.py`, `tests/test_edmonds_karp_min_cut.py` |
| 4 | Akioud Rayan | Economic LP optimization (SciPy/HiGHS), Jupyter notebook & LaTeX/MD report | `src/economic_model.py`, `notebooks/member_4.ipynb`, `report/member_4.*`, `tests/test_economic_model.py` |
| 5 | Harir Ibtissam | Capacity reinforcement (equal-split heuristic & exact MILP) | `src/reinforcement.py`, `tests/test_reinforcement.py` |
| 6 | Ilyasse Makaoui | Price, cost, capacity & reinforcement sensitivity analysis | `src/sensitivity.py`, `src/visualization.py`, `tests/test_sensitivity.py`, `report/member_6_sensibilite.md` |

## Key Fixes Applied During Integration

- **Fixed MILP capacity-bound bug**: Restricted capacity upper bounds strictly to `a.capacity` on non-eligible arcs (preventing non-reinforced arcs from exceeding capacity in general graphs).
- **Resolved broken pytest collection**: Removed stale/duplicate modules (`src/ford_fulkerson.py`, `src/network/*`, root `network.csv`) and stale toy-graph results (`maximum_flow = 16`). All 24 unit/integration tests now pass.
- **Unified Streamlit dashboard & interactive presentation**: Re-wired `app.py` to the canonical `src/` package and added the self-contained French HTML presentation (`presentation/index.html`).
