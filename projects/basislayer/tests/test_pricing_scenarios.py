import unittest
from pricing_scenarios import Case

class PricingTests(unittest.TestCase):
    def test_professor_hypothetical(self):
        x = Case(100, 80, .07, .03).evaluate()
        self.assertAlmostEqual(x["gross_roe"], .23)
        self.assertAlmostEqual(x["borrower_net_roe"], .2225)
    def test_rate_increase(self):
        x = Case(100, 80, .07, .035).evaluate()
        self.assertAlmostEqual(x["gross_roe"], .21)
        self.assertAlmostEqual(x["borrower_net_roe"], .2025)
    def test_jaaa_conservative(self):
        x = Case(2, .8, .0513, .035).evaluate()
        self.assertAlmostEqual(x["borrower_net_roe"], .05966666666666667)
        self.assertAlmostEqual(x["combined_surplus_roe"], .058)
    def test_jaaa_midpoint(self):
        x = Case(2, 1.2, .0513, .035, liquidation_threshold=.89).evaluate()
        self.assertAlmostEqual(x["borrower_net_roe"], .072)
        self.assertAlmostEqual(x["combined_surplus_roe"], .0695)
        self.assertAlmostEqual(x["health_factor"], .89/.6)
        self.assertAlmostEqual(x["nav_decline_to_liquidation"], 1-.6/.89)
    def test_jaaa_eighty(self):
        x = Case(2, 1.6, .0513, .035, liquidation_threshold=.89).evaluate()
        self.assertAlmostEqual(x["borrower_net_roe"], .109)
        self.assertLess(x["health_factor"],1.15)
    def test_stress(self):
        x = Case(100, 80, .07, .09).evaluate()
        self.assertAlmostEqual(x["gross_roe"], -.01)

if __name__ == "__main__":
    unittest.main()
