import math
import unittest
from fractions import Fraction

from jevturn_lab import (
    action_window, boundary_stats, census_rates, census_windows,
    clopper_pearson_extreme, headline_gap, limit_elasticity,
    mcnemar_bounds, per_run_probability, rate, replay_decay,
    subgroup_bounds, wilson,
)


class TestHeadline(unittest.TestCase):
    def test_rates(self):
        self.assertEqual(rate(39), Fraction(13, 16))
        self.assertEqual(rate(20), Fraction(5, 12))
        self.assertEqual(rate(1), Fraction(1, 48))

    def test_gap(self):
        g = headline_gap()
        self.assertEqual(g["diff"], Fraction(19, 48))
        self.assertEqual(g["ratio"], Fraction(39, 20))
        self.assertEqual(g["odds_ratio"], Fraction(91, 15))

    def test_wilson_contains_point(self):
        for k in (39, 20, 1):
            lo, hi = wilson(k, 48)
            self.assertLessEqual(lo, k / 48)
            self.assertGreaterEqual(hi, k / 48)
        lo, hi = wilson(39, 48)
        self.assertAlmostEqual(lo, 0.680, delta=0.005)
        self.assertAlmostEqual(hi, 0.896, delta=0.005)

    def test_mcnemar_bounds(self):
        lo, hi, pairs = mcnemar_bounds()
        self.assertEqual(hi, Fraction(19))            # 361/19, c=0
        self.assertEqual(lo, Fraction(361, 37))       # b=28, c=9
        self.assertEqual(pairs[0], (19, 0))
        self.assertEqual(pairs[-1], (28, 9))
        # chi2 min 9.757 > 6.635 (p<0.01) for every feasible pairing
        self.assertGreater(float(lo), 6.635)

    def test_limit_elasticity(self):
        limit_ratio, switch_ratio, elasticity = limit_elasticity()
        self.assertEqual(limit_ratio, Fraction(8, 3))
        self.assertEqual(switch_ratio, Fraction(39))
        self.assertAlmostEqual(elasticity, 3.733, delta=0.01)

    def test_per_run(self):
        self.assertAlmostEqual(per_run_probability(39), 0.9014, delta=1e-3)
        self.assertAlmostEqual(per_run_probability(20), 0.6455, delta=1e-3)
        self.assertAlmostEqual(per_run_probability(1), 0.1443, delta=1e-3)

    def test_subgroup_bounds_even_split(self):
        self.assertEqual(subgroup_bounds(39), (15, 24))
        self.assertEqual(subgroup_bounds(20), (0, 20))
        self.assertEqual(subgroup_bounds(1), (0, 1))


class TestTiming(unittest.TestCase):
    def test_action_window(self):
        self.assertEqual(action_window(3), Fraction(0))       # 3 < 3.2
        self.assertEqual(action_window(5), Fraction(9, 5))    # 1.8 s
        self.assertEqual(action_window(Fraction(32, 5)), Fraction(16, 5))
        self.assertEqual(action_window(Fraction(79, 10)), Fraction(47, 10))
        self.assertEqual(action_window(5, Fraction(6, 5)), Fraction(19, 5))

    def test_replay_decay(self):
        mids, avgs, slopes = replay_decay()
        self.assertEqual(avgs, [Fraction(83, 2), Fraction(47, 2), Fraction(0)])
        self.assertEqual(slopes[0], Fraction(360, 43))   # ~8.37 /s
        self.assertEqual(slopes[1], Fraction(47, 4))     # 11.75 /s
        self.assertGreater(slopes[1], slopes[0])         # decay accelerates

    def test_replay_gap_collapses(self):
        from jevturn_lab import REPLAY
        self.assertEqual([d - m for _, d, m in REPLAY], [1, 1, 0])

    def test_boundary(self):
        stats = boundary_stats()
        self.assertEqual([s["rate"] for s in stats],
                         [Fraction(1), Fraction(99, 160), Fraction(0)])
        self.assertAlmostEqual(float(stats[1]["rate"]), 0.61875)

    def test_extreme_bounds(self):
        self.assertAlmostEqual(clopper_pearson_extreme(166, 166),
                               0.9821, delta=1e-3)
        self.assertAlmostEqual(clopper_pearson_extreme(0, 100),
                               0.0295, delta=1e-3)
        with self.assertRaises(ValueError):
            clopper_pearson_extreme(5, 10)

    def test_census(self):
        feasible, total = census_windows()
        self.assertEqual(total, 68)
        self.assertEqual(feasible, 52)
        rates = census_rates()
        self.assertEqual(rates[Fraction(1, 2)], 25)
        self.assertEqual(rates[Fraction(3, 4)], 13)
        self.assertEqual(rates[Fraction(9, 10)], 5)

    def test_wilson_boundary_extremes(self):
        lo, hi = wilson(166, 166)
        self.assertGreater(lo, 0.97)
        self.assertAlmostEqual(hi, 1.0, places=12)
        lo, hi = wilson(0, 100)
        self.assertAlmostEqual(lo, 0.0, places=12)
        self.assertLess(hi, 0.04)


if __name__ == "__main__":
    unittest.main()
