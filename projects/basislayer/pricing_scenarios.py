"""Illustrative annual carry pricing for the BasisLayer academic project.

Uses static annual asset and debt rates; not a live quote, forecast, or trade.
Separate issuer-paid (10 bp) and borrower-paid (15 bp) service fees.
Monetary amounts are USD millions.
"""
from dataclasses import dataclass

@dataclass(frozen=True)
class Case:
    collateral_m: float
    debt_m: float
    asset_yield: float
    borrow_rate: float
    issuer_bps: float = 10.0
    borrower_bps: float = 15.0
    liquidation_threshold: float | None = None

    def evaluate(self):
        c, d = self.collateral_m, self.debt_m
        if c <= 0 or d < 0 or d >= c:
            raise ValueError("Require positive collateral and 0 <= debt < collateral")
        equity = c - d
        gross_income = c * self.asset_yield - d * self.borrow_rate
        borrower_fee = c * self.borrower_bps / 10000 if d else 0
        issuer_fee = c * self.issuer_bps / 10000
        return {
            "equity_m": equity,
            "ltv": d / c,
            "health_factor": (c * self.liquidation_threshold / d if d > 0 and self.liquidation_threshold else None),
            "nav_decline_to_liquidation": (1 - d / (c * self.liquidation_threshold) if d > 0 and self.liquidation_threshold else None),
            "gross_roe": gross_income / equity,
            "borrower_net_roe": (gross_income - borrower_fee) / equity,
            "combined_surplus_roe": (gross_income - borrower_fee - issuer_fee) / equity,
            "issuer_fee_m": issuer_fee,
            "borrower_fee_m": borrower_fee,
            "important": "Static assumptions; issuer fee is not a borrower charge; no credit, liquidity or execution losses"
        }

if __name__ == "__main__":
    examples = {
        "Tsai hypothetical (7% asset, 3% debt, 80% LTV)": Case(100, 80, .07, .03),
        "Tsai hypothetical (7% asset, 3.5% debt, 80% LTV)": Case(100, 80, .07, .035),
        "JAAA 40% LTV (conservative pilot)": Case(2, .8, .0513, .035, liquidation_threshold=.89),
        "JAAA 60% LTV (middle case)": Case(2, 1.2, .0513, .035, liquidation_threshold=.89),
        "JAAA 80% LTV (fails internal HF policy)": Case(2, 1.6, .0513, .035, liquidation_threshold=.89),
    }
    for name, case in examples.items():
        print(name, case.evaluate())
