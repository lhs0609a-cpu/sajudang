"""Freeze tested changes over the last deployed source without unrelated edits."""
from pathlib import Path
import os, shutil, sys, json, hashlib
root=Path(__file__).resolve().parents[1]
base=Path(os.environ['LOCALAPPDATA'])/'sajudang-free-editorial-20261012-r1'
dst=base.parent/'sajudang-paid-value-20261012-r3'
files=['services/api/engine/'+n+'.py' for n in ('paid_decision_brief','paid_period_comparison','paid_decision_comparison','paid_pair_decisions','rule_depth','rule_report','paid_reading_offer','rule_chapters','rule_journey','rule_reading','portrait_combinations','portrait_month_library')]
files+=['apps/web/app/pay/page.tsx','services/api/free_conversion.py','apps/web/components/FreeReadingJourney.tsx','apps/web/components/FreeReadingDetail.tsx','apps/web/lib/free-reading-experiment.ts','apps/web/styles/plain-reading.css','tests/test_paid_value.py','tests/test_free_conversion.py','tools/test-free-reading-experiment.cjs']
assert not dst.exists(), dst
shutil.copytree(base,dst,ignore=shutil.ignore_patterns('node_modules','.next*','.git','__pycache__','*.pyc','output','var','.pytest_cache'))
for f in files:
    (dst/f).parent.mkdir(parents=True,exist_ok=True)
    shutil.copy2(root/f,dst/f)
sys.path.insert(0,str(root/'services/api'))
from quality_revision import source_fingerprint,web_fingerprint
(dst/'seed/quality-source-web.json').write_text(json.dumps({'sha256':web_fingerprint(dst)}),encoding='utf-8')
assert source_fingerprint(dst)==source_fingerprint(root),'Unaccounted source difference'
manifest=dict(baseline=str(base),release=str(dst),fingerprint=source_fingerprint(dst),files={f:hashlib.sha256((dst/f).read_bytes()).hexdigest() for f in files},rollback_api='registry.fly.io/sajudang-api:deployment-01M4PWHMTYH0SJ6Q3194WZQ894',rollback_web='dpl_87zjVV7f6qQTwcXTRQujYEUDRqjn')
(root/'output/paid-value-20261012/release-manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
print(json.dumps(manifest,indent=2))
