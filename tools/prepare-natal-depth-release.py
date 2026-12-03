from pathlib import Path
import hashlib,json,os,shutil,sys
root=Path(__file__).resolve().parents[1]
base=Path(os.environ['LOCALAPPDATA'])/'sajudang-decision-workbench-20261012-r3'
dest=base.parent/'sajudang-natal-depth-20261012-r2'
out=root/'output/natal-depth-20261012';out.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(root/'services/api'))
from quality_revision import source_fingerprint,web_fingerprint
assert source_fingerprint(base)=='164296188d0e574b1286de478e285ed6e1bbc4ef4cb67afa085d16cbb5bc3363'
files=['services/api/engine/'+p for p in ['paid_natal_depth.py','paid_chart_thesis.py','paid_decision_brief.py','decision_workbench.py','rule_reading.py']]
files+=['apps/web/components/PaidDecisionWorkbench.tsx','apps/web/styles/sharing.css','packages/shared-types/chart.ts']
assert not dest.exists()
shutil.copytree(base,dest,ignore=shutil.ignore_patterns('node_modules','.next*','.git','__pycache__','*.pyc','output','var','.pytest_cache','.env*'))
for name in files+['tests/test_paid_natal_depth.py']:
 target=dest/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(root/name,target)
fingerprint=source_fingerprint(dest)
assert fingerprint==source_fingerprint(root),'Unaccounted source changes'
(dest/'seed/quality-source-web.json').write_text(json.dumps({'sha256':web_fingerprint(dest)}),encoding='utf-8')
m=dict(baseline=str(base),release=str(dest),fingerprint=fingerprint,files={n:hashlib.sha256((dest/n).read_bytes()).hexdigest() for n in files},
 rollback_api='registry.fly.io/sajudang-api:deployment-01M4QM26GAX3Y75KT0R1PM0SZ5',rollback_web='dpl_BpJTnQ87z3btfsB5XsWVkKcP5aa3',web_changed=True)
(out/'release-manifest.json').write_text(json.dumps(m,indent=2),encoding='utf-8');print(json.dumps(m,indent=2),flush=True)
