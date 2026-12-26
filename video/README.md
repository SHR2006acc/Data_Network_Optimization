# Video Recordings — Team Walkthroughs

Place each team member's screen recording in this folder using a consistent naming convention:

- `01_htalal_mohamed_rayan_network_modeling.mp4`
- `02_marouan_ahmed_ford_fulkerson.mp4`
- `03_koukab_wiam_edmonds_karp_min_cut.mp4`
- `04_akioud_rayan_economic_optimization.mp4`
- `05_harir_ibtissam_capacity_reinforcement.mp4`
- `06_ilyasse_makaoui_sensitivity_analysis.mp4`

## Suggested Recording Flow (2–4 minutes per speaker)

1. **Htalal Mohamed Rayan**: Show `data/network.csv`, `data/parameters.json`, run `src/validation.py` checks, and display `figures/network_structure.png`.
2. **Marouan Ahmed**: Walk through `src/flow/ford_fulkerson.py` (`FordFulkersonSolver`, residual graph, DFS) and run `pytest tests/test_ford_fulkerson.py -v`.
3. **Koukab Wiam**: Walk through `src/flow/edmonds_karp.py` and `src/flow/min_cut.py`, showing the 15 BFS augmentations and `figures/max_flow_min_cut.png` proving `max_flow == cut_capacity == 379 Go/h`.
4. **Akioud Rayan**: Open `notebooks/member_4.ipynb` in Jupyter, walk from the problem statement and LP equations (`113` variables, `28` conservation constraints, `F >= 225`) through live execution with SciPy/HiGHS, showing `225 Go/h`, `6,560 EUR/h` cost, and `-935 EUR/h` margin (`-22,440 EUR/day` at 24 h/day).
5. **Harir Ibtissam**: Present `src/reinforcement.py` (equal-split vs exact MILP), showing how reinforcing 2 saturated source arcs within `8,000 EUR/day` raises capacity from `379` to `579 Go/h` (`+52.77%`) and display `figures/reinforcement_comparison.png`.
6. **Ilyasse Makaoui**: Present `src/sensitivity.py`, `figures/margin_vs_price.png` (breakeven `29.16 EUR/Go`), price/cost scenarios, and single-arc outage resilience.
