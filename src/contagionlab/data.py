import csv, json
from pathlib import Path
from .models import Institution, Contract, Asset, Holding, Shock


def rows(path):
    with Path(path).open(newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def load_dataset(root='data'):
    r = Path(root)
    institutions = {x['id']: Institution(x['id'],x['sector'],x['country'],float(x['cash']),float(x['capital']),float(x['deposits']),float(x['liquid_assets']),float(x['credit_line']),float(x['leverage_limit'])) for x in rows(r/'institutions.csv')}
    contracts = [Contract(x['id'],x['payer'],x['receiver'],float(x['gross_due']),int(x['maturity_day']),x['netting_set'],float(x['collateral_pledged']),x['collateral_asset'],int(x['margin_period_days'])) for x in rows(r/'contracts.csv')]
    assets = {x['id']:Asset(x['id'],x['asset_class'],float(x['price']),float(x['depth_usd']),float(x['haircut']),float(x['liquidation_impact'])) for x in rows(r/'assets.csv')}
    holdings=[Holding(x['institution'],x['asset'],float(x['notional'])) for x in rows(r/'holdings.csv')]
    scenarios=[]
    for x in rows(r/'scenarios.csv'):
        scenarios.append(Shock(x['id'],x['group'],json.loads(x['price_moves']),float(x['cash_outflow_fraction']),float(x['counterparty_writedown']),float(x['depth_multiplier']),x['seed_default'] or None))
    return institutions,contracts,assets,holdings,scenarios


def audit_dataset(root='data'):
    I,C,A,H,S=load_dataset(root)
    errors=[]
    for c in C:
        if c.payer not in I or c.receiver not in I or c.payer==c.receiver:
            errors.append('invalid counterparties: '+c.id)
        if c.collateral_asset not in A or min(c.gross_due,c.collateral_pledged)<0:
            errors.append('invalid contract: '+c.id)
    for h in H:
        if h.institution not in I or h.asset not in A or h.notional<0:
            errors.append('invalid holding: '+str(h))
    for s in S:
        if s.seed_default and s.seed_default not in I:
            errors.append('invalid seed default: '+s.id)
        if any(a not in A for a in s.price_moves):
            errors.append('invalid shock asset: '+s.id)
    if len(set(c.id for c in C))!=len(C):
        errors.append('duplicate contract identifiers')
    if len(set(s.id for s in S))!=len(S):
        errors.append('duplicate scenario identifiers')
    return {'institutions':len(I),'contracts':len(C),'assets':len(A),'holdings':len(H),'scenarios':len(S),'errors':errors}
