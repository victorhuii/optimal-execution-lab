"""Projected accelerated gradient with a convex first-order objective-gap bound."""
import math
import numpy as np
from executionlab.model import quadratic,evaluate,risk_aversion


def project_capped_simplex(values,capacity,total=1.):
    y=np.asarray(values,float);cap=np.asarray(capacity,float)
    if y.ndim!=1 or cap.shape!=y.shape or not len(y) or not np.isfinite(y).all() or not np.isfinite(cap).all() or (cap<0).any() or not np.isfinite(total) or total<=0 or cap.sum()<total*(1-1e-12):raise ValueError('Invalid capped simplex')
    low=float(np.min(y-cap));high=float(np.max(y))
    for _ in range(80):
        threshold=(low+high)/2
        if np.clip(y-threshold,0,cap).sum()>total:low=threshold
        else:high=threshold
    return np.clip(y-(low+high)/2,0,cap)


def linear_oracle(gradient,capacity,total=1.):
    # Cheapest gradient coordinates receive available mass first.
    result=np.zeros_like(gradient);left=total
    for i in np.argsort(gradient,kind='stable'):
        amount=min(left,float(capacity[i]));result[i]=amount;left-=amount
        if left<=1e-15:break
    if left>1e-10*max(1,total):raise ValueError('Infeasible linear oracle')
    return result


def solve(model,aversion=0.,relative_gap=1e-8,max_iterations=10000):
    aversion=risk_aversion(aversion)
    if not np.isfinite(relative_gap) or not 1e-12<=relative_gap<=1e-3 or type(max_iterations) is not int or not 1<=max_iterations<=100000:raise ValueError('Invalid solver tolerances/iteration limit')
    a=quadratic(model,aversion);scale=2*float(np.linalg.eigvalsh(a)[-1])
    if not np.isfinite(scale) or scale<=0:raise ValueError('Invalid Hessian scale')
    normalized=a/scale;cap=model.capacity/model.quantity;u=project_capped_simplex(np.zeros(model.intervals),cap);y=u.copy();momentum=1.;value=float(u@normalized@u)
    for iteration in range(1,max_iterations+1):
        candidate=project_capped_simplex(y-2*normalized@y,cap);new_value=float(candidate@normalized@candidate)
        if new_value>value+1e-14*max(1,abs(value)):
            y=u.copy();momentum=1.;candidate=project_capped_simplex(y-2*normalized@y,cap);new_value=float(candidate@normalized@candidate)
        gradient=2*a@candidate;oracle=linear_oracle(gradient,cap)
        gap=max(0.,float(gradient@(candidate-oracle))*model.quantity**2)
        variable_objective=float(candidate@a@candidate)*model.quantity**2
        if gap<=relative_gap*max(1.,abs(variable_objective)):
            trades=candidate*model.quantity;metrics=evaluate(model,trades,aversion)
            return dict(trades=trades.tolist(),metrics=metrics,certificate=dict(iterations=iteration,first_order_gap_currency=gap,objective_lower_bound=metrics['objective']-gap,relative_gap_target=relative_gap,variable_objective=variable_objective,converged=True,definition='For convex f, f(x)-f(optimum) <= gradient(f,x) dot (x-argmin_feasible gradient(f,x) dot s). Constants do not affect the gap.'))
        next_momentum=(1+math.sqrt(1+4*momentum**2))/2;y=candidate+(momentum-1)/next_momentum*(candidate-u);u=candidate;momentum=next_momentum;value=new_value
    raise ValueError('Solver did not establish the requested gap bound within its iteration limit')
