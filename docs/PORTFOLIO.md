# Optimal Execution Lab

**Repository:** https://github.com/victorhuii/optimal-execution-lab  
**Role:** Original numerical model, constrained optimizer, optimality-gap diagnostics and independent validation.  
**Stack:** Python, NumPy, GitHub Actions. CLI first; no paid services or hardware.

## Website description

A numerical execution-scheduling lab that makes the tradeoff between trading impact and inventory risk explicit. It solves a continuous-share, capacity-constrained liquidation problem, reports a convex objective-gap bound, and checks schedules against independent analytic, active-set and discrete-grid references. Simulated cash proceeds validate the declared model rather than claiming real-world trading savings.

![Hypothetical inventory schedules and model frontier](assets/execution-study.png)

[SVG for your website](assets/execution-study.svg). This is a generated model study, not a market-performance chart or product screenshot.

## What I built

- Variable-duration, impact, volatility and capacity inputs with explicit share/currency/time units and interval-start trade/noise timing.
- A capped-simplex projected-gradient optimizer with acceleration/restart and an explicit first-order upper bound on model suboptimality.
- Separate closed-form/tridiagonal inventory references, an enumerated KKT active-set solver for small constrained tests, and exact small integer-grid dynamic programming/exhaustive references.
- Independent price/cash path simulation, checking mean/variance without substituting analytic expected costs for simulated execution proceeds.
- Twelve automated numerical, invalid-input and complete CLI workflow tests; reproducible JSON/Markdown results and a custom-model example.

## Measured numerical study

Seven prespecified schedules were evaluated under explicitly hypothetical inputs: five risk-aversion values in a constant market plus a feasible equal-trade baseline and an optimized variable-liquidity scenario. The order is 10,000 shares over one hour in 60 intervals. Every optimized schedule converged within 68 iterations, with an absolute computed first-order objective-gap bound below 0.000013 currency units.

Increasing risk aversion moved sales earlier: expected model cost rose from 655.56 to 1,111.82 currency units while implementation-shortfall standard deviation fell from 6,841.54 to 4,317.57. These rows solve different risk objectives; this is a model tradeoff, not outperformance. In the constrained case, the optimizer accepted slightly higher expected cost for lower inventory risk while respecting the available interval capacities.

Each schedule was checked with 20,000 simulated cash paths using common random numbers. The analytic mean costs fell within the recorded simulation-mean 95% intervals for this demonstration. These intervals describe Monte Carlo sampling error under fixed model parameters, not empirical execution uncertainty.

## Resume bullets

- Implemented a capacity-constrained execution optimizer with capped-simplex projection and explicit first-order model suboptimality bounds, supporting variable impact, volatility and interval durations.
- Validated the optimizer against analytic/tridiagonal, KKT active-set and integer-grid references; independently checked cost moments with 20,000 simulated cash paths per declared schedule.

## Demo

```sh
python -m executionlab demo --output runtime/demo
python -m executionlab solve --model examples/model.json --risk-aversion .00001 --output runtime/custom
```

The output contains every trade, residual inventory, input vector, cost component, variance, convergence bound and environment identity. A failure to converge produces an error rather than a silently accepted last iterate.

## Attribution and limits

Original MIT-licensed implementation inspired by [Almgren and Chriss's 2000 research manuscript](https://smallake.kr/wp-content/uploads/2016/03/optliq.pdf). Convex first-order reasoning follows standard principles described by [Boyd and Vandenberghe](https://web.stanford.edu/~boyd/cvxbook/bv_cvxbook.pdf). The explicit midpoint permanent-impact convention is a documented model variant, not a claim of exact source-paper reproduction.

All model inputs are hypothetical. No market calibration, live orders, learned alpha, queue fill model, stochastic liquidity, integer-lot optimization, nonlinear impact or guaranteed savings are included. The computed bound is subject to floating-point feasibility/numerical error. Read [method and units](METHOD.md), [full results](RESULTS.md), [raw model evidence](evaluation.json), and [scope](../PROJECT_SCOPE.md).
