# Member contributions and integration record

The source archives were inventoried before integration. Existing member code was treated as project material and technical input; it does not override the official brief or this application specification.

| Member | Supplied contribution | Integrated result and changes |
|---|---|---|
| 1 | Starter repository with network loading/validation, graph visualization, DFS Ford–Fulkerson, flow exports, data and parameters. | Canonical validated loader, DFS residual implementation with augmenting history, shared flow checks, package-safe layout, deterministic exports, and layered network figure. Removed duplicated parsing behavior by using one edge model. |
| 2 | Ford–Fulkerson pytest expectations, feasible per-arc flow CSV, and a chapter PDF that is zero bytes. Expected Python module was not supplied. | Reconstructed the missing class/helper API from the supplied tests and implemented it over the shared residual algorithm. Added reverse-residual cancellation coverage and feasibility checks. The CSV is treated as a feasible flow example, not proof of an unseen implementation. |
| 3 | Edmonds–Karp BFS, augmenting paths, minimum-cut computation, own data/parameters and execution artifacts. | Reimplemented the BFS logic using indexed residual edges so reverse arcs are handled safely; fixed the package/import/data path issue through shared modules; cut comes from residual reachability and is checked against flow value. Duplicate arcs are rejected. |
| 4 | TeX economic LP report and rendered PDF; no Python implementation. | Implemented the stated continuous LP with conservation, capacities, delivery lower bound, and revenue less transport cost using SciPy/HiGHS. Results are recalculated and independently checked. Kept daily hours assumption explicit. |
| 5 | Nested archives with fixed equal-split reinforcement, candidate/comparison exports, and MILP summaries; report PDF is zero bytes. | Added a SciPy mixed-integer model with exactly two saturated candidates, positive integer capacity increases, configured budget, and a fresh max-flow check after capacity changes. Fixed equal-split remains a separate documented member scenario; no empty report content was inferred. |
| 6 | Sensitivity code/tests/report, price figure and CSVs for price/cost, per-arc capacity and source-only reinforcement sweeps. | Reused scenario intent but routed all runs through the shared LP and flow functions. Price ±10%, cost +10%, and outage/±10% per-arc scenarios are recalculated from fresh copies. Source-only, 20-unit reinforcement sweep is documented as limited search scope, not a global optimum. |

## Verified limitations and assumptions

- Member 2 Ford–Fulkerson source code was absent; only its tests and flow CSV were present. Its chapter PDF is empty.
- Member 5 report PDF is empty. Member 5 code/data archives are present and were inspected.
- Member 4's implementation was specified in TeX and implemented here; no supplied Python source existed.
- The official brief does not determine whether reinforcement is integer or whether each selected arc must receive positive capacity. This implementation chooses positive integer additions on exactly two arcs and states that interpretation.
- The 24-hour day comes from member parameters and reports, not the official requirement. It is retained as a configurable assumption.
- Max-flow arc assignments can differ by algorithm while flow value, feasibility, and cut equality agree.
- Sensitivity capacity cases change one arc at a time. Member 6's reinforcement sweep only examines source arcs at a 20 Go/hour grid step.
