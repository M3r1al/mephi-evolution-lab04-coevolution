import itertools
import unittest
import numpy as np
from experiment import ROOT, read_json
from game import Game, decode, StrategyAverage
from run import simulate


class GameTests(unittest.TestCase):
    def setUp(self):
        self.c = read_json(ROOT/"config.json")
        self.game = Game(self.c)
        self.rng = np.random.default_rng(1)
        self.a, self.d = self.rng.random((2,12))

    def test_simulator_against_tree(self):
        (a,), (pa,) = decode(self.a[None,:])
        (d,), (pd,) = decode(self.d[None,:])
        expected = 0.
        for i,j,k,l in itertools.product(range(3), repeat=4):
            expected += a[i]*d[j]*pa[i,j,k]*pd[j,i,l]*(self.game.one[i,j]+self.game.two[k,l])
        self.assertAlmostEqual(expected, self.game.matches(self.a[None,:], self.d[None,:])[0,0])
        np.testing.assert_allclose(pa.sum(2), 1)
        for i in range(3):
            np.testing.assert_array_equal(pa[i,:,i], 0)

    def test_best_responses_against_all_relevant_pure_plans(self):
        plans = []
        for i in range(3):
            for choices in itertools.product([0,1], repeat=3):
                x = np.zeros(12)
                x[i] = 1
                x[3+3*i:6+3*i] = choices
                plans.append(x)
        plans = np.array(plans)
        upper, lower = self.game.best_responses(self.a, self.d)
        self.assertAlmostEqual(upper, self.game.matches(plans, self.d[None,:]).max())
        self.assertAlmostEqual(lower, self.game.matches(self.a[None,:], plans).min())

    def test_strategy_mixture(self):
        mix = StrategyAverage()
        pop = self.rng.random((7,12))
        for genome in pop:
            avg = mix.include(genome)
        self.assertAlmostEqual(self.game.matches(avg[None,:],self.d[None,:])[0,0],
                               self.game.matches(pop,self.d[None,:]).mean())
        self.assertAlmostEqual(self.game.matches(self.a[None,:],avg[None,:])[0,0],
                               self.game.matches(self.a[None,:],pop).mean())

    def test_budget_and_bracket(self):
        for m in self.c["methods"]:
            cfg = dict(self.c, generations=3)
            r, _, _ = simulate(m, self.rng, cfg)
            self.assertEqual(r["evaluations"], 2*32*6*3)
            self.assertLessEqual(r["lower"], r["pair_value"]+1e-10)
            self.assertLessEqual(r["pair_value"], r["upper"]+1e-10)
