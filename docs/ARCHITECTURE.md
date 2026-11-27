# Architecture

Capacity-constrained sell scheduling with convex objective-gap bounds and independent cash-path validation.

## Data flow

```mermaid
flowchart TD
    n0["Explicit impact and timing-risk inputs"]
    n1["Strictly convex continuous allocation model"]
    n2["Capped-simplex optimizer"]
    n3["First-order objective-gap bound"]
    n4["Independent cash simulation and study"]
    n0 --> n1
    n1 --> n2
    n2 --> n3
    n3 --> n4
```

## Source map

- [executionlab/model.py](../executionlab/model.py)
- [executionlab/solver.py](../executionlab/solver.py)
- [executionlab/reference.py](../executionlab/reference.py)
- [executionlab/simulation.py](../executionlab/simulation.py)
- [executionlab/study.py](../executionlab/study.py)

## Evidence and boundaries

Analytic, KKT and integer-grid references plus hypothetical simulation checks. Almgren-Chriss-inspired model variant with hypothetical coefficients and no broker execution.

See [setup and recorded results](../README.md), [design choices](DECISIONS.md), and [portfolio notes](PORTFOLIO.md).
