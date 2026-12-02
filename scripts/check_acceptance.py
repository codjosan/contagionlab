from pathlib import Path
import json,sys
from contagionlab.data import load_dataset
from contagionlab.candidate_clearing import CandidateClearingEngine
from contagionlab.candidate_liquidity import CandidateLiquidityEngine
from contagionlab.candidate_contagion import CandidateContagionEngine
root=Path(__file__).resolve().parents[1]
I,C,A,H,S=load_dataset(root/'data')
clearing=CandidateClearingEngine(I,C,A)
liquidity=CandidateLiquidityEngine(I,A,H)
engine=CandidateContagionEngine((I,C,A,H,S),clearing,liquidity)
checks=[('closeout',lambda:clearing.calculate_closeout(S[0])),
('settlement',lambda:clearing.settle({},[],[])),
('clearing invariants',lambda:clearing.invariants({})),
('margin allocation',lambda:liquidity.meet_margin_calls({},S[0],{})),
('fire sale',lambda:liquidity.fire_sale_feedback({},S[0])),
('funding plan',lambda:liquidity.optimal_funding_plan({}, {}, {})),
('cascade',lambda:engine.run_scenario(S[0])),
('attribution',lambda:engine.attribute_losses({})),
('audit replay',lambda:engine.replay_and_verify([]))]
results=[]
for label,func in checks:
    try:
        response=func()
        ok=response is not None
        results.append({'check':label,'implemented':ok,'note':'no exception' if ok else 'returned None'})
    except NotImplementedError as e:
        results.append({'check':label,'implemented':False,'note':str(e)})
    except Exception as e:
        results.append({'check':label,'implemented':False,'note':type(e).__name__+': '+str(e)})
complete=all(x['implemented'] for x in results)
print(json.dumps({'status':'PASS_INTERFACE_ONLY' if complete else 'INCOMPLETE','checks':results},indent=2))
if not complete:sys.exit(2)
