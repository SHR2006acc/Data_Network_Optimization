# Video Recordings — Member Walkthroughs

Place each member's screen recording in this folder using a consistent naming convention:

- `01_member1_network_modeling.mp4`
- `02_member2_ford_fulkerson.mp4`
- `03_member3_edmonds_karp_min_cut.mp4`
- `04_member4_economic_optimization.mp4`
- `05_member5_capacity_reinforcement.mp4`
- `06_member6_sensitivity_analysis.mp4`

## Suggested Recording Flow (2–4 minutes per member)

1. **Member 1**: Show `data/network.csv`, `data/parameters.json`, run `src/validation.py` checks, and display `figures/network_structure.png`.
2. **Member 2**: Walk through `src/flow/ford_fulkerson.py` (`FordFulkersonSolver`, residual graph, DFS) and run `pytest tests/test_ford_fulkerson.py -v`.
3. **Member 3**: Walk through `src/flow/edmonds_karp.py` and `src/flow/min_cut.py`, showing the 15 BFS augmentations and `figures/max_flow_min_cut.png` proving `max_flow == cut_capacity == 379 Go/h`.
4. **Member 4**: Open `notebooks/member_4.ipynb` in Jupyter, walk from the problem statement and LP equations (`113` variables, `28` conservation constraints, `F >= 225`) through live execution with SciPy/HiGHS, showing `225 Go/h`, `6,560 EUR/h` cost, and `-935 EUR/h` margin (`-22,440 EUR/day` at 24 h/day).
5. **Member 5**: Present `src/reinforcement.py` (equal-split vs exact MILP), showing how reinforcing 2 saturated source arcs within `8,000 EUR/day` raises capacity from `379` to `579 Go/h` (`+52.77%`) and display `figures/reinforcement_comparison.png`.
6. **Member 6**: Present `src/sensitivity.py`, `figures/margin_vs_price.png` (breakeven `29.16 EUR/Go`), price/cost scenarios, and single-arc outage resilience.
