"""Deterministic synthetic data generator. Not a source of candidate solution logic."""
import csv, json, random, math, argparse
from pathlib import Path

SEED=20261125
SECTORS=['BANK','BROKER','FUND','MARKET_MAKER','CLEARING','STABLECOIN_ISSUER']
COUNTRIES=['US','GB','SG','CH','AE','JP']
ASSET_CLASSES=['SOVEREIGN','IG_CREDIT','HY_CREDIT','BTC','ETH','STABLE','EQUITY']

def dump(path,rows,fields):
    with path.open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)

def main():
    p=argparse.ArgumentParser();p.add_argument('--out',default='data');args=p.parse_args()
    out=Path(args.out);out.mkdir(parents=True,exist_ok=True)
    rng=random.Random(SEED)
    n=72
    inst=[]
    for i in range(n):
        wealth=rng.uniform(4e7,3.5e8)
        inst.append({'id':f'CP{i:03d}','sector':SECTORS[i%len(SECTORS)],'country':COUNTRIES[(i//3)%len(COUNTRIES)],
                     'cash':round(wealth*.21,2),'capital':round(wealth*.37,2),'deposits':round(wealth*.46,2),
                     'liquid_assets':round(wealth*.42,2),'credit_line':round(wealth*.33,2),
                     'leverage_limit':round(rng.uniform(2,8),2)})
    assets=[]
    for j in range(35):
        asset_class=ASSET_CLASSES[j%len(ASSET_CLASSES)]
        hair={'SOVEREIGN':.02,'IG_CREDIT':.06,'HY_CREDIT':.25,'BTC':.2,'ETH':.25,'STABLE':.03,'EQUITY':.15}[asset_class]
        assets.append({'id':f'A{j:03d}','asset_class':asset_class,'price':round(rng.uniform(5,200),4),
                       'depth_usd':round(rng.uniform(1.5e7,2e8),2),'haircut':hair,
                       'liquidation_impact':round(rng.uniform(.008,.09),5)})
    contracts=[]
    for k in range(760):
        payer=rng.randrange(n);rec=rng.randrange(n-1)
        if rec>=payer:rec+=1
        amount=round(rng.uniform(.2e6,12e6)*(1.5 if payer<10 else 1),2)
        coll=round(amount*rng.uniform(.04,.86),2)
        contracts.append({'id':f'CTR{k:05d}','payer':f'CP{payer:03d}','receiver':f'CP{rec:03d}',
                          'gross_due':amount,'maturity_day':rng.choice([1,2,3,5,7,14,30]),
                          'netting_set':f'NS{min(payer,rec):03d}_{max(payer,rec):03d}_{rng.randrange(3)}',
                          'collateral_pledged':coll,'collateral_asset':rng.choice(assets)['id'],
                          'margin_period_days':rng.choice([1,2,5,10])})
    holdings=[]
    for i in range(n):
        picks=rng.sample(assets,k=rng.randint(10,20))
        for a in picks:
            holdings.append({'institution':f'CP{i:03d}','asset':a['id'],'notional':round(rng.uniform(.15e6,7e6),2)})
    scenarios=[]
    groups=['BASE','EQUITY_CRASH','CRYPTO_CRASH','SOVEREIGN_STRESS','LIQUIDITY_RUN','WRONG_WAY','JOINT_DEFAULT','RECOVERY']
    for k in range(192):
        group=groups[k%len(groups)]
        move={}
        for a in assets:
            category=a['asset_class']
            intensity={'BASE':.008,'EQUITY_CRASH':(.27 if category=='EQUITY' else .035),
                       'CRYPTO_CRASH':(.4 if category in ('BTC','ETH') else .04),
                       'SOVEREIGN_STRESS':(.14 if category=='SOVEREIGN' else .09),
                       'LIQUIDITY_RUN':.06,'WRONG_WAY':(.34 if category in ('HY_CREDIT','STABLE') else .07),
                       'JOINT_DEFAULT':.1,'RECOVERY':.02}[group]
            move[a['id']]=round(-max(0,rng.gauss(intensity,intensity*.33)),5)
        outflow={'BASE':.02,'EQUITY_CRASH':.08,'CRYPTO_CRASH':.1,'SOVEREIGN_STRESS':.12,
                 'LIQUIDITY_RUN':.35,'WRONG_WAY':.18,'JOINT_DEFAULT':.2,'RECOVERY':.03}[group]
        seed=(f'CP{rng.randrange(0,12):03d}' if group in ('JOINT_DEFAULT','WRONG_WAY') else '')
        scenarios.append({'id':f'SC{k:04d}','group':group,'price_moves':json.dumps(move,sort_keys=True,separators=(',',':')),
                          'cash_outflow_fraction':round(outflow*rng.uniform(.82,1.18),5),
                          'counterparty_writedown':round(rng.uniform(.03,.16),5),
                          'depth_multiplier':(.15 if group=='LIQUIDITY_RUN' else round(rng.uniform(.35,1),4)),
                          'seed_default':seed})
    dump(out/'institutions.csv',inst,list(inst[0]))
    dump(out/'assets.csv',assets,list(assets[0]))
    dump(out/'contracts.csv',contracts,list(contracts[0]))
    dump(out/'holdings.csv',holdings,list(holdings[0]))
    dump(out/'scenarios.csv',scenarios,list(scenarios[0]))
    manifest={'seed':SEED,'synthetic':True,'institutions':len(inst),'assets':len(assets),'contracts':len(contracts),
              'holdings':len(holdings),'scenarios':len(scenarios),'groups':groups,
              'units':'USD nominal','scenario_label_usage':'reporting only; no target-derived rules'}
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
    print(json.dumps(manifest,indent=2))
if __name__=='__main__':main()
