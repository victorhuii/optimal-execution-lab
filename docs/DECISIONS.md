# Design choices

Optimal Execution Lab — implementation rationale and tradeoffs.

| Choice | Why it fits this project | Cost or boundary |
| --- | --- | --- |
| Continuous capped-simplex allocation | Express completion and per-interval capacity in a small convex problem. | Fractional shares are not executable integer lots. |
| First-order gap stopping rule | Report a computed model suboptimality bound instead of accepting an arbitrary final iterate. | Floating-point feasibility and model assumptions limit the certificate. |
| Separate price-and-cash simulation | Check analytic cost moments without inserting those formulas into simulated proceeds. | Hypothetical parameters are not market calibration or measured execution savings. |

## Evidence and scope

Analytic, KKT and integer-grid references plus hypothetical simulation checks. Almgren-Chriss-inspired model variant with hypothetical coefficients and no broker execution.

Ownership: **Original implementation**. Attribution and source notices remain in the [README](../README.md).

See [architecture](ARCHITECTURE.md) and [portfolio notes](PORTFOLIO.md) for implementation details and existing evidence. This documentation update does not add a new benchmark or training run.
