from pathlib import Path
import hashlib,json,os,shutil,sys
root=Path(__file__).resolve().parents[1]
base=Path(os.environ['LOCALAPPDATA'])/'sajudang-chart-sharing-20261012-r3'
dest=base.parent/'sajudang-decision-workbench-20261012-r3'
out=root/'output/decision-workbench-20261012';out.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(root/'services/api'))
from quality_revision import source_fingerprint,web_fingerprint
assert source_fingerprint(base)=='21792282db14554d923ece038e67d14900e04afbb260e3a59f238f91c4609193'
files=['services/api/'+p for p in ['engine/decision_workbench.py','engine/paid_decision_brief.py','engine/rule_report.py','engine/rule_reading.py','engine/rule_journey.py','schemas/api.py']]
files+=['apps/web/'+p for p in ['components/PaidDecisionWorkbench.tsx','app/report/[id]/page.tsx','styles/sharing.css']]+['packages/shared-types/chart.ts']
assert not dest.exists()
shutil.copytree(base,dest,ignore=shutil.ignore_patterns('node_modules','.next*','.git','__pycache__','*.pyc','output','var','.pytest_cache','.env*'))
for name in files+['tests/test_decision_workbench.py']:
 target=dest/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(root/name,target)
assert source_fingerprint(dest)==source_fingerprint(root),'Unaccounted source changes'
(dest/'seed/quality-source-web.json').write_text(json.dumps({'sha256':web_fingerprint(dest)}),encoding='utf-8')
m=dict(baseline=str(base),release=str(dest),fingerprint=source_fingerprint(dest),files={n:hashlib.sha256((dest/n).read_bytes()).hexdigest() for n in files},
 rollback_api='registry.fly.io/sajudang-api:deployment-01M4QFPVXBQTP0KH2RKXCP93K3',rollback_web='dpl_5PhVVEATU4BvVRBhB7SweNCe7s1V',web_changed=True)
(out/'release-manifest.json').write_text(json.dumps(m,indent=2),encoding='utf-8');print(json.dumps(m,indent=2))
