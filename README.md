# Project 19 — Data Network Optimization: Maximum Flow & Minimum Cut

**Program:** Operations Research Mini-Project (IAGI, ENSAM Casablanca)  
**Scope:** Unified end-to-end optimization pipeline integrating Members 1 through 6 on a single canonical dataset (`30` nodes, `113` directed arcs).

---

## Project Structure

```text
data-network-optimization/
├── main.py                         # Unified CLI running Members 1 -> 6 end-to-end
├── requirements.txt                # Python dependencies
├── pytest.ini                      # Pytest configuration (scoped to tests/)
├── data/
│   ├── network.csv                 # Canonical read-only network dataset (30 nodes, 113 arcs)
│   └── parameters.json             # Economic & reinforcement parameters + explicit assumptions
├── src/
│   ├── config.py                   # ProjectParameters dataclass and canonical paths
│   ├── data_loader.py              # Member 1: validated CSV/JSON loader (rejects duplicates)
│   ├── network.py                  # Member 1: layered DAG topology analysis
│   ├── validation.py               # Member 1 & 2: network & flow feasibility checks
│   ├── flow/
│   │   ├── results.py              # Shared typed result dataclasses
│   │   ├── ford_fulkerson.py       # Member 2: iterative DFS Ford–Fulkerson solver
│   │   ├── edmonds_karp.py         # Member 3: BFS Edmonds–Karp solver
│   │   └── min_cut.py              # Member 3: residual reachability minimum cut
│   ├── economic_model.py           # Member 4: SciPy/HiGHS economic LP optimization
│   ├── reinforcement.py            # Member 5: equal-split & exact MILP reinforcement (HiGHS)
│   ├── sensitivity.py              # Member 6: price, cost, capacity & reinforcement sensitivity
│   ├── visualization.py            # Reproducible Matplotlib figures
│   └── reporting.py                # Unified CSV/JSON reporting
├── notebooks/
│   └── member_4.ipynb              # Member 4 interactive Jupyter notebook walkthrough
├── tests/                          # Unified pytest suite (24 tests covering M1 -> M6)
├── results/                        # Generated reproducible CSV/JSON outputs
├── figures/                        # Generated reproducible PNG figures
├── report/                         # Member reports (Markdown, LaTeX, PDF)
├── presentation/
│   └── index.html                  # Interactive 16:9 French HTML presentation
├── video/
│   └── README.md                   # Screen-recording guide for each member
└── docs/                           # Official brief (PDF) and technical audit
```

---

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the full test suite (Members 1 -> 6)
python -m pytest -v

# 3. Execute the complete pipeline and regenerate all results/ and figures/
python main.py
```

Open `presentation/index.html` directly in any modern browser for the interactive French slide deck (arrow keys / `Space` to navigate, `F` for fullscreen).

---

## Verified Key Results (Computed from `data/network.csv`)

| Stage | Member | Method | Verified Output |
|---|---|---|---|
| Network | M1 | Directed 5-layer DAG (`S -> D -> K -> V -> T`) | 30 nodes, 113 arcs (`5`, `32`, `65`, `11`) |
| Max Flow (DFS) | M2 | Ford–Fulkerson (`O(E · |f*|)`) | **379 Go/h** (+154 Go/h over 225 Go/h contract) |
| Max Flow (BFS) & Cut | M3 | Edmonds–Karp (`O(V · E²)`) + residual cut | **379 Go/h** in 15 augmentations; min-cut `X = {S}` (5 arcs, capacity 379 Go/h) |
| Economic LP | M4 | SciPy / HiGHS LP (113 vars, 28 conservation eqs) | Delivery **225 Go/h**, cost **6,560 €/h**, revenue **5,625 €/h**, margin **−935 €/h** (−22,440 €/day at 24 h/day) |
| Reinforcement | M5 | Equal-split (100+100) & Exact MILP (HiGHS) | **579 Go/h** (+200 Go/h, +52.77%) for **8,000 €/day** on 2 source-cut arcs |
| Sensitivity | M6 | Price ±10%, costs +10%, arc outages, source sweep | Breakeven **29.16 €/Go**; price −10% -> −1,497.50 €/h; +10% -> −372.50 €/h; costs +10% -> −1,591.00 €/h |

---

## Explicit Modeling Assumptions & Units

- **Hourly vs Daily**: Flow is in `Go/h`, transport cost and selling price are in `EUR/Go`, yielding hourly economics in `EUR/h`. Daily margin (`EUR/day`) multiplies hourly margin by `hours_per_day = 24`, an explicit modeling convention configured in `data/parameters.json`.
- **Reinforcement**: Exactly `2` baseline-saturated arcs are reinforced under an `8,000 EUR/day` budget at `40 EUR per added Go/h per day`, with integer, strictly positive (`>= 1 Go/h`) additions per selected arc. Throughput gain is reported separately from hourly operating margin.
- **Static Capacities**: Baseline capacities are constant within each scenario; capacity shocks in Member 6 operate on fresh copies of the dataset.
