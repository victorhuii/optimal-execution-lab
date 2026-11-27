"""Separate numerical references, not production optimization paths."""
import math
import numpy as np


def constant_inventory(quantity,intervals,duration,impact,volatility,aversion):
    if intervals<2 or duration<=0 or impact<=0 or aversion<0:raise ValueError('Invalid reference model')
    kappa=2*math.asinh(math.sqrt(aversion*volatility**2*duration**2/(4*impact)))
    if kappa<1e-10:return np.linspace(quantity,0,intervals+1)
    return np.array([quantity*math.exp(-kappa*i)*(-math.expm1(-2*kappa*(intervals-i)))/(-math.expm1(-2*kappa*intervals)) for i in range(intervals+1)])


def tridiagonal_inventory(quantity,intervals,duration,impact,volatility,aversion):
    diagonal=2*impact/duration+aversion*volatility**2*duration
    system=np.diag(np.full(intervals-1,diagonal))+np.diag(np.full(intervals-2,-impact/duration),1)+np.diag(np.full(intervals-2,-impact/duration),-1)
    right=np.zeros(intervals-1);right[0]=impact/duration*quantity
    return np.r_[quantity,np.linalg.solve(system,right),0.]


def integer_dynamic_program(model,aversion):
    # Exact discrete grid reference on tiny owned fixtures. The continuous optimum
    # is a lower bound; equality is only expected when its optimum is integer.
    q=int(model.quantity)
    if q!=model.quantity or q>100 or model.intervals>12:raise ValueError('Integer reference limited to quantity<=100 and intervals<=12')
    value=np.full((model.intervals+1,q+1),np.inf);value[-1,0]=0;choice=np.zeros((model.intervals,q+1),int)
    for i in range(model.intervals-1,-1,-1):
        for remaining in range(q+1):
            for amount in range(min(remaining,int(model.capacity[i]))+1):
                after=remaining-amount;cost=model.temporary_impact[i]*amount**2/model.duration[i]+aversion*model.volatility[i]**2*model.duration[i]*after**2+value[i+1,after]
                if cost<value[i,remaining]:value[i,remaining]=cost;choice[i,remaining]=amount
    if not np.isfinite(value[0,q]):raise ValueError('Integer grid has insufficient capacity')
    trades=[];remaining=q
    for i in range(model.intervals):amount=int(choice[i,remaining]);trades.append(amount);remaining-=amount
    return dict(trades=trades,variable_objective=float(value[0,q]))
