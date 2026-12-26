# Project 19 — Data Network Optimization: Maximum Flow & Minimum Cut

**Program:** Operations Research Mini-Project (IAGI, ENSAM Casablanca)  
**Scope:** Unified end-to-end optimization pipeline on a single canonical dataset (`30` nodes, `113` directed arcs).

---

## Team & Responsibilities

| Name | Role & Deliverables |
|---|---|
| **Htalal Mohamed Rayan** | Network data, layered DAG modeling, validation & topology visualization (`src/config.py`, `src/data_loader.py`, `src/network.py`, `src/validation.py`) |
| **Marouan Ahmed** | Iterative DFS Ford–Fulkerson solver, flow validation & unit tests (`src/flow/ford_fulkerson.py`, `tests/test_ford_fulkerson.py`) |
| **Koukab Wiam** | BFS Edmonds–Karp solver & residual-graph minimum cut (`src/flow/edmonds_karp.py`, `src/flow/min_cut.py`) |
| **Akioud Rayan** | Economic LP optimization via SciPy/HiGHS & Jupyter walkthrough (`src/economic_model.py`, `notebooks/member_4.ipynb`) |
| **Harir Ibtissam** | Capacity reinforcement: equal-split heuristic & exact MILP (`src/reinforcement.py`) |
| **Ilyasse Makaoui** | Price, cost, capacity & reinforcement sensitivity analysis (`src/sensitivity.py`, `src/visualization.py`) |

---

## Project Structure

```text
data-network-optimization/
├── main.py                         # Unified CLI running the full optimization pipeline
├── app.py                          # Interactive Streamlit dashboard (`streamlit run app.py`)
├── requirements.txt                # Python dependencies
├── pytest.ini                      # Pytest configuration (scoped to tests/)
├── data/
│   ├── network.csv                 # Canonical read-only network dataset (30 nodes, 113 arcs)
│   └── parameters.json             # Economic & reinforcement parameters + explicit assumptions
├── src/
│   ├── config.py                   # ProjectParameters dataclass and canonical paths
│   ├── data_loader.py              # Htalal Mohamed Rayan: validated CSV/JSON loader
│   ├── network.py                  # Htalal Mohamed Rayan: layered DAG topology analysis
│   ├── validation.py               # Htalal Mohamed Rayan & Marouan Ahmed: network & flow checks
│   ├── flow/
│   │   ├── results.py              # Shared typed result dataclasses
│   │   ├── ford_fulkerson.py       # Marouan Ahmed: iterative DFS Ford–Fulkerson solver
│   │   ├── edmonds_karp.py         # Koukab Wiam: BFS Edmonds–Karp solver
│   │   └── min_cut.py              # Koukab Wiam: residual reachability minimum cut
│   ├── economic_model.py           # Akioud Rayan: SciPy/HiGHS economic LP optimization
│   ├── reinforcement.py            # Harir Ibtissam: equal-split & exact MILP reinforcement
│   ├── sensitivity.py              # Ilyasse Makaoui: price, cost, capacity & reinforcement sensitivity
│   ├── visualization.py            # Reproducible Matplotlib figures
│   └── reporting.py                # Unified CSV/JSON reporting
├── notebooks/
│   └── member_4.ipynb              # Akioud Rayan: interactive Jupyter notebook walkthrough
├── tests/                          # Unified pytest suite (24 tests covering all 6 stages)
├── results/                        # Generated reproducible CSV/JSON outputs
├── figures/                        # Generated reproducible PNG figures
├── report/                         # Team reports (Markdown, LaTeX, PDF)
├── presentation/
│   └── index.html                  # Interactive 16:9 French HTML presentation
├── video/
│   └── README.md                   # Screen-recording guide per team member
└── docs/                           # Official brief (PDF), methods & integration record
```

---

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the full test suite (24 tests)
python -m pytest -v

# 3. Execute the complete pipeline and regenerate all results/ and figures/
python main.py

# 4. (Optional) Launch the interactive Streamlit dashboard
streamlit run app.py
```

Open `presentation/index.html` directly in any modern browser for the interactive French slide deck (arrow keys / `Space` to navigate, click any speaker in the bottom bar to jump to their section, `F` for fullscreen).

---

## Verified Key Results (Computed from `data/network.csv`)

| Stage | Author | Method | Verified Output |
|---|---|---|---|
| Network | Htalal Mohamed Rayan | Directed 5-layer DAG (`S -> D -> K -> V -> T`) | 30 nodes, 113 arcs (`5`, `32`, `65`, `11`) |
| Max Flow (DFS) | Marouan Ahmed | Ford–Fulkerson (`O(E · \|f*\|)`) | **379 Go/h** (+154 Go/h over 225 Go/h contract) |
| Max Flow (BFS) & Cut | Koukab Wiam | Edmonds–Karp (`O(V · E²)`) + residual cut | **379 Go/h** in 15 augmentations; min-cut `X = {S}` (5 arcs, capacity 379 Go/h) |
| Economic LP | Akioud Rayan | SciPy / HiGHS LP (113 vars, 28 conservation eqs) | Delivery **225 Go/h**, cost **6,560 €/h**, revenue **5,625 €/h**, margin **−935 €/h** (−22,440 €/day at 24 h/day) |
| Reinforcement | Harir Ibtissam | Equal-split (100+100) & Exact MILP (HiGHS) | **579 Go/h** (+200 Go/h, +52.77%) for **8,000 €/day** on 2 source-cut arcs |
| Sensitivity | Ilyasse Makaoui | Price ±10%, costs +10%, arc outages, source sweep | Breakeven **29.16 €/Go**; price −10% -> −1,497.50 €/h; +10% -> −372.50 €/h; costs +10% -> −1,591.00 €/h |

---

## Explicit Modeling Assumptions & Units

- **Hourly vs Daily**: Flow is in `Go/h`, transport cost and selling price are in `EUR/Go`, yielding hourly economics in `EUR/h`. Daily margin (`EUR/day`) multiplies hourly margin by `hours_per_day = 24`, an explicit modeling convention configured in `data/parameters.json`.
- **Reinforcement**: Exactly `2` baseline-saturated arcs are reinforced under an `8,000 EUR/day` budget at `40 EUR per added Go/h per day`, with integer, strictly positive (`>= 1 Go/h`) additions per selected arc. Throughput gain is reported separately from hourly operating margin.
- **Static Capacities**: Baseline capacities are constant within each scenario; capacity shocks in Ilyasse Makaoui's sensitivity analysis operate on fresh copies of the dataset.
