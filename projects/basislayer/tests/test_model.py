import unittest
from basislayer_model import Request, underwrite, recursive_loop, liquidation_stress, borrow_apr

class BasisLayerTests(unittest.TestCase):
    def test_oversized_financing_rejected(self):
        result = underwrite(Request("JAAA", 100, 80))
        self.assertEqual(result["status"], "REJECT")
        self.assertTrue(result["rejection_reasons"])

    def test_smaller_pilot_conditional(self):
        result = underwrite(Request("JAAA", 2, .8))
        self.assertEqual(result["status"], "CONDITIONAL")
        self.assertAlmostEqual(result["health_factor"], 2.225, places=6)
        self.assertTrue(result["pending_conditions"])

    def test_curve_increases_near_kink(self):
        self.assertLess(borrow_apr(.5), borrow_apr(.9))
        self.assertLess(borrow_apr(.9), borrow_apr(.95))

    def test_loop_keeps_equity_constant(self):
        r = recursive_loop(.5, .8)
        self.assertAlmostEqual(r["collateral_m"]-r["debt_m"], .5, places=6)

    def test_liquidation_shock(self):
        r = liquidation_stress(2, .8, .89, -.60, 5, .10, -.005, .3, .08, True)
        self.assertTrue(r["triggered"])
        self.assertGreaterEqual(r["economic_shortfall_m"], 0)

if __name__ == "__main__": unittest.main()
