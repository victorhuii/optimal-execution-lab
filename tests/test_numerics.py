import itertools
import unittest
import numpy as np
from executionlab.model import Model,uniform_model,evaluate,quadratic
from executionlab.solver import solve,project_capped_simplex,linear_oracle
from executionlab.reference import constant_inventory,tridiagonal_inventory,integer_dynamic_program
from executionlab.simulation import simulate_cash


class NumericalTests(unittest.TestCase):
    def test_projection_against_active_set_reference(self):
        y=np.array([.9,-.2,.4,.7]);caps=np.array([.3,.7,.5,.8]);best=None
        for statuses in itertools.product((0,1,2),repeat=4):
            fixed=np.array([caps[i] if s==2 else 0. for i,s in enumerate(statuses)]);free=[i for i,s in enumerate(statuses) if s==1]
            if free:fixed[free]=y[free]-(y[free].sum()+fixed.sum()-1)/len(free)
            if abs(fixed.sum()-1)>1e-9 or (fixed<0).any() or (fixed>caps).any():continue
            objective=float(np.sum((fixed-y)**2))
            if best is None or objective<best[0]:best=(objective,fixed)
        np.testing.assert_allclose(project_capped_simplex(y,caps),best[1],atol=1e-12)
        np.testing.assert_allclose(project_capped_simplex(y,np.array([.1,.2,.3,.4])),[.1,.2,.3,.4],atol=1e-12)

    def test_linear_oracle_matches_small_vertex_enumeration(self):
        gradient=np.array([.3,-.1,.8,.2]);cap=np.array([.4,.7,.2,.5]);answer=linear_oracle(gradient,cap)
        for allocation in itertools.product(np.arange(11)/10,repeat=4):
            point=np.array(allocation)
            if abs(point.sum()-1)<1e-9 and (point<=cap+1e-12).all():self.assertLessEqual(float(gradient@answer),float(gradient@point)+1e-12)

    def test_constant_case_closed_form_and_tridiagonal(self):
        model=uniform_model(intervals=30)
        for aversion in (0.,1e-6,1e-5,5e-5):
            solution=solve(model,aversion);inventory=np.r_[model.quantity,solution['metrics']['inventory_after_trade']]
            exact=constant_inventory(model.quantity,30,120.,.02,.02,aversion);reference=tridiagonal_inventory(model.quantity,30,120.,.02,.02,aversion)
            np.testing.assert_allclose(inventory,exact,atol=.002);np.testing.assert_allclose(exact,reference,atol=1e-8)
            self.assertTrue(solution['certificate']['converged'])

    def test_constrained_quadratic_against_enumerated_active_sets(self):
        model=Model(8.,np.ones(4),np.array([.2,.4,.1,.3]),np.full(4,.3),np.array([3.,1.,3.,4.]),0,0);aversion=.2;a=quadratic(model,aversion);best=np.inf
        for statuses in itertools.product((0,1,2),repeat=4):
            point=np.array([model.capacity[i] if s==2 else 0. for i,s in enumerate(statuses)]);free=[i for i,s in enumerate(statuses) if s==1];fixed=[i for i,s in enumerate(statuses) if s!=1]
            if free:
                kkt=np.zeros((len(free)+1,len(free)+1));kkt[:-1,:-1]=2*a[np.ix_(free,free)];kkt[-1,:-1]=1;kkt[:-1,-1]=1
                rhs=np.r_[-2*a[np.ix_(free,fixed)]@point[fixed],model.quantity-point.sum()];point[free]=np.linalg.solve(kkt,rhs)[:-1]
            if abs(point.sum()-8)>1e-8 or (point<0).any() or (point>model.capacity+1e-10).any():continue
            best=min(best,evaluate(model,point,aversion)['objective'])
        result=solve(model,aversion,relative_gap=1e-10);self.assertAlmostEqual(result['metrics']['objective'],best,places=7)
        self.assertLessEqual(result['certificate']['objective_lower_bound'],best+1e-9)

    def test_integer_dynamic_program_and_continuous_relaxation(self):
        model=Model(8.,np.ones(4),np.ones(4),np.zeros(4),np.full(4,3.),0,0)
        dp=integer_dynamic_program(model,0);solution=solve(model,0)
        self.assertEqual(dp['trades'],[2,2,2,2]);self.assertAlmostEqual(dp['variable_objective'],solution['metrics']['objective'])
        model=Model(9.,np.ones(4),np.array([.2,.4,.1,.3]),np.full(4,.3),np.array([3.,2.,3.,4.]),0,0)
        dp=integer_dynamic_program(model,.2);continuous=solve(model,.2)
        self.assertLessEqual(continuous['metrics']['objective'],dp['variable_objective']+1e-8)
        candidates=[]
        for trades in itertools.product(range(5),repeat=4):
            if sum(trades)==9 and np.all(np.array(trades)<=model.capacity):candidates.append(evaluate(model,trades,.2)['objective'])
        self.assertAlmostEqual(dp['variable_objective'],min(candidates))

    def test_quadratic_matches_direct_inventory_cost(self):
        model=uniform_model(intervals=10,quantity=100.);trades=np.arange(1,11,dtype=float);trades*=100/trades.sum();aversion=.01;m=evaluate(model,trades,aversion)
        self.assertAlmostEqual(m['temporary_cost']+aversion*m['variance'],float(trades@quadratic(model,aversion)@trades))

    def test_independent_cash_mean_variance_and_noise_timing(self):
        model=uniform_model(intervals=20);trades=solve(model,1e-5)['trades'];analytic=evaluate(model,trades);simulation=simulate_cash(model,trades,paths=100000,seed=3)
        self.assertLess(abs(simulation['mean_cost']-analytic['expected_cost']),4.5*simulation['mean_standard_error'])
        self.assertAlmostEqual(simulation['standard_deviation']**2,analytic['variance'],delta=.02*analytic['variance'])
        # Selling everything at t=0 leaves no inventory exposed to any later noise.
        immediate=[model.quantity]+[0.]*(model.intervals-1);m=evaluate(model,immediate);sim=simulate_cash(model,immediate,paths=1000)
        self.assertEqual(m['variance'],0);self.assertAlmostEqual(sim['mean_cost'],m['expected_cost'],places=7);self.assertLess(sim['standard_deviation'],1e-8)

    def test_permanent_cost_invariant_under_schedule(self):
        model=uniform_model(intervals=10);slow=np.full(10,1000.);fast=np.r_[10000.,np.zeros(9)]
        self.assertEqual(evaluate(model,slow)['permanent_cost'],evaluate(model,fast)['permanent_cost'])
        for schedule in (slow,fast):
            no_noise=Model(model.quantity,model.duration,model.temporary_impact,np.zeros(10),model.capacity,model.half_spread,model.permanent_impact)
            sim=simulate_cash(no_noise,schedule,paths=100);self.assertAlmostEqual(sim['mean_cost'],evaluate(no_noise,schedule)['expected_cost'],places=7)

    def test_risk_cost_frontier_and_binding_capacity(self):
        model=uniform_model(intervals=20);results=[solve(model,v)['metrics'] for v in (0,1e-6,1e-5,5e-5)]
        self.assertTrue(all(b['variance']<=a['variance']+1e-5 for a,b in zip(results,results[1:])));self.assertTrue(all(b['temporary_cost']>=a['temporary_cost']-1e-5 for a,b in zip(results,results[1:])))
        constrained=Model(100.,np.ones(10),np.ones(10),np.ones(10),np.array([5.]*5+[20.]*5),0,0);r=solve(constrained,10.)
        self.assertAlmostEqual(r['trades'][0],5.);self.assertLess(max(np.array(r['trades'])-constrained.capacity),1e-8)

    def test_failures_and_input_limits(self):
        with self.assertRaises(ValueError):project_capped_simplex([1,2],[.1,.1])
        for kwargs in (dict(capacity=np.ones(4)),dict(duration=[1,0,1,1]),dict(temporary_impact=[1,0,1,1]),dict(volatility=[1,np.nan,1,1])):
            base=dict(quantity=10,duration=np.ones(4),temporary_impact=np.ones(4),volatility=np.ones(4),capacity=np.full(4,10));base.update(kwargs)
            with self.assertRaises(ValueError):Model(**base)
        model=uniform_model(intervals=20)
        with self.assertRaises(ValueError):solve(model,-1)
        with self.assertRaises(ValueError):solve(model,1e-5,relative_gap=1e-12,max_iterations=1)
        with self.assertRaises(ValueError):evaluate(model,[1]*20)
