# Model, units and optimization

This is a single-asset sell-only continuous-share model. Initial inventory Q is liquidated in N intervals with duration dt_i. Trade n_i occurs at the **start** of interval i; remaining inventory x_i = Q − sum(n_j, j<=i) is exposed to the subsequent price increment. Completion requires sum(n)=Q, and each trade must satisfy 0<=n_i<=capacity_i.

## Price and cash timing

Immediately before the trade, the impacted mid-price is P_i. The execution price is:

`P_i − gamma*n_i/2 − half_spread − eta_i*n_i/dt_i`.

After selling, the mid-price is reduced by `gamma*n_i`, then receives an independent normal increment with standard deviation `sigma_i*sqrt(dt_i)`. Midpoint permanent impact is the declared convention for this implementation. Cash is accumulated at each actual model fill, not inferred by subtracting an analytic cost.

Implementation shortfall is `Q*initial_mid − total_cash`. The arithmetic price process can theoretically become negative; it is a tractable hypothetical model, not an empirically established price law. Simulations record terminal nonpositive-price path counts, not a guarantee of positive prices throughout each path.

| Parameter | Units |
| --- | --- |
| Q, n, capacity | shares |
| P, half_spread | currency/share |
| dt | seconds |
| sigma | currency/share/sqrt(second) |
| eta | currency*second/share² |
| gamma | currency/share² |
| lambda | inverse currency |

## Analytic objective

Expected shortfall **cost** (implementation shortfall, not the tail-risk ES measure) is:

`half_spread*Q + gamma*Q²/2 + sum(eta_i*n_i²/dt_i)`.

The midpoint convention makes permanent cost independent of the completed trade schedule. Conditional variance is `sum(sigma_i²*dt_i*x_i²)`. The final inventory is zero, so the last noise increment affects no remaining sale proceeds. A sale of the whole position at the first instant has no timing-risk variance, although its impact cost can be large.

Minimize expected cost plus `lambda*variance`. All temporary-impact coefficients are positive; the resulting quadratic is strictly convex on the continuous feasible set. Let R be the strictly upper-triangular matrix of ones, so residual inventory is Rn. The variable objective matrix is `diag(eta/dt) + lambda*R' diag(sigma²*dt) R`.

## Solver and bound

The implementation normalizes trades by Q, scales by the largest Hessian eigenvalue, and applies accelerated projected-gradient steps with an objective-increase restart. Projection onto a capped simplex uses a scalar threshold found by bisection. It is not an integer-lot or mixed-integer optimizer.

For convex f and any feasible x, `f(optimum) >= f(x) + min_s gradient(f,x)·(s−x)`. A greedy capacity-fill oracle minimizes that linear expression. The resulting nonnegative gap bounds the computed model's suboptimality, up to floating-point error. Constants are included in the reported lower bound but excluded from the relative stopping scale. Completion/capacity checks use relative numerical tolerances; this is not interval-arithmetic proof certification.

A solver run raises an error if it cannot meet the specified gap target. It does not silently publish its last iterate as a converged optimum. Sparse/liquidity constraints can be binding. Rounding fractional shares after optimization can break feasibility or the certificate; no rounded schedule is represented as equivalent.

## Independent checks

Constant-coefficient, unconstrained cases have a discrete hyperbolic inventory solution and a separate tridiagonal first-order system. Small constrained problems are checked by enumerating active sets and solving their KKT systems. Tiny integer problems use backward dynamic programming and exhaustive enumeration, illustrating that the continuous optimum is a lower bound for a feasible integer grid rather than an executable lot schedule.

Cash simulation generates model fills/price paths directly, then compares its mean and variance to the analytic formulas. Mean confidence intervals describe Monte Carlo sampling error under fixed hypothetical parameters. They contain no parameter-estimation uncertainty or evidence of real trading performance. Common random numbers are used across the demonstration schedules; no unpaired significance claim is made.
