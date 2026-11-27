# Optimal Execution Lab

Original numerical optimization project inspired by Almgren–Chriss. Add a distinct scheduling/control capability to the research–risk–feed–matching portfolio, without another UI.

Deliver a clearly specified single-asset sell program with temporary/permanent impact, inventory timing risk, variable interval duration/liquidity/volatility and per-interval capacity limits. Solve the convex quadratic allocation on a capped simplex and publish a first-order objective-gap certificate. Validate against a separate tridiagonal/closed-form unconstrained solution, exhaustive small-grid allocations and independently simulated cash proceeds.

The permanent-impact convention is explicitly midpoint execution within each trade. This makes its cost gamma Q²/2 for any completed sell schedule; it is a documented model variant, not an exact reproduction of every discretization in the source paper.

Fixed demonstration: Q=10,000 shares, one hour, 60 intervals; sigma=.02 currency/share/sqrt(second), eta=.02 currency*second/share², half-spread=.005 currency/share, gamma=.000001 currency/share². Compare five declared nonnegative risk-aversion values, an equal-time schedule and a variable-liquidity constrained scenario. Use deterministic random seed 42 and 20,000 simulated arithmetic-Brownian paths. Publish every declared schedule and its uncertainty; do not claim market calibration or execution savings.

No broker, market-data subscription, learned alpha, live orders, hidden-liquidity model, production optimizer or paid API. Fractional shares are a continuous relaxation, not executable integer lots. No empirical trading-performance claim.
