"""BasisLayer: reproducible academic financing-decision prototype.

Based on the BasisLayer v0.4-v0.5 student project. Read-only/offline; DOES NOT
execute transactions or verify live Aave caps, permissions, oracle prices,
redemptions or available liquidator bids. Monetary amounts are USD millions.
Some published parameters are point-in-time; yields and losses are scenarios.
"""
from __future__ import annotations
from dataclasses import dataclass
from math import exp, inf, isfinite
import json


@dataclass(frozen=True)
class Collateral:
    symbol: str
    max_ltv: float
    liquidation_threshold: float
    reference_apy: float
    yield_basis: str
    cap_room_m: float | None = None
    verified_listing: bool = True


ASSETS = {
    "JAAA": Collateral("JAAA", .87, .89, .0513, "Trailing fund APY observed Nov 2026", 2.8),
    "MWIN": Collateral("MWIN", .67, .72, .065, "Illustrative yield; not an observed quote"),
    "HINC": Collateral("HINC", .55, .67, .09, "Illustrative yield; not an observed quote"),
    "TREASURY_PROXY": Collateral("TREASURY_PROXY", .70, .75, .04,
                                 "Illustrative yield; listing not verified", verified_listing=False),
}


@dataclass(frozen=True)
class Pool:
    supply_m: float = 160.3
    borrowed_m: float = 100.1
    borrow_cap_m: float = 172.0
    policy_target_utilization: float = .90

    @property
    def liquidity_m(self) -> float:
        return self.supply_m - self.borrowed_m

    def utilization(self, new_borrow_m: float, new_supply_m: float = 0.) -> float:
        return (self.borrowed_m + new_borrow_m) / (self.supply_m + new_supply_m)


def borrow_apr(utilization: float) -> float:
    """Illustrative Aave kinked curve: 5% at 90% U, 30% approaching 100%."""
    if utilization < 0: raise ValueError("negative utilization")
    if utilization >= 1: return inf
    if utilization <= .90: return .05 * utilization / .90
    return .05 + .25 * (utilization - .90) / .10


def health_factor(collateral_m: float, debt_m: float, threshold: float) -> float:
    return inf if debt_m <= 0 else collateral_m * threshold / debt_m


@dataclass(frozen=True)
class Request:
    symbol: str
    collateral_m: float
    debt_m: float
    fee_bps: float = 25.
    min_health_factor: float = 1.15
    eligible_holder: bool | None = None
    issuer_transfer_allowed: bool | None = None
    approved_liquidator: bool | None = None
    liquidator_sla_signed: bool | None = None
    live_caps_verified: bool = False
    incremental_stablecoin_supply_m: float = 0.


def underwrite(req: Request, pool: Pool = Pool()) -> dict:
    """Separate economic failures from legal/operational conditions."""
    c = ASSETS[req.symbol]
    C, D = req.collateral_m, req.debt_m
    if C <= 0 or not 0 <= D < C: raise ValueError("bad collateral/debt")
    if req.min_health_factor <= 1: raise ValueError("bad policy HF floor")
    if req.incremental_stablecoin_supply_m < 0: raise ValueError("bad supply")
    ltv = D / C
    hf = health_factor(C, D, c.liquidation_threshold)
    post_u = pool.utilization(D, req.incremental_stablecoin_supply_m)
    rate = borrow_apr(post_u)
    carry = (C * c.reference_apy - D * (exp(rate) - 1)
             - C * req.fee_bps / 10000) if isfinite(rate) else -inf

    hard, pending = [], []
    if not c.verified_listing: hard.append("Collateral listing not verified")
    if ltv > c.max_ltv + 1e-12: hard.append("Above protocol maximum LTV")
    if hf < req.min_health_factor - 1e-12: hard.append("Below internal health-factor floor")
    if c.cap_room_m is not None and C > c.cap_room_m + 1e-12:
        hard.append("Insufficient dated collateral cap headroom")
    if D > pool.liquidity_m + req.incremental_stablecoin_supply_m + 1e-12:
        hard.append("Insufficient stablecoin liquidity")
    if D > pool.borrow_cap_m - pool.borrowed_m + 1e-12:
        hard.append("Insufficient dated stablecoin borrow-cap headroom")
    if post_u > pool.policy_target_utilization + 1e-12:
        hard.append("Above internal utilization policy limit")
    if carry <= 0: hard.append("Nonpositive modeled net carry")
    for label, value in {
        "Eligible investor": req.eligible_holder,
        "Issuer transfer/reinvestment authorization": req.issuer_transfer_allowed,
        "Approved liquidator": req.approved_liquidator,
        "Binding liquidation takeout": req.liquidator_sla_signed,
        "Same-block current caps": req.live_caps_verified or None,
    }.items():
        if value is False: hard.append("Failed legal/operational gate: " + label)
        elif value is None: pending.append(label)
    if c.cap_room_m is None: pending.append("Contemporaneous collateral cap data")
    status = "REJECT" if hard else ("CONDITIONAL" if pending else "APPROVE IN MODEL ONLY")
    return {
        "status": status, "collateral": c.symbol,
        "collateral_m": C, "debt_m": D, "equity_m": C-D, "ltv": ltv,
        "health_factor": hf, "nav_decline_to_liquidation": 1-D/(C*c.liquidation_threshold),
        "post_trade_utilization": post_u,
        "estimated_borrow_apr": rate if isfinite(rate) else None,
        "asset_yield_apy": c.reference_apy, "asset_yield_basis": c.yield_basis,
        "annual_carry_m": carry if isfinite(carry) else None,
        "annual_carry_roe": carry/(C-D) if isfinite(carry) else None,
        "rejection_reasons": hard, "pending_conditions": pending,
        "not_a_live_approval": True, "pool_snapshot": "2026-11-28"
    }


def recursive_loop(seed_equity_m: float, ltv: float, symbol="JAAA",
                   pool: Pool = Pool(), steps=20, enforce_capacity=True) -> dict:
    """Hypothetical recursive deposit-borrow-redeposit; ignores settlement friction."""
    c = ASSETS[symbol]
    if seed_equity_m <= 0 or ltv <= 0 or ltv > c.max_ltv:
        raise ValueError("bad leverage inputs")
    assets, debt, history = seed_equity_m, 0., []
    for n in range(steps):
        increment = max(0., ltv*assets - debt)
        if enforce_capacity:
            limit = min(pool.liquidity_m - debt,
                        pool.borrow_cap_m - pool.borrowed_m - debt,
                        pool.supply_m*pool.policy_target_utilization - pool.borrowed_m - debt)
            if c.cap_room_m is not None:
                limit = min(limit, c.cap_room_m-assets)
            increment = max(0., min(increment, limit))
        if increment < 1e-4: break
        debt += increment
        assets += increment
        history.append({"step":n+1, "collateral_m":assets, "debt_m":debt,
                        "ltv":debt/assets, "hf":health_factor(assets,debt,c.liquidation_threshold)})
    return {"asset":symbol, "equity_m":seed_equity_m, "collateral_m":assets,
            "debt_m":debt, "steps":history, "capacity_enforced":enforce_capacity}


def liquidation_stress(collateral_m: float, debt_m: float, threshold: float,
                       nav_shock: float, days_to_settle: int, borrow_apr_after: float,
                       mark_drift_daily: float, liquidator_cash_m: float,
                       discount: float, liquidator_eligible: bool) -> dict:
    """Illustrative economic takeout; NOT Aave's onchain liquidation procedure."""
    marked = collateral_m*(1+nav_shock)
    hf = health_factor(marked,debt_m,threshold)
    debt = debt_m*exp(borrow_apr_after*days_to_settle/365)
    assets = marked*(1+mark_drift_daily)**days_to_settle
    triggered = hf < 1.
    repay = min(debt, liquidator_cash_m, assets*(1-discount)) if triggered and liquidator_eligible else 0.
    seized = repay/(1-discount) if repay else 0.
    remaining_debt, remaining_assets = debt-repay, assets-seized
    return {"triggered":triggered, "health_factor_at_shock":hf,
            "repaid_m":repay, "remaining_debt_m":remaining_debt,
            "remaining_assets_m":remaining_assets,
            "economic_shortfall_m":max(0.,remaining_debt-remaining_assets*(1-discount)),
            "not_protocol_execution": True}


if __name__ == "__main__":
    cases = [Request("JAAA", 100, 80), Request("JAAA", 2, .8)]
    for req in cases:
        print(json.dumps(underwrite(req), indent=2, allow_nan=False))
