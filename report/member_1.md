::: {align="center"}
# PROJECT 19

## Data Network Optimization

**Member 1 --- Network Modeling, Data Preparation & Validation**

*Individual Technical Report*

------------------------------------------------------------------------

**ENSAM Casablanca · IAGI · 2026--2027**
:::

## 1. Executive Summary

This report presents the work completed for **Member 1** of Project 19,
*Data Network Optimization*. The project models a data-transport network
as a directed, capacitated graph and prepares a reliable foundation for
the flow algorithms and economic analysis developed by the other team
members.

My contribution focuses on the network layer: loading and organizing the
input data, constructing the graph, exposing useful network information,
and checking that the model satisfies the expected structural and flow
constraints.

The professor's brief describes a network containing **30 nodes and 113
directed arcs**. Each arc has a transmission capacity, expressed in
Go/h, and a unit transportation cost, expressed in €/Go. The network is
analyzed from source **S** to sink **T**.

> **Scope note:** This is the individual report for Member 1. It
> documents network preparation and validation; it does not claim
> ownership of the maximum-flow, minimum-cut, or economic-optimization
> algorithms assigned to other team members.

## 2. Project Context

### 2.1 Problem statement

The project represents a data-delivery chain. Raw data enters the
network, passes through processing nodes, and is delivered to final
consumer services. Every directed connection has a limited capacity and
an associated transportation cost.

The overall project aims to determine:

-   The maximum throughput that the network can carry from source `S` to
    sink `T`.
-   The bottlenecks that limit this throughput.
-   Whether a proposed flow respects capacity and conservation
    constraints.
-   The economic performance of the resulting network operation.

### 2.2 Network representation

The network is modeled as a directed graph:

\[ G = (V, E) \]

where:

-   \(V\) is the set of network nodes.
-   \(E\) is the set of directed connections (arcs).
-   (c(u,v)) is the capacity of the arc from (u) to (v).
-   (k(u,v)) is the unit transportation cost of that arc.
-   \(S\) is the source and (T) is the sink.

The graph uses **NetworkX `DiGraph`**. Each edge stores its `capacity`
and `cost` attributes.

  Element        Meaning                                      Unit
  -------------- -------------------------------------------- ------
  Node           A source, processing point, or destination   ---
  Directed arc   A one-way connection between two nodes       ---
  Capacity       Maximum flow allowed on an arc               Go/h
  Unit cost      Transportation cost per unit of data         €/Go
  Flow           Quantity transported through an arc          Go/h

## 3. My Responsibilities --- Member 1

My assigned work is the network foundation used by the rest of the
project.

  -----------------------------------------------------------------------
  Area                                Responsibility
  ----------------------------------- -----------------------------------
  Data preparation                    Load and organize the network input
                                      data

  Graph construction                  Build a directed NetworkX graph

  Network information                 Provide access to nodes, arcs,
                                      capacities, and costs

  Structural validation               Check the consistency of the
                                      network model

  Flow validation                     Check whether a calculated flow is
                                      feasible

  Integration                         Provide reusable interfaces for the
                                      other team members
  -----------------------------------------------------------------------

The implementation is organized under the project's `src/` package. The
visible project structure includes the following network-related
modules:

``` text
src/
├── data_loader.py
├── network_data.py
├── network.py
├── validation.py
└── flow/
    └── flow_validation.py
```

The exact responsibilities of each module are described below at the
level of the network component.

## 4. Implementation

### 4.1 Data loading

The data-loading layer reads the network information from the project's
data files and makes it available to the rest of the application.

The input data describes each directed arc through its:

-   Source node.
-   Target node.
-   Capacity.
-   Transportation cost.

The project also uses a parameter file for shared model parameters.

Keeping data loading separate from graph construction improves
organization: the network logic does not need to duplicate file-reading
operations, and other modules can reuse the same input functions.

The shared loading interface documented in the project README is:

``` python
from src.data_loader import load_edges, load_parameters, load_graph

edges = load_edges()
params = load_parameters()
graph = load_graph()
```

### 4.2 Network construction

The network is represented using a directed graph. Direction matters
because a connection from node `A` to node `B` does not automatically
imply a connection from `B` to `A`.

Each edge stores two important attributes:

``` python
capacity
cost
```

This representation allows graph algorithms to access capacity and cost
information directly from the network.

A simplified conceptual example is:

``` python
import networkx as nx

G = nx.DiGraph()

G.add_edge(
    "S",
    "A",
    capacity=100,
    cost=5
)
```

*The example above illustrates the graph representation; it is not a
replacement for the project's complete dataset.*

### 4.3 Network validation

Before the network can be used by the flow algorithms, its structure and
attributes must be checked.

Structural validation is intended to detect invalid or incomplete
network data, such as:

-   Missing source or target information.
-   Invalid capacity or cost values.
-   Missing required graph attributes.
-   An incorrectly constructed graph.
-   Missing required source or sink nodes.

This step is important because a flow algorithm can produce misleading
results if the underlying graph is malformed.

### 4.4 Flow feasibility validation

Structural validation and flow validation are related but different
tasks.

Structural validation checks whether the **network model** is correctly
prepared. Flow validation checks whether a **specific flow solution**
respects the mathematical constraints.

For a flow (f(u,v)), the principal constraints are:

**Capacity constraint**

\[ 0 `\leq `{=tex}f(u,v) `\leq `{=tex}c(u,v) \]

The flow on an arc cannot be negative or exceed its capacity.

**Flow conservation**

For every intermediate node (v), excluding source and sink:

\[ `\sum`{=tex}*{u} f(u,v) = `\sum`{=tex}*{w} f(v,w) \]

The total incoming flow must equal the total outgoing flow.

**Source and sink balance**

The source sends the flow into the network, while the sink receives it.
For a feasible source-to-sink flow, the total amount leaving the source
equals the total amount entering the sink, subject to the model's
source/sink convention.

The validation output is designed to make the result understandable by
reporting whether the relevant constraints pass.

## 5. Validation and Testing

Testing is essential to ensure that the network layer can be trusted by
the other project modules.

The project includes a validation script and a test suite. The README
documents the following commands:

``` bash
python validate_data.py
python -m pytest
```

The validation script is designed to run using the Python standard
library. The test suite checks the project behavior through automated
tests.

### 5.1 Validation criteria

  -----------------------------------------------------------------------
  Check                               Expected condition
  ----------------------------------- -----------------------------------
  Node data                           Required nodes are present

  Arc data                            Each connection has valid endpoints

  Capacity                            Capacity is valid and non-negative

  Cost                                Cost is valid and non-negative
                                      where required by the model

  Graph direction                     Connections preserve their
                                      source-to-target direction

  Edge attributes                     Capacity and cost are available

  Flow capacity                       No arc carries more than its
                                      capacity

  Flow conservation                   Intermediate nodes conserve flow
  -----------------------------------------------------------------------

### 5.2 Interpreting validation results

A successful structural validation indicates that the network data is
suitable for the next processing stage. A successful flow validation
indicates that the particular flow being checked satisfies the tested
feasibility constraints.

These results should not be confused with proof that the flow is maximum
or economically optimal. Those questions require the corresponding
optimization algorithms and analysis.

## 6. Integration with the Team

Member 1's work provides the common network representation used by the
other work packages.

The project README proposes the following shared interfaces:

``` python
max_flow(graph, source, sink)
```

Expected return:

``` python
(value, flows)
```

And:

``` python
solve_economic(edges, params)
```

Expected return: a dictionary containing the solution status, flow
value, per-arc flows, revenue, cost, and margin.

These are **proposed integration interfaces**, not additional
requirements imposed by the professor. Any changes should be agreed upon
by the team before integration.

### 6.1 Responsibilities across the six-member team

  Member   Main responsibility
  -------- --------------------------------------------
  1        Network modeling and validation
  2        Ford--Fulkerson maximum-flow algorithm
  3        Edmonds--Karp, minimum cut, and comparison
  4        Economic model
  5        Network reinforcement scenarios
  6        Sensitivity analysis and recommendations

The separation of responsibilities makes it possible to develop and test
each component independently while sharing a consistent network model.

## 7. Design Decisions

The following decisions support a clear and maintainable project
structure.

### 7.1 Separation of concerns

Data loading, graph construction, validation, and optimization are kept
in separate modules. This makes the code easier to understand, test, and
maintain.

### 7.2 Reusable functions

Common data-loading and graph-building operations are exposed through
reusable functions rather than repeated in each algorithm.

### 7.3 Explicit edge attributes

The graph uses the attribute names `capacity` and `cost`. Consistent
naming reduces integration errors between team members.

### 7.4 Independent testing

The network layer can be validated without depending on the final
economic model. This helps identify data or graph problems early.

## 8. Limitations and Assumptions

The following points should remain explicit when interpreting the
project results:

1.  **Time horizon:** The use of a 24-hour operating day is a modeling
    assumption.
2.  **Data unit:** One unit of flow is interpreted as one Go.
3.  **Capacity unit:** Arc capacities are expressed in Go/h.
4.  **Cost unit:** Arc costs are expressed in €/Go.
5.  **Input data:** The original capacities should not be overwritten
    when testing reinforcement scenarios.
6.  **Validation scope:** Passing data or flow validation does not prove
    maximum throughput or maximum profitability.
7.  **Economic interpretation:** Daily margin calculations depend on the
    agreed operating-day assumption and the economic parameters.

These assumptions should be confirmed by the team before the final
interpretation of results.

## 9. Conclusion

My contribution as Member 1 establishes the network foundation for
Project 19. The work covers the preparation of network data, directed
graph representation, access to capacity and cost attributes, and
validation of the network and calculated flows.

This foundation is essential to the work of the other team members:
maximum-flow algorithms need a correctly constructed graph, minimum-cut
analysis needs reliable capacities, and economic analysis needs
consistent flow and cost data.

The main objective of this contribution is therefore **reliability,
consistency, and reusability**. By providing a well-organized network
layer, the project can move from raw network data to optimization and
economic interpretation in a structured way.

------------------------------------------------------------------------

## Appendix A --- Useful Commands

Run these commands from the project root.

**Create a virtual environment**

``` bash
python -m venv .venv
```

**Activate on Windows PowerShell**

``` powershell
.venv\Scripts\Activate.ps1
```

**Activate on Linux/macOS**

``` bash
source .venv/bin/activate
```

**Install dependencies**

``` bash
python -m pip install -r requirements.txt
```

**Run data validation**

``` bash
python validate_data.py
```

**Run automated tests**

``` bash
python -m pytest
```

## Appendix B --- References

1.  **Project 19 brief**, *Chaîne de données : flot maximal et coupe
    minimale*, Mini-Projets RO --- IAGI 2026--2027, especially the
    project description and network dataset.
2.  **Project repository README**, setup instructions, data description,
    shared interfaces, and team work packages.
3.  **NetworkX documentation**, directed graph data structures and edge
    attributes: https://networkx.org/documentation/stable/

------------------------------------------------------------------------

::: {align="center"}
*Project 19 · Individual Technical Report · Member 1*

**ENSAM Casablanca --- IAGI --- 2026--2027**
:::
