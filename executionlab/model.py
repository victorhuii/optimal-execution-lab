"""Continuous sell schedules; interval-start trades followed by Brownian noise."""
from dataclasses import dataclass
import numpy as np


@dataclass(frozen=True)
class Model:
    quantity:float
    duration:np.ndarray
    temporary_impact:np.ndarray
    volatility:np.ndarray
    capacity:np.ndarray
    half_spread:float=.005
    permanent_impact:float=.000001

    def __post_init__(self):
        if isinstance(self.quantity,bool) or not np.isfinite(self.quantity) or not 0<self.quantity<=1e9:raise ValueError('Quantity must be positive and at most 1e9 shares')
        arrays=[]
        for name in ('duration','temporary_impact','volatility','capacity'):
            a=np.array(getattr(self,name),dtype=float,copy=True)
            if a.ndim!=1 or not 2<=len(a)<=256 or not np.isfinite(a).all():raise ValueError('Expected finite vectors with 2..256 intervals')
            a.setflags(write=False);object.__setattr__(self,name,a);arrays.append(a)
        if len({len(a) for a in arrays})!=1:raise ValueError('Model vector lengths differ')
        if (self.duration<1e-6).any() or self.duration.sum()>86400:raise ValueError('Intervals must be at least 1 microsecond and the horizon at most one day')
        if (self.temporary_impact<1e-12).any() or (self.temporary_impact>1e6).any():raise ValueError('Temporary impact must be in [1e-12,1e6]')
        if (self.volatility<0).any() or (self.volatility>1000).any():raise ValueError('Invalid volatility')
        if (self.capacity<0).any() or (self.capacity>1e9).any() or self.capacity.sum()<self.quantity*(1-1e-12):raise ValueError('Insufficient or invalid capacity')
        for value in (self.half_spread,self.permanent_impact):
            if not np.isfinite(value) or not 0<=value<=1e4:raise ValueError('Spread and permanent impact must be finite and nonnegative')

    @property
    def intervals(self):return len(self.duration)
    def data(self):return dict(quantity=float(self.quantity),duration=self.duration.tolist(),temporary_impact=self.temporary_impact.tolist(),volatility=self.volatility.tolist(),capacity=self.capacity.tolist(),half_spread=float(self.half_spread),permanent_impact=float(self.permanent_impact))


def risk_aversion(value):
    if isinstance(value,bool) or not np.isfinite(value) or not 0<=value<=1000:raise ValueError('Risk aversion must be finite and nonnegative')
    return float(value)


def quadratic(model,aversion):
    aversion=risk_aversion(aversion);remaining=np.triu(np.ones((model.intervals,model.intervals)),1)
    return np.diag(model.temporary_impact/model.duration)+aversion*(remaining.T@((model.volatility**2*model.duration)[:,None]*remaining))


def evaluate(model,trades,aversion=0.):
    aversion=risk_aversion(aversion);n=np.asarray(trades,float)
    if n.shape!=(model.intervals,) or not np.isfinite(n).all():raise ValueError('Trade vector must be finite and aligned')
    tolerance=1e-9*max(1,model.quantity)
    if (n<-tolerance).any() or (n>model.capacity+tolerance).any() or abs(n.sum()-model.quantity)>tolerance:raise ValueError('Schedule violates completion, sell-only or capacity constraints')
    # Reverse cumulative sums avoid subtracting nearly equal large numbers.
    inventory=np.r_[np.cumsum(n[::-1])[::-1][1:],0.]
    temporary=float(np.sum(model.temporary_impact*n*n/model.duration));spread=float(model.half_spread*model.quantity);permanent=float(model.permanent_impact*model.quantity**2/2)
    variance=float(np.sum(model.volatility**2*model.duration*inventory**2));expected=temporary+spread+permanent
    return dict(expected_cost=expected,temporary_cost=temporary,spread_cost=spread,permanent_cost=permanent,variance=variance,standard_deviation=float(np.sqrt(variance)),objective=expected+aversion*variance,risk_aversion=aversion,inventory_after_trade=inventory.tolist(),completion_residual=float(n.sum()-model.quantity),maximum_capacity_excess=float(max(0,np.max(n-model.capacity))))


def uniform_model(intervals=60,quantity=10000.,horizon=3600.):
    if type(intervals) is not int or not 2<=intervals<=256:raise ValueError('Invalid interval count')
    return Model(quantity,np.full(intervals,horizon/intervals),np.full(intervals,.02),np.full(intervals,.02),np.full(intervals,quantity))
