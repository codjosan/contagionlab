"""Stage 2: collateral and liquidity module; no use of future scenario information."""

class CandidateLiquidityEngine:
    def __init__(self, institutions, assets, holdings):
        self.institutions=institutions
        self.assets=assets
        self.holdings=holdings

    def meet_margin_calls(self, calls, shock, available_collateral):
        raise NotImplementedError('implement asset eligibility, substitution, haircut and allocation')

    def fire_sale_feedback(self, liquidations, shock):
        raise NotImplementedError('implement bounded endogenous price impact and iterative clearing')

    def optimal_funding_plan(self, margin_calls, facility_limits, eligible_holdings):
        raise NotImplementedError('implement deterministic liquidity allocation subject to constraints')
