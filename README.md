# Optimal Execution Lab

<!-- project-navigation:start -->
[Architecture](docs/ARCHITECTURE.md) · [Design choices](docs/DECISIONS.md) · [Portfolio](docs/PORTFOLIO.md) · [Demo and deployment](docs/DEPLOYMENT.md) · [Recorded demo](https://optimal-execution-lab.pages.dev)
<!-- project-navigation:end -->

A small numerical lab for scheduling a hypothetical single-asset sale under impact costs, inventory timing risk and per-interval liquidity limits. It solves a convex allocation problem, reports an objective-gap bound, and checks the result against separate numerical references and simulated cash proceeds.

Original implementation inspired by Almgren–Chriss. All demonstration parameters are hypothetical. This is not a calibrated trading algorithm or evidence of execution savings.

## Run

Python 3.12+, NumPy, no API keys or paid services.

```sh
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m executionlab demo --output runtime/demo
```

The demo publishes all five declared risk-aversion schedules plus a capacity-constrained scenario and a feasible equal-trade baseline. Every schedule includes analytic cost/variance and an independent cash-path simulation with 20,000 paths.

To solve your own hypothetical model:

```sh
python -m executionlab solve --model examples/model.json --risk-aversion .00001 --output runtime/custom
```

See [model units and timing](docs/METHOD.md). Input vectors contain interval durations, temporary impact, volatility and share capacities; trades are a continuous relaxation. The solver rejects infeasible inputs and reports failure if it cannot establish the requested gap within its iteration limit.

## Numerical evidence

Twelve tests cover capped-simplex projection against enumerated active sets; the constrained optimizer against an independent KKT active-set solver; constant cases against closed-form and tridiagonal inventory solutions; small integer schedules against dynamic programming/exhaustive enumeration; and simulated cash mean/variance against analytic formulas. They also check zero residual inventory risk after immediate liquidation, permanent-impact invariance, malformed models and complete CLI workflows.

The gap bound comes from convex first-order support: `f(x) − f(optimum) <= gradient(f,x) · (x − s)`, where `s` minimizes that linear function over the feasible capped simplex. This is a floating-point numerical bound for the declared model, not a guarantee about real-market execution.

## Recorded hypothetical study

Seven declared schedules include capacity constraints and 20,000 simulated cash paths each. All optimized schedules met the requested numerical gap bound within 68 iterations. These are model calculations, not market-calibrated savings. [Full results](docs/RESULTS.md) and [portfolio material](docs/PORTFOLIO.md).

![Hypothetical cost–risk tradeoff](docs/assets/execution-study.png)

## Attribution

The model is inspired by [Almgren and Chriss (2000), Optimal Execution of Portfolio Transactions](https://smallake.kr/wp-content/uploads/2016/03/optliq.pdf) (research manuscript, hosted mirror). Convex optimization principles are described in [Boyd and Vandenberghe, Convex Optimization](https://web.stanford.edu/~boyd/cvxbook/bv_cvxbook.pdf). No upstream implementation was copied. Original code is MIT licensed.

This implementation explicitly uses midpoint permanent impact within each trade, with interval-start sales followed by price noise. Those conventions are documented rather than presented as an exact reproduction of every source-paper discretization. There is no broker, empirical calibration, learned alpha, order-book fill model or live order execution.
