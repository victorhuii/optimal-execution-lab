# Hypothetical execution study

All quantities below are generated under a declared impact/noise model. There is no empirical calibration or realized trading-performance claim.

| Schedule | Expected cost | Cost standard deviation | Gap bound | Iterations |
| --- | ---: | ---: | ---: | ---: |
| constant_lambda_0 | 655.56 | 6841.54 | 2.5411e-13 | 1 |
| constant_lambda_1e-06 | 656.35 | 6723.67 | 4.22781e-06 | 9 |
| constant_lambda_5e-06 | 672.01 | 6310.54 | 6.53158e-06 | 16 |
| constant_lambda_1e-05 | 709.27 | 5896.65 | 4.38352e-06 | 20 |
| constant_lambda_5e-05 | 1111.82 | 4317.57 | 1.16452e-05 | 68 |
| capped_equal_trades | 537.27 | 9628.22 | baseline | — |
| capacity_constrained_optimum | 547.48 | 9496.09 | 1.22799e-05 | 31 |

Costs are currency units relative to initial mid-price proceeds, not the statistical expected-shortfall tail-risk measure. The term here means implementation shortfall. Risk-aversion values differ across constant-model rows, so compare cost/variance tradeoffs rather than treating those rows as the same objective.

## Independent cash simulation

| Schedule | Analytic mean cost | Simulated mean | Simulation mean 95% interval |
| --- | ---: | ---: | --- |
| constant_lambda_0 | 655.56 | 673.81 | [578.70, 768.92] |
| constant_lambda_1e-06 | 656.35 | 674.50 | [581.03, 767.97] |
| constant_lambda_5e-06 | 672.01 | 689.78 | [602.07, 777.50] |
| constant_lambda_1e-05 | 709.27 | 726.58 | [644.63, 808.53] |
| constant_lambda_5e-05 | 1111.82 | 1126.23 | [1066.29, 1186.17] |
| capped_equal_trades | 537.27 | 562.78 | [428.95, 696.60] |
| capacity_constrained_optimum | 547.48 | 570.72 | [438.72, 702.71] |

## Limits

- All input parameters and paths are hypothetical; no market calibration, backtest or real execution occurred.
- Single-asset, static continuous-share sell schedules; no lots, queue fills, stochastic liquidity, funding, alpha, cross-impact or trading fees beyond declared half-spread.
- Linear temporary/permanent impact and independent arithmetic price increments are modeling assumptions.
- Midpoint permanent impact is an explicitly declared model convention, not an exact reproduction of every source-paper discretization.
- First-order objective-gap bounds hold for the computed convex model up to floating-point feasibility/numerical error; no interval-arithmetic certification is claimed.
- A computed model optimum does not establish better execution in a real market.

Full schedules, input vectors, environment, source hash and solver bounds are in `evaluation.json`.
