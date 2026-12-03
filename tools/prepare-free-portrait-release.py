from pathlib import Path
import hashlib,json,os,shutil,sys
root=Path(__file__).resolve().parents[1]
base=Path(os.environ['LOCALAPPDATA'])/'sajudang-personal-signature-20261012-r1'
dest=base.parent/'sajudang-free-portrait-20261013-r4'
out=root/'output/free-portrait-20261013';out.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(root/'services/api'))
from quality_revision import source_fingerprint,web_fingerprint
assert source_fingerprint(base)=='421bbfdaa8b8d2c67d4dbbf93a1efd3d0ca8d9e1a00b4b307ff48db891c3bbf8'
files=['services/api/engine/'+p for p in ['free_portrait_reading.py','free_reading_brief.py','rule_consultation.py','rule_reading.py','rule_report.py','rule_journey.py']]
files+=['services/api/schemas/api.py','apps/web/components/FreeReadingDetail.tsx','apps/web/components/PaidDecisionWorkbench.tsx','apps/web/app/pay/page.tsx','apps/web/app/report/[id]/page.tsx','apps/web/styles/reading-priority.css','packages/shared-types/chart.ts']
assert not dest.exists()
shutil.copytree(base,dest,ignore=shutil.ignore_patterns('node_modules','.next*','.git','__pycache__','*.pyc','output','var','.pytest_cache','.env*'))
for name in files+['tests/test_free_portrait_reading.py','tests/test_free_reading_brief.py','tests/test_paid_signature.py']:
    target=dest/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(root/name,target)
fingerprint=source_fingerprint(dest)
assert fingerprint==source_fingerprint(root),'Unaccounted source changes'
(dest/'seed/quality-source-web.json').write_text(json.dumps({'sha256':web_fingerprint(dest)}),encoding='utf-8')
m=dict(baseline=str(base),release=str(dest),fingerprint=fingerprint,files={n:hashlib.sha256((dest/n).read_bytes()).hexdigest() for n in files},rollback_api='registry.fly.io/sajudang-api:deployment-01M4QSHZDM8HSR8NP3B7ZQ8TP4',rollback_web='dpl_Cjf2z8TVYjPxcCXYYbpFVAC9Cubb',web_changed=True)
(out/'release-manifest.json').write_text(json.dumps(m,indent=2),encoding='utf-8');print(json.dumps(m,indent=2))
