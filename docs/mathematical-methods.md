# Mathematical methods and verification

## Maximum flow and minimum cut

For each directed arc `(u,v)`, capacity is `c(u,v)`. Both algorithms maintain forward residual capacity and a separate reverse residual edge. DFS augmenting paths implement Ford–Fulkerson (O(E·|f*|) for integral capacities, pseudo-polynomial); BFS shortest augmenting paths implement Edmonds–Karp (O(V·E²)). A path augmentation is the minimum residual capacity on the path. The result reports original-arc net flows and checks capacity and intermediate-node conservation.

After no augmenting path remains, reachability from S through positive residual arcs gives the source side X. The cut consists of original arcs from X to its complement. The implementation asserts `flow value = cut capacity`.

## Economic optimization

There is one continuous decision variable `x_e` per original arc. The objective is

`maximize sale_price × sum(x entering T) − sum(unit_cost_e × x_e)`

subject to flow conservation at every intermediate node, `0 ≤ x_e ≤ capacity_e`, and total delivery into T at least the contractual minimum. SciPy `linprog` minimizes the negative objective. Solver output is rechecked for capacity, conservation, delivery, and recomputed revenue/cost/margin.

## Reinforcement

Let `z_e` be integer added capacity and `y_e` binary selection for baseline-saturated eligible arcs. The MILP requires `sum(y)=2`, `z_e ≥ y_e`, `z_e ≤ M y_e`, and `extension_cost × sum(z_e) ≤ budget`. Original flow variables are bounded by original capacity plus selected additions; conservation is retained and total delivery is maximized. The selected additions are applied to a fresh network and independently run through Ford–Fulkerson. Investment cost is an infrastructure daily cost; it is not netted into operating margin.

## Sensitivity

Each economic scenario resolves the LP from the original data. Capacity scenarios independently replace a single arc capacity with 0%, 90%, or 110% of baseline, then resolve max flow. The workflow records the static-capacity assumption and scenario labels so a one-arc sweep is not mistaken for a simultaneous outage model.
