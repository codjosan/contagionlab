"""Intentionally simplified transparent reference, *not* a solution to the challenge.

Assumptions: one maturity, no cross-netting, no collateral reuse or rehypothecation,
no liquidity spiral, no maturity mismatch, no regulatory risk weights. The model
uses an Eisenberg-Noe-style fixed point as a baseline only. All numbers in USD.
"""
from collections import defaultdict
from .models import PaymentResult, CascadeResult


def bilateral_matrix(institutions, contracts, asset_haircuts=None):
    """Return liabilities payer->receiver net of *contract-local* locked collateral."""
    ids=sorted(institutions)
    matrix={i:{j:0.0 for j in ids} for i in ids}
    for c in contracts:
        h = (asset_haircuts or {}).get(c.collateral_asset, 0.0)
        effective_collateral=min(c.gross_due,c.collateral_pledged*max(0.0,1.0-h))
        matrix[c.payer][c.receiver]+=max(0.0,c.gross_due-effective_collateral)
    return matrix


def naive_payments(institutions, liabilities, external_resources, forced_defaults=(), tol=1e-7, max_iter=1000):
    """Greatest fixed point of limited-liability proportional payments.

    This is a reference heuristic and does not handle collateral priority,
    settlement cutoffs, cascading liquidity effects or close-out netting.
    """
    ids=sorted(institutions)
    total={i:sum(liabilities[i].values()) for i in ids}
    payments=dict(total)
    forced=set(forced_defaults)
    for iteration in range(1,max_iter+1):
        incoming={i:0.0 for i in ids}
        for debtor in ids:
            if total[debtor]>0:
                for creditor,face in liabilities[debtor].items():
                    incoming[creditor]+=payments[debtor]*face/total[debtor]
        updated={}
        for i in ids:
            budget=max(0.0,external_resources[i]+incoming[i])
            if i in forced:
                budget=0.0
            updated[i]=min(total[i],budget)
        delta=max((abs(updated[i]-payments[i]) for i in ids),default=0.0)
        payments=updated
        if delta<=tol:
            return payments,iteration,True
    return payments,max_iter,False


def evaluate_scenario(institutions,contracts,assets,holdings,scenario):
    prices={a:1+min(0.0,max(-0.95,scenario.price_moves.get(a,0.0))) for a in assets}
    haircuts={a:assets[a].haircut for a in assets}
    liabilities=bilateral_matrix(institutions,contracts,haircuts)
    mark_loss={i:0.0 for i in institutions}
    for h in holdings:
        mark_loss[h.institution]+=h.notional*(1-prices[h.asset])
    external={}
    for i,institution in institutions.items():
        outflow=institution.deposits*scenario.cash_outflow_fraction
        external[i]=max(0.0,institution.cash+institution.liquid_assets+institution.capital-mark_loss[i]-outflow)
    forced=[scenario.seed_default] if scenario.seed_default else []
    payments,it,converged=naive_payments(institutions,liabilities,external,forced)
    totals={i:sum(liabilities[i].values()) for i in institutions}
    defaults=sorted(i for i in institutions if totals[i]>1e-8 and payments[i]+1e-6<totals[i])
    if scenario.seed_default and scenario.seed_default not in defaults:
        defaults.append(scenario.seed_default); defaults.sort()
    errs=[]
    for i in institutions:
        if payments[i]<-1e-8 or payments[i]>totals[i]+1e-6:
            errs.append('payment bounds: '+i)
    shortfall=sum(max(0.0,totals[i]-payments[i]) for i in institutions)
    return CascadeResult(scenario.id,it,converged,forced,defaults,payments,mark_loss,{},
                         sorted(set(defaults)-set(forced)),errs,shortfall)


def evaluate_dataset(data):
    I,C,A,H,S=data
    return [evaluate_scenario(I,C,A,H,s) for s in S]
