from pathlib import Path
import json,csv
from contagionlab.data import load_dataset
from contagionlab.reference import evaluate_dataset
from contagionlab.diagnostics import scenario_summary,degree_centrality,weighted_exposure
root=Path(__file__).resolve().parents[1]
data=load_dataset(root/'data')
result=evaluate_dataset(data)
summary=scenario_summary(result,data[-1])
summary['total_scenarios']=len(result)
summary['all_converged']=all(r.converged for r in result)
summary['max_shortfall_usd']=round(max(r.total_shortfall for r in result),2)
summary['max_terminal_defaults']=max(len(r.terminal_defaults) for r in result)
summary['reference_only']=True
out=root/'outputs'/'baseline';out.mkdir(parents=True,exist_ok=True)
(out/'summary.json').write_text(json.dumps(summary,indent=2),encoding='utf8')
with (out/'scenario_metrics.csv').open('w',newline='',encoding='utf8') as f:
    w=csv.DictWriter(f,fieldnames=['scenario_id','iterations','converged','defaults','new_defaults','shortfall_usd','invariant_errors'])
    w.writeheader()
    for r in result:
        w.writerow({'scenario_id':r.scenario_id,'iterations':r.iterations,'converged':int(r.converged),
                    'defaults':len(r.terminal_defaults),'new_defaults':len(r.additional_defaults),
                    'shortfall_usd':round(r.total_shortfall,2),'invariant_errors':len(r.invariant_errors)})
print(json.dumps(summary,indent=2))
