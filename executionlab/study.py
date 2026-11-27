"""Fixed hypothetical study and readable numerical evidence."""
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import platform
import numpy as np
from executionlab.model import Model,uniform_model,evaluate
from executionlab.solver import solve,project_capped_simplex
from executionlab.simulation import simulate_cash


def code_hash():return hashlib.sha256(b''.join(p.name.encode()+b'\0'+p.read_bytes() for p in sorted(Path(__file__).parent.glob('*.py')))).hexdigest()

def demo():
    base=uniform_model();aversion_values=[0.,1e-6,5e-6,1e-5,5e-5];rows=[]
    for aversion in aversion_values:
        result=solve(base,aversion);result.update(name=f'constant_lambda_{aversion:g}',scenario='constant',simulation=simulate_cash(base,result['trades']));rows.append(result)
    capacities=np.full(60,300.);capacities[:15]=80.;capacities[-15:]=100.
    impact=np.full(60,.02);impact[15:45]=.012;vol=np.full(60,.02);vol[:15]=.03
    constrained=Model(10000.,np.full(60,60.),impact,vol,capacities)
    for name,trades in [('capped_equal_trades',project_capped_simplex(np.zeros(60),capacities,10000.))]:
        rows.append(dict(name=name,scenario='variable_liquidity',trades=trades.tolist(),metrics=evaluate(constrained,trades,1e-5),certificate=None,simulation=simulate_cash(constrained,trades)))
    result=solve(constrained,1e-5);result.update(name='capacity_constrained_optimum',scenario='variable_liquidity',simulation=simulate_cash(constrained,result['trades']));rows.append(result)
    models=dict(constant=base.data(),variable_liquidity=constrained.data())
    return dict(schema_version=1,created_at=datetime.now(timezone.utc).isoformat(),code_sha256=code_hash(),environment=dict(python=platform.python_version(),numpy=np.__version__,platform=platform.platform()),hypothetical=True,calibrated_to_market=False,models=models,schedules=rows,simulation_policy='20,000 arithmetic-Brownian paths per schedule, seed 42 reset to use common random numbers. Mean intervals concern the assumed simulation distribution, not markets.',limits=['All input parameters and paths are hypothetical; no market calibration, backtest or real execution occurred.','Single-asset, static continuous-share sell schedules; no lots, queue fills, stochastic liquidity, funding, alpha, cross-impact or trading fees beyond declared half-spread.','Linear temporary/permanent impact and independent arithmetic price increments are modeling assumptions.','Midpoint permanent impact is an explicitly declared model convention, not an exact reproduction of every source-paper discretization.','First-order objective-gap bounds hold for the computed convex model up to floating-point feasibility/numerical error; no interval-arithmetic certification is claimed.','A computed model optimum does not establish better execution in a real market.'])


def markdown(report):
    rows=['# Hypothetical execution study','','All quantities below are generated under a declared impact/noise model. There is no empirical calibration or realized trading-performance claim.','','| Schedule | Expected cost | Cost standard deviation | Gap bound | Iterations |','| --- | ---: | ---: | ---: | ---: |']
    for r in report['schedules']:
        c=r.get('certificate');gap=f"{c['first_order_gap_currency']:.6g}" if c else 'baseline';iteration=str(c['iterations']) if c else '—'
        rows.append(f"| {r['name']} | {r['metrics']['expected_cost']:.2f} | {r['metrics']['standard_deviation']:.2f} | {gap} | {iteration} |")
    rows.extend(['','Costs are currency units relative to initial mid-price proceeds, not the statistical expected-shortfall tail-risk measure. The term here means implementation shortfall. Risk-aversion values differ across constant-model rows, so compare cost/variance tradeoffs rather than treating those rows as the same objective.','','## Independent cash simulation','','| Schedule | Analytic mean cost | Simulated mean | Simulation mean 95% interval |','| --- | ---: | ---: | --- |'])
    for r in report['schedules']:
        sim=r['simulation'];interval=sim['normal_95_mean_interval'];rows.append(f"| {r['name']} | {r['metrics']['expected_cost']:.2f} | {sim['mean_cost']:.2f} | [{interval[0]:.2f}, {interval[1]:.2f}] |")
    rows.extend(['','## Limits','',*['- '+s for s in report['limits']],'','Full schedules, input vectors, environment, source hash and solver bounds are in `evaluation.json`.'])
    return '\n'.join(rows)+'\n'
