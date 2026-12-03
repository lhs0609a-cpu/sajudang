from pathlib import Path
import hashlib,json,os,shutil,sys
root=Path(__file__).resolve().parents[1]
base=Path(os.environ['LOCALAPPDATA'])/'sajudang-natal-depth-20261012-r2'
dest=base.parent/'sajudang-personal-signature-20261012-r1'
out=root/'output/personal-signature-20261012';out.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(root/'services/api'))
from quality_revision import source_fingerprint,web_fingerprint
assert source_fingerprint(base)=='b63361b732fa5ab6e3fc3ac40bc83636a93578d7ea123f1b451ea1aae4b3e342'
files=['services/api/engine/'+p for p in ['paid_signature.py','paid_decision_comparison.py','paid_decision_brief.py','decision_workbench.py','rule_reading.py','rule_journey.py','portrait_library.py','portrait_lived_reading.py','concrete_reading.py']]
files+=['apps/web/components/PaidDecisionWorkbench.tsx','apps/web/components/PaidSignatureReading.tsx','apps/web/styles/sharing.css','packages/shared-types/chart.ts']
assert not dest.exists()
shutil.copytree(base,dest,ignore=shutil.ignore_patterns('node_modules','.next*','.git','__pycache__','*.pyc','output','var','.pytest_cache','.env*'))
for name in files+['tests/test_paid_signature.py']:
 target=dest/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(root/name,target)
fingerprint=source_fingerprint(dest)
assert fingerprint==source_fingerprint(root),'Unaccounted source changes'
(dest/'seed/quality-source-web.json').write_text(json.dumps({'sha256':web_fingerprint(dest)}),encoding='utf-8')
m=dict(baseline=str(base),release=str(dest),fingerprint=fingerprint,files={n:hashlib.sha256((dest/n).read_bytes()).hexdigest() for n in files},
 rollback_api='registry.fly.io/sajudang-api:deployment-01M4QR7Q7P3PG247M9CBTQCJNZ',rollback_web='dpl_9o3DJEWUnGw9UyZhL5rU4q6eyUcy',web_changed=True)
(out/'release-manifest.json').write_text(json.dumps(m,indent=2),encoding='utf-8');print(json.dumps(m,indent=2),flush=True)
