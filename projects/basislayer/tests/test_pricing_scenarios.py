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
    def test_stress(self):
        x = Case(100, 80, .07, .09).evaluate()
        self.assertAlmostEqual(x["gross_roe"], -.01)

if __name__ == "__main__":
    unittest.main()
