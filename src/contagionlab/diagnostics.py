from collections import defaultdict
import math, statistics, hashlib, json


def degree_centrality(institutions,contracts):
    neighbors={i:set() for i in institutions}
    for c in contracts:
        neighbors[c.payer].add(c.receiver)
        neighbors[c.receiver].add(c.payer)
    return {i:len(neighbors[i]) for i in sorted(neighbors)}


def weighted_exposure(institutions,contracts):
    out={i:0.0 for i in institutions}
    incoming={i:0.0 for i in institutions}
    for c in contracts:
        out[c.payer]+=c.gross_due
        incoming[c.receiver]+=c.gross_due
    return {i:{'gross_out':out[i],'gross_in':incoming[i], 'net':incoming[i]-out[i]} for i in sorted(institutions)}


def hhi(exposures):
    values=[max(0.0,float(x)) for x in exposures]
    total=sum(values)
    return sum((x/total)**2 for x in values) if total else 0.0


def quantile(values,p):
    if not values: return 0.0
    seq=sorted(values)
    pos=(len(seq)-1)*p
    lo=int(math.floor(pos)); hi=int(math.ceil(pos))
    return seq[lo]+(seq[hi]-seq[lo])*(pos-lo)


def scenario_summary(results, scenarios):
    lookup={s.id:s for s in scenarios}
    out={}
    for group in sorted(set(s.group for s in scenarios)):
        group_results=[r for r in results if lookup[r.scenario_id].group==group]
        losses=[r.total_shortfall for r in group_results]
        out[group]={
            'scenarios':len(group_results),
            'mean_shortfall_usd':round(statistics.mean(losses),2) if losses else 0.0,
            'p95_shortfall_usd':round(quantile(losses,.95),2),
            'max_defaults':max((len(r.terminal_defaults) for r in group_results),default=0),
            'nonconverged':sum(not r.converged for r in group_results)
        }
    return out


def audit_hash(previous, sequence, payload):
    raw=json.dumps({'prev':previous,'seq':sequence,'payload':payload},sort_keys=True,separators=(',',':'))
    return hashlib.sha256(raw.encode('utf8')).hexdigest()


def audit_events(events):
    prev='GENESIS'
    for index,event in enumerate(events):
        if event.get('sequence')!=index:
            return False,index,'nonconsecutive sequence'
        expected=audit_hash(prev,index,event['payload'])
        if event.get('hash')!=expected:
            return False,index,'hash mismatch'
        prev=expected
    return True,len(events),'ok'
