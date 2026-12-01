# BasisLayer — tokenized fixed-income financing model

Code supporting the UCLA Anderson MFE 2026 BasisLayer startup concept (Matthew Goodman and Frank Congran). The proposed product connects tokenized fixed-income investment access, institutional stablecoin financing, and collateral-risk operations.

This directory contains a **standalone, reproducible public extract** of the underwriting, recursive leverage and liquidation-sensitivity logic from the larger class research project. It is not a deployed trading product or an Aave integration.

## Run locally

Requires Python 3.10+ and uses only the standard library.

```bash
cd projects/basislayer
python3 basislayer_model.py
python3 pricing_scenarios.py
python3 -m unittest discover -s tests -v
```

The main example evaluates:

- $100m JAAA collateral / $80m RLUSD borrow → **REJECT** under dated pool-capacity and safety-policy assumptions.
- $2m JAAA collateral / $0.8m borrow (40% LTV) → **CONDITIONAL** conservative pilot, subject to permissions and capacity.
- $2m JAAA collateral / $1.2m borrow (60% LTV) → **CONDITIONAL** midpoint; initial health factor ~1.48. This is not an executed loan.

Both are deterministic **offline scenarios**, not executable offers. Some historical inputs and LTV parameters come from November 2026 snapshots; borrowing-rate dynamics use an illustrative piecewise interest-rate model. JAAA 5.13% is a trailing reference yield, **not** a guaranteed return. Other collateral yields remain assumptions.

## Included methods

| Function | Purpose |
|---|---|
| `underwrite` | Economic, capacity, health-factor and eligibility checks |
| `recursive_loop` | Simulated deposit/borrow/redeposit sequence with optional market constraints |
| `liquidation_stress` | Simplified settlement delay, haircut and residual-shortfall sensitivity |
| `borrow_apr` | Illustrative Aave-style utilization kink |

This model cannot verify actual investor eligibility, active Horizon reserve caps, enforce liquidator service agreements, or execute onchain transactions. Its liquidation module is an economic proxy, **not** the real protocol close-factor or transfer-agent process. It cannot estimate default probabilities from the short NAV sample.

## Reference sources

- [Aave Horizon](https://aave.com/docs/aave-v3/horizon)
- [Aave V3 market data](https://aave.com/docs/aave-v3/markets/data)
- [Centrifuge investment products](https://invest.centrifuge.io/pools)
- [Aave governance and collateral risk reviews](https://governance.aave.com/)

**Academic prototype only.** No token issuance, financing, investment, or partnership claims.

## Fixed-income leverage pricing: original hypothesis versus JAAA

The separate `pricing_scenarios.py` module uses explicit one-year **constant-rate assumptions** and keeps two paying parties separate:

| Illustration | Gross ROE | Borrower-net ROE after a 15bp collateral fee | Combined surplus after issuer's separate 10bp fee |
|---|---:|---:|---:|
| Hypothetical 7% asset, 80% debt at 3% | 23.00% | 22.25% | 21.75% |
| Same hypothetical at 3.5% debt | 21.00% | 20.25% | 19.75% |
| JAAA trailing 5.13% assumed to persist, 40% debt at 3.5% | 6.22% | 5.97% | 5.80% |
| Same JAAA assumptions, 60% debt at 3.5% | 7.58% | **7.20%** | 6.95% |
| Same JAAA assumptions, 80% debt at 3.5% | 11.65% | 10.90% | 10.40% |

At 40%, 60%, and 80% JAAA LTV, model initial health factors are approximately 2.23, 1.48, and 1.11 (assuming an 89% liquidation threshold). The 80% scenario fails the prototype’s internal 1.15 minimum health-factor policy. All quotes are constant-rate scenarios, and 60% has not received live permission, capacity or liquidator approval.

The 7%-yield asset **has not been identified or approved** for 80% collateralized borrowing. No high-return case is an executable offer. The 5.13% JAAA figure is a trailing observed APY, not a promised future yield. Neither the old model nor this pricing appendix validates a historical investment backtest.
