# ContagionLab — Counterparty Credit, Collateral, and Default Cascades

An offline quantitative research and simulation framework for modeling systemic counterparty credit risk, collateralized clearing, liquidity spirals, and default contagion across a synthetic multi-institution derivatives and secured-funding network.

- **Runtime:** Python 3.10+ (standard library only; zero external dependencies)
- **Dataset:** Fully synthetic network of 72 institutions, 35 collateral assets, 760 bilateral contracts, 1,095 asset holdings, and 192 stress scenarios across 8 scenario groups

---

## Project Overview

ContagionLab simulates how idiosyncratic shocks, asset price drops, deposit outflows, and initial defaults propagate through a financial network:

1. **Close-Out Netting & Priority Clearing (`src/contagionlab/candidate_clearing.py`):** Enforces netting-set-scoped close-out calculations, separates secured collateral recovery from unsecured creditor claims, and solves deterministic settlement with strict conservation checks.
2. **Collateral & Fire-Sale Liquidity (`src/contagionlab/candidate_liquidity.py`):** Evaluates variation-margin calls under stressed prices and margin periods, allocates eligible collateral and credit lines without double-pledging, and simulates endogenous depth-dependent fire-sale price impact.
3. **Integrated Contagion & Audit Trail (`src/contagionlab/candidate_contagion.py`):** Couples clearing and liquidity feedback into a deterministic fixed-point cascade engine with cycle detection, conservative fallbacks, loss attribution, and SHA-256 hash-chained event replay.
4. **Transparent Reference Baseline (`src/contagionlab/reference.py`):** Provides an Eisenberg-Noe-style proportional payment baseline (`outputs/baseline/`) for comparison against full collateralized clearing and liquidity feedback.

---

## Repository Structure

```text
contagionlab/
├── README.md                              # Project documentation, CLI commands, and test guide
├── CHALLENGE.md                           # Quantitative engineering specification and invariants
├── REPORT_TEMPLATE.md                     # Structured template for final study analysis
├── data/
│   ├── institutions.csv                   # 72 institutions (sector, country, cash, capital, deposits, credit lines)
│   ├── assets.csv                         # 35 collateral assets (class, price, depth, haircut, price impact)
│   ├── contracts.csv                      # 760 bilateral contracts (payer, receiver, netting set, pledged collateral)
│   ├── holdings.csv                       # 1,095 institutional unencumbered asset positions
│   ├── scenarios.csv                      # 192 stress shocks across 8 scenario groups
│   └── manifest.json                      # Dataset seed, counts, and unit metadata
├── src/contagionlab/
│   ├── __init__.py                        # Package metadata
│   ├── models.py                          # Typed dataclasses (Institution, Contract, Asset, Holding, Shock, Results)
│   ├── data.py                            # Dataset loader and integrity auditor
│   ├── diagnostics.py                     # Centrality, exposure concentration (HHI), quantiles, and SHA-256 audit chain
│   ├── reference.py                       # Simplified proportional-payment baseline solver
│   ├── candidate_clearing.py              # Candidate close-out netting and priority clearing engine
│   ├── candidate_liquidity.py             # Candidate margin allocation, funding, and fire-sale engine
│   └── candidate_contagion.py             # Candidate multi-round contagion, attribution, and replay engine
├── scripts/
│   ├── audit_data.py                      # Validates dataset schema, referential integrity, and bounds
│   ├── generate_data.py                   # Deterministic synthetic dataset generator (seed 20261125)
│   ├── run_reference.py                   # Evaluates all 192 scenarios using the reference baseline
│   ├── run_candidate.py                   # Executes the candidate contagion engine on a sample scenario
│   ├── check_acceptance.py                # Verifies candidate module interfaces are implemented
│   └── run_tests.py                       # Discovers and executes the unit test suite
├── tests/
│   ├── test_data.py                       # Dataset integrity and bilateral matrix tests
│   ├── test_diagnostics.py                # Network metrics, quantile, and audit hash-chain tests
│   └── test_reference.py                  # Reference solver conservation and reproducibility tests
└── outputs/
    └── baseline/
        ├── scenario_metrics.csv           # Per-scenario baseline iterations, defaults, and shortfalls
        └── summary.json                   # Group-level baseline summary statistics
```

---

## Script Commands

Run all commands from the repository root (`contagionlab/`) with `src` on `PYTHONPATH`:

### 1. Configure `PYTHONPATH`

```bash
# macOS / Linux
export PYTHONPATH=src

# Windows PowerShell
$env:PYTHONPATH="src"
```

### 2. Audit the Dataset

Verify entity counts, referential integrity, non-negativity, and scenario shock bounds:

```bash
python scripts/audit_data.py
```

### 3. Run the Reference Baseline

Evaluate all 192 scenarios with the simplified proportional-payment baseline and regenerate `outputs/baseline/summary.json` and `outputs/baseline/scenario_metrics.csv`:

```bash
python scripts/run_reference.py
```

### 4. Check Candidate Module Interfaces

Verify whether the nine methods across `CandidateClearingEngine`, `CandidateLiquidityEngine`, and `CandidateContagionEngine` have been implemented (returns `INCOMPLETE` with exit code `2` until the candidate stubs are completed):

```bash
python scripts/check_acceptance.py
```

### 5. Run the Candidate Engine

Execute the candidate contagion engine on the initial scenario once implemented:

```bash
python scripts/run_candidate.py
```

### 6. Regenerate Synthetic Data (Optional)

Recreate the deterministic synthetic CSV files and `data/manifest.json`:

```bash
python scripts/generate_data.py --out data
```

---

## Running Tests

Execute the full unit test suite (39 tests covering dataset integrity, network diagnostics, SHA-256 audit verification, and reference solver behavior):

```bash
python scripts/run_tests.py
```

Alternatively, invoke `unittest` directly:

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```
