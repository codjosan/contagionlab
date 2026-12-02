# Engineering Specification — ContagionLab

## Mission

Develop a deterministically reproducible systemic counterparty-risk simulator for a multi-institution derivatives and secured-funding network. Model bilateral exposures, collateral eligibility/haircuts, variation-margin (VM) calls, liquidity drains, creditor priority, close-out netting by enforceable netting set, default propagation, fire sales, and recovery. Produce network-level scenario risk metrics with complete attribution and audit trails.

## Technical Scope

Network clearing is a nonlinear fixed-point problem. A default reduces counterparties' recoveries, which induces additional liquidity demands and asset sales, lowering collateral value and potentially triggering cascading defaults. Credit and liquidity losses must not be conflated. Bilateral claims must not be double-counted, and circular obligations require convergence, stability, and conservation checks.

## Data Schema

Synthetic dataset containing institutions, contracts, collateral assets, holdings, and scenario shocks. Amounts are denominated in USD; underlying prices and shocks are dimensionless.

- `institutions.csv`: ID, sector, jurisdiction, cash, capital, deposits, liquid assets, credit line, leverage limit.
- `contracts.csv`: payer/receiver, gross due, maturity, netting-set ID, collateral amount/asset, and margin-period days.
- `assets.csv`: asset-class, price, liquidation depth, haircut, and price-impact coefficient.
- `holdings.csv`: unencumbered asset notionals by institution (encumbrance must be tracked dynamically during simulation).
- `scenarios.csv`: shock IDs/groups, per-asset price moves, cash withdrawals, credit write-down stress, depth multiplier, and seed defaults.

## Engineering Rules & Invariants

1. **No manufactured money:** Ledger postings reconcile for every scenario and settlement step; claims cannot exceed contractually permitted amounts.
2. **No reused collateral:** An asset unit may not simultaneously satisfy two margin calls unless explicit rehypothecation and ownership transfers are modeled.
3. **Netting scope:** Only legally enforceable claims within the *same* counterparties and netting set may be netted; do not use a global all-to-all subtraction.
4. **Creditor priority:** Secured recovery precedes unsecured distribution, with explicit residual/deficiency accounting.
5. **Predictable fallback:** Non-convergent fire-sale or cascade iterations must report failure and produce a conservative, documented fallback rather than a silent approximation.
6. **Non-negativity:** No negative assets, payments, recoveries, or collateral availability.
7. **Determinism:** Identical inputs must yield identical states and hash-chained audit logs irrespective of dictionary iteration order.
8. **Out-of-sample discipline:** Calibrate parameters on base and development groups before evaluating held-out stress groups.
9. **Accounting clarity:** Document bankruptcy and settlement conventions, distinguishing economic mark-to-market losses, realized cash losses, and gross shortfall.
10. **Offline testbed:** This repository is a synthetic research testbed, not regulatory capital software.

## Implementation Deliverables

- Implement the nine candidate methods across `candidate_clearing.py`, `candidate_liquidity.py`, and `candidate_contagion.py`.
- Document claim and collateral data contracts, unit conventions, and state transitions.
- Author comprehensive unit and invariant tests covering cyclic networks, simultaneous defaults, zero-liquidity markets, inconsistent pledged assets, settlement conservation, numerical tolerances, multiple margin periods, and event-chain tampering.
- Execute the full 192-scenario suite (`outputs/candidate/scenario_metrics.csv` and `outputs/candidate/summary.json`) with loss decomposition, tail metrics, uncertainty intervals, and a technical report (`REPORT.md`).
