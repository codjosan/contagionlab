from dataclasses import dataclass, asdict
from typing import Optional
from decimal import Decimal

@dataclass(frozen=True)
class Institution:
    id: str
    sector: str
    country: str
    cash: float
    capital: float
    deposits: float
    liquid_assets: float
    credit_line: float
    leverage_limit: float

@dataclass(frozen=True)
class Contract:
    id: str
    payer: str
    receiver: str
    gross_due: float
    maturity_day: int
    netting_set: str
    collateral_pledged: float
    collateral_asset: str
    margin_period_days: int

@dataclass(frozen=True)
class Asset:
    id: str
    asset_class: str
    price: float
    depth_usd: float
    haircut: float
    liquidation_impact: float

@dataclass(frozen=True)
class Holding:
    institution: str
    asset: str
    notional: float

@dataclass(frozen=True)
class Shock:
    id: str
    group: str
    price_moves: dict
    cash_outflow_fraction: float
    counterparty_writedown: float
    depth_multiplier: float
    seed_default: Optional[str]

@dataclass
class PaymentResult:
    institution: str
    obligation: float
    payment: float
    recovery: float
    defaulted: bool
    residual: float

@dataclass
class CascadeResult:
    scenario_id: str
    iterations: int
    converged: bool
    initial_defaults: list
    terminal_defaults: list
    payments: dict
    loss_by_institution: dict
    fire_sale_by_asset: dict
    additional_defaults: list
    invariant_errors: list
    total_shortfall: float
