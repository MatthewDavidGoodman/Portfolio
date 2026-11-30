# BasisLayer — tokenized fixed-income financing model

Code supporting the UCLA Anderson MFE 2026 BasisLayer startup concept (Matthew Goodman and Frank Congran). The proposed product connects tokenized fixed-income investment access, institutional stablecoin financing, and collateral-risk operations.

This directory contains a **standalone, reproducible public extract** of the underwriting, recursive leverage and liquidation-sensitivity logic from the larger class research project. It is not a deployed trading product or an Aave integration.

## Run locally

Requires Python 3.10+ and uses only the standard library.

\`\`\`bash
cd projects/basislayer
python3 basislayer_model.py
python3 -m unittest discover -s tests -v
\`\`\`

The main example evaluates:

- $100m JAAA collateral / $80m RLUSD borrow → **REJECT** under dated pool-capacity and safety-policy assumptions.
- $2m JAAA collateral / $0.8m borrow → **CONDITIONAL**, subject to issuer and investor permissions, live caps and liquidation commitments.

Both are deterministic **offline scenarios**, not executable offers. Some historical inputs and LTV parameters come from November 2026 snapshots; borrowing-rate dynamics use an illustrative piecewise interest-rate model. JAAA 5.13% is a trailing reference yield, **not** a guaranteed return. Other collateral yields remain assumptions.

## Included methods

| Function | Purpose |
|---|---|
| \`underwrite\` | Economic, capacity, health-factor and eligibility checks |
| \`recursive_loop\` | Simulated deposit/borrow/redeposit sequence with optional market constraints |
| \`liquidation_stress\` | Simplified settlement delay, haircut and residual-shortfall sensitivity |
| \`borrow_apr\` | Illustrative Aave-style utilization kink |

This model cannot verify actual investor eligibility, active Horizon reserve caps, enforce liquidator service agreements, or execute onchain transactions. Its liquidation module is an economic proxy, **not** the real protocol close-factor or transfer-agent process. It cannot estimate default probabilities from the short NAV sample.

## Reference sources

- [Aave Horizon](https://aave.com/docs/aave-v3/horizon)
- [Aave V3 market data](https://aave.com/docs/aave-v3/markets/data)
- [Centrifuge investment products](https://invest.centrifuge.io/pools)
- [Aave governance and collateral risk reviews](https://governance.aave.com/)

**Academic prototype only.** No token issuance, financing, investment, or partnership claims.
