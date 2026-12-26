# Member 4 — Economic Optimization Model

**Project:** Network Flow Optimization — Project 19  
**Work Package:** Economic Optimization  
**Implementation:** Python, NumPy, Pandas, SciPy  
**Optimization Solver:** HiGHS (via `scipy.optimize.linprog`)

---

## 1. Introduction and Objectives

The objective of this work package is to determine the most economically advantageous distribution of data through the network.

Unlike a traditional maximum-flow problem, which seeks to maximize the total quantity of data transported from the source to the destination, economic optimization considers both revenue and transportation costs.

The company earns revenue from the data successfully delivered to the destination node $T$. However, every connection used throughout the network generates a transportation cost.

Consequently, maximizing the quantity of transported data does not necessarily maximize the company's economic margin.

The objective of this work package is therefore to determine the flow distribution that maximizes the company's net economic margin while satisfying:

- Flow conservation at every intermediate node.
- Individual arc capacity limitations.
- The contractual minimum delivery requirement.

The mathematical model is implemented as a Linear Programming (LP) problem and solved using SciPy's HiGHS optimization solver.

## 2. Network Description and Dataset

The network is represented by a directed graph:

$$
G=(S,A)
$$

where:

- $S$ represents the set of network nodes(sommets).
- $A$ represents the set of directed arcs(arrets) connecting them.

The supplied dataset contains 30 nodes and 113 directed arcs.

The network is organized into five layers:

| Network layer | Number of arcs |
|---|---:|
| $S \rightarrow D$ | 5 |
| $D \rightarrow K$ | 32 |
| $K \rightarrow V$ | 65 |
| $V \rightarrow T$ | 11 |
| **Total** | **113** |

The 30 nodes consist of:

- One source node: $S$.
- Five D-level nodes.
- Twelve K-level nodes.
- Eleven V-level nodes.
- One destination node: $T$.

Therefore, the network contains 28 intermediate nodes.

### 2.1 Input parameters

The economic parameters are loaded from `parameters.json`.

| Parameter | Value | Unit |
|---|---:|---|
| Selling price | 25 | EUR/Go |
| Minimum delivery | 225 | Go/h |
| Capacity extension cost | 40 | EUR per added Go/h per day |
| Reinforcement budget | 8,000 | EUR/day |
| Number of arcs to reinforce | 2 | Arcs |
| Selling price variation | 10% | — |
| Transportation cost increase | 10% | — |
| Operating hours | 24 | Hours/day |

The 24-hour operating period is an explicit assumption in the supplied configuration and is used only when extrapolating hourly results into daily results.

The `network.csv` dataset provides the following information for each arc:

| Attribute | Description |
|---|---|
| Source | Starting node of the arc |
| Target | Destination node of the arc |
| Capacity | Maximum flow through the arc, in Go/h |
| Cost | Transportation cost per Go, in EUR/Go |

Each directed arc corresponds to one decision variable.

## 3. Mathematical Formulation

### 3.1 Decision variables

For every directed arc $(i,j)\in A$, we define:

$$
x_{ij}\geq 0
$$

where $x_{ij}$ represents the quantity of data transported from node $i$ to node $j$, measured in Go/h.

Since the network contains 113 arcs, the optimization problem contains 113 decision variables.

The complete decision vector is:

$$
\mathbf{x}=
\begin{bmatrix}
x_0 & x_1 & \cdots & x_{112}
\end{bmatrix}^{T}
$$

The ordering of the variables follows the original row ordering of `network.csv`.

### 3.2 Revenue function

Revenue is generated only when data reaches the destination node $T$.

Let $p$ represent the selling price per delivered Go.

The total delivered flow is:

$$
F=\sum_{(i,T)\in A}x_{iT}
$$

The revenue function is therefore:

$$
\boxed{R=p\sum_{(i,T)\in A}x_{iT}}
$$

Using the configured selling price:

$$
p=25\text{ EUR/Go}
$$

we obtain:

$$
R=25\sum_{(i,T)\in A}x_{iT}
$$

### 3.3 Transportation cost function

Every arc used to transport data generates a cost.

Let $c_{ij}$ represent the transportation cost per Go on arc $(i,j)$.

The total transportation cost is:

$$
\boxed{C=\sum_{(i,j)\in A}c_{ij}x_{ij}}
$$

Unlike revenue, transportation costs are incurred throughout the entire network, including arcs that do not directly enter the destination node.

### 3.4 Objective function

The company's economic margin is defined as:

$$
Z=R-C
$$

The objective is to maximize this margin:

$$
\boxed{\max Z=R-C}
$$

Substituting the revenue and transportation cost expressions:

$$
\max Z=
25\sum_{(i,T)\in A}x_{iT}
-
\sum_{(i,j)\in A}c_{ij}x_{ij}
$$

However, SciPy's `linprog` function performs minimization rather than maximization.

We therefore minimize the negative of the economic margin:

$$
\boxed{\min(-Z)=C-R}
$$

The resulting objective coefficient for each arc is:

$$
c_j^{LP}=
\begin{cases}
c_j-p & \text{if the arc enters }T\\
c_j & \text{otherwise}
\end{cases}
$$

This formulation accounts for transportation costs on every arc while subtracting the selling price only on arcs delivering data to the destination.

## 4. Constraints

### 4.1 Flow conservation — Kirchhoff's law

At every intermediate node, the total incoming flow must equal the total outgoing flow.

For an intermediate node $v$:

$$
\sum_{(i,v)\in A}x_{iv}
=
\sum_{(v,j)\in A}x_{vj}
$$

Rearranging:

$$
\boxed{
\sum_{(i,v)\in A}x_{iv}
-
\sum_{(v,j)\in A}x_{vj}=0
}
$$

This condition ensures that data cannot spontaneously appear or disappear at intermediate nodes.

The source $S$ and destination $T$ are excluded from these intermediate-node conservation equations.

#### Matrix representation

The conservation equations are represented using:

$$
A_{eq}\mathbf{x}=\mathbf{b}_{eq}
$$

The coefficient matrix is constructed using the following sign convention:

- $+1$: The arc enters the intermediate node.
- $-1$: The arc leaves the intermediate node.
- $0$: The arc is unrelated to the intermediate node.

Since the network contains 28 intermediate nodes and 113 arcs:

$$
\boxed{A_{eq}\in\mathbb{R}^{28\times113}}
$$

The right-hand-side vector contains 28 zeros:

$$
\mathbf{b}_{eq}=\mathbf{0}_{28}
$$

#### Example: D01

The node D01 receives data from $S$ and distributes it through six outgoing arcs:

$$
S\rightarrow D01
$$

$$
D01\rightarrow
\{K01,K02,K04,K06,K08,K09\}
$$

Its conservation equation is:

$$
\begin{aligned}
x_{S,D01}
&-x_{D01,K01}
-x_{D01,K02}\\
&-x_{D01,K04}
-x_{D01,K06}\\
&-x_{D01,K08}
-x_{D01,K09}=0
\end{aligned}
$$

The same construction is automatically repeated for all 28 intermediate nodes.

### 4.2 Contractual minimum delivery

The company requires a minimum delivery of:

$$
F\geq225\text{ Go/h}
$$

There are eleven arcs entering the destination node $T$.

Therefore, the contractual requirement must apply to their combined flow rather than individually to each arc.

$$
\sum_{i=1}^{11}x_{V_i,T}\geq225
$$

SciPy expects inequality constraints in the form:

$$
A_{ub}\mathbf{x}\leq\mathbf{b}_{ub}
$$

Multiplying the contractual inequality by $-1$:

$$
\boxed{
-\sum_{i=1}^{11}x_{V_i,T}\leq-225
}
$$

Consequently:

$$
A_{ub}\in\mathbb{R}^{1\times113}
$$

The coefficient matrix contains:

- Eleven coefficients equal to $-1$, corresponding to arcs entering $T$.
- 102 coefficients equal to zero.

The right-hand-side vector is:

$$
\boxed{\mathbf{b}_{ub}=[-225]}
$$

This creates one aggregate contractual constraint.

### 4.3 Arc capacity constraints

Every arc has an individual maximum capacity.

For each arc $j$:

$$
\boxed{0\leq x_j\leq u_j}
$$

where $u_j$ is the capacity specified in `network.csv`.

These restrictions are implemented directly through SciPy's `bounds` argument.

Unlike the conservation and contractual constraints, capacity restrictions are not represented through additional matrix rows.

## 5. Python Implementation

The implementation was first developed and tested in a Jupyter notebook (`notebooks/member_4.ipynb`) before being organized into the reusable module:

`src/economic_model.py`

The main libraries used are:

| Library | Purpose |
|---|---|
| NumPy | Numerical arrays and matrix construction |
| Pandas | Reading and processing network.csv |
| JSON | Loading economic parameters |
| SciPy | Linear programming optimization |
| HiGHS | Optimization solver |

### 5.1 Automatic matrix construction

The conservation matrix is generated programmatically rather than manually writing 28 equations.

For each intermediate node, the implementation examines all 113 arcs and assigns the appropriate coefficient according to whether an arc enters or leaves that node.

The objective vector is constructed similarly, assigning the transportation cost to every arc and subtracting the selling price for arcs entering the destination.

The contractual matrix identifies all arcs whose target is $T$ and assigns a coefficient of $-1$.

Capacity bounds are extracted directly from the capacity column of the dataset.

This approach makes the implementation reusable for networks with different numbers of nodes and arcs, provided they follow the same data schema and network assumptions.

### 5.2 Optimization using SciPy

The resulting LP is solved using:

```python
from scipy.optimize import linprog

result = linprog(
    c=c,
    A_ub=A_ub,
    b_ub=b_ub,
    A_eq=A_eq,
    b_eq=b_eq,
    bounds=bounds,
    method="highs"
)
```

The solver returns an optimal decision vector, the minimized objective value, and information about constraint residuals and feasibility.

Since the objective passed to SciPy is the negative economic margin:

$$
\boxed{\text{Economic margin}=-\text{result.fun}}
$$

The optimal arc flows are extracted from `result.x`.

The implementation also exports the original arc information alongside the optimized flow into:

`results/optimal_flows.csv`

## 6. Numerical Results

The optimization was successfully executed on the complete network containing 113 arcs.

The solver returned:

| Solver information | Result |
|---|---|
| Success | True |
| Solver status | Optimal |
| Solver objective value | 935 EUR/h |
| Number of decision variables | 113 |
| Number of equality constraints | 28 |
| Number of inequality constraints | 1 |

The optimal delivered flow is:

$$
\boxed{F^*=225\text{ Go/h}}
$$

### 6.1 Financial results

Using the optimal delivered flow and the configured selling price:

$$
R=25\times225
$$

$$
\boxed{R=5625\text{ EUR/h}}
$$

The transportation cost calculated from all 113 optimized arc flows is:

$$
\boxed{C=6560\text{ EUR/h}}
$$

The resulting economic margin is:

$$
Z=R-C
$$

$$
Z=5625-6560
$$

$$
\boxed{Z^*=-935\text{ EUR/h}}
$$

The negative margin indicates that the transportation costs exceed the revenue generated by the delivered data.

The solver therefore identifies a mathematically optimal but economically loss-making solution under the current contractual and financial parameters.

### 6.2 Daily financial extrapolation

Assuming continuous operation for 24 hours per day:

$$
R_{\text{day}}=5625\times24
$$

$$
R_{\text{day}}=135000\text{ EUR/day}
$$

Similarly:

$$
C_{\text{day}}=6560\times24
$$

$$
C_{\text{day}}=157440\text{ EUR/day}
$$

Therefore:

$$
\boxed{Z_{\text{day}}=-22440\text{ EUR/day}}
$$

This daily result is conditional on the continuous-operation assumption defined in the configuration. It should not be interpreted as a confirmed operating schedule.

### 6.3 Break-even selling price

For the obtained optimal routing, the break-even selling price is calculated by dividing transportation cost by delivered flow:

$$
p_{\text{break-even}}=\frac{C}{F}
$$

$$
p_{\text{break-even}}=\frac{6560}{225}
$$

$$
\boxed{p_{\text{break-even}}\approx29.16\text{ EUR/Go}}
$$

This is the break-even price for the current routing, not necessarily the minimum selling price required after re-optimizing the network.

An increase in selling price changes the objective coefficients and may lead to a different optimal distribution of data.

## 7. Solution Validation

A successful solver termination alone is insufficient to establish that the implemented model is correct.

The returned solution was independently checked against all the mathematical constraints.

### 7.1 Conservation verification

The equality residuals were evaluated:

$$
A_{eq}\mathbf{x}-\mathbf{b}_{eq}
$$

The resulting residuals were numerically zero for all 28 intermediate nodes.

Therefore, flow conservation is respected throughout the network.

### 7.2 Contractual verification

The aggregate destination flow was checked against the minimum contractual delivery:

$$
225\geq225
$$

The contractual requirement is satisfied exactly.

### 7.3 Capacity verification

Every optimized arc flow was checked against its individual capacity:

$$
0\leq x_j\leq u_j
$$

All 113 arc capacity constraints were satisfied.

### 7.4 Objective verification

The independently calculated economic margin was compared with the objective returned by SciPy:

$$
\text{result.fun}=935
$$

$$
-\text{result.fun}=-935
$$

This matches the independently calculated margin.

All four validation checks returned `True`.

## 8. Relationship with Maximum-Flow Optimization

The economic optimization model differs fundamentally from the maximum-flow algorithms implemented by other team members.

The maximum-flow problem seeks:

$$
\boxed{\max F}
$$

Its purpose is to determine the largest quantity of data that can technically travel from $S$ to $T$, considering network capacities.

The economic optimization problem instead seeks:

$$
\boxed{\max(R-C)}
$$

Its purpose is to determine the most financially advantageous distribution of data.

These two objectives can produce different solutions.

Increasing the transported quantity can increase revenue, but it also increases transportation costs. Consequently, the technically maximum flow is not necessarily the economically optimal flow.

The results of the maximum-flow algorithms provide an important benchmark for evaluating the economic solution.

In particular, they allow the team to compare the maximum technically achievable throughput with the quantity that should actually be transported under the current economic conditions.

The negative margin obtained in this work package demonstrates why maximizing throughput alone is insufficient for making business decisions.

## 9. Limitations and Further Integration

The current economic model represents the baseline optimization problem without infrastructure reinforcement.

Several additional analyses are required to complete the overall project.

**Infrastructure reinforcement:** The reinforcement budget of 8,000 EUR/day, the extension cost of 40 EUR per added Go/h per day, and the limit of two reinforced arcs must be considered in the reinforcement work package.

**Sensitivity analysis:** Changes in selling price and transportation costs should be examined to understand how the optimal solution responds to changing economic conditions.

**Maximum-flow comparison:** The economic solution should be compared with the technical maximum-flow results provided by the other team members.

These analyses will help determine whether infrastructure investment, changes in selling prices, or transportation cost reductions could improve the company's financial performance.

The current baseline model should remain separate from these additional analyses so that the original economic results can be reproduced and used as a reference.

## 10. Conclusion

The economic optimization work package successfully translated the network's financial and operational requirements into a Linear Programming model.

The implementation automatically constructs the objective vector, flow conservation matrix, contractual constraint and individual capacity bounds from the supplied network dataset.

The resulting model was successfully solved using SciPy's HiGHS solver.

The baseline solution delivers exactly 225 Go/h, generating 5,625 EUR/h in revenue against 6,560 EUR/h in transportation costs.

This produces an optimal economic margin of:

$$
\boxed{-935\text{ EUR/h}}
$$

Although the solution is mathematically optimal and satisfies every modeled constraint, it reveals that the current transportation and selling-price structure is economically unfavorable.

This finding is particularly important because it demonstrates that maximizing network throughput and maximizing economic profitability are fundamentally different objectives.

The economic model therefore provides the team with a financial perspective that complements the technical maximum-flow algorithms and supports more informed decisions regarding pricing, transportation costs and infrastructure investment.

---

**Deliverable:** `src/economic_model.py`  
**Generated results:** `results/optimal_flows.csv`  
**Input files:** `data/network.csv`, `data/parameters.json`  
**Optimization method:** Linear Programming using SciPy HiGHS  
**Baseline result:** −935 EUR/h