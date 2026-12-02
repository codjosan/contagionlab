from pathlib import Path
import json
from contagionlab.data import audit_dataset
root=Path(__file__).resolve().parents[1]
result=audit_dataset(root/'data')
print(json.dumps(result,indent=2))
if result['errors']:raise SystemExit(1)
print('DATA AUDIT PASSED')
