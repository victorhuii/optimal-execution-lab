"""Independent cash/price path simulation; model assumptions only, no market fills."""
import math
import numpy as np
from executionlab.model import evaluate


def simulate_cash(model,trades,paths=20000,seed=42,initial_price=100.):
    # Validate completion/capacity, but don't use its analytic cost in simulation.
    evaluate(model,trades)
    if type(paths) is not int or not 100<=paths<=200000 or not np.isfinite(initial_price) or initial_price<=0:raise ValueError('Invalid simulation dimensions/price')
    rng=np.random.default_rng(seed);price=np.full(paths,initial_price);cash=np.zeros(paths)
    for i,amount in enumerate(trades):
        fill_price=price-model.permanent_impact*amount/2-model.half_spread-model.temporary_impact[i]*amount/model.duration[i]
        cash+=amount*fill_price
        price-=model.permanent_impact*amount
        price+=model.volatility[i]*math.sqrt(model.duration[i])*rng.standard_normal(paths)
    shortfall=model.quantity*initial_price-cash;mean=float(shortfall.mean());std=float(shortfall.std(ddof=1));se=std/math.sqrt(paths)
    return dict(paths=paths,seed=seed,mean_cost=mean,standard_deviation=std,mean_standard_error=se,normal_95_mean_interval=[mean-1.95996398454*se,mean+1.95996398454*se],terminal_nonpositive_price_paths=int(np.count_nonzero(price<=0)),model='Interval-start sales; midpoint permanent impact; arithmetic Brownian noise after every sale. Confidence interval describes simulation mean under this assumed model, not market performance.')
