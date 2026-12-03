"""Freeze only reviewed API changes over the previous production snapshot."""
from pathlib import Path
import hashlib
import json
import os
import shutil
import sys

root=Path(__file__).resolve().parents[1]
base=Path(os.environ['LOCALAPPDATA'])/'sajudang-free-persuasion-20261012-r1'
dest=base.parent/'sajudang-paid-overhaul-20261012-r1'
out=root/'output/paid-overhaul-20261012'
sys.path.insert(0,str(root/'services/api'))
from quality_revision import source_fingerprint,web_fingerprint
assert source_fingerprint(base)=='0b34a02086cefb4243a8713d1ebc507f2f47687824c7108283ab1166e4465738'
files=['services/api/engine/'+name+'.py' for name in (
 'paid_followup_cases','salary_context','paid_chart_context','rule_consultation',
 'rule_reading','portrait_lived_reading','personal_portrait','portrait_specificity',
 'paid_pair_decisions','paid_decision_brief','paid_decision_comparison',
 'paid_reading_offer','rule_chapters','paid_period_comparison')]
assert not dest.exists(),'Release snapshots are immutable.'
assert web_fingerprint(root)==web_fingerprint(base),'Unexpected frontend changes'
shutil.copytree(base,dest,ignore=shutil.ignore_patterns(
 'node_modules','.next*','.git','__pycache__','*.pyc','output','var','.pytest_cache','.env*'))
for name in files+['tests/test_paid_followthrough_quality.py','tests/test_reading_follow_through.py']:
 target=dest/name
 target.parent.mkdir(parents=True,exist_ok=True)
 shutil.copy2(root/name,target)
assert source_fingerprint(dest)==source_fingerprint(root),'Unaccounted source changes'
manifest=dict(baseline=str(base),release=str(dest),fingerprint=source_fingerprint(dest),
 files={name:hashlib.sha256((dest/name).read_bytes()).hexdigest() for name in files},
 rollback_api='registry.fly.io/sajudang-api:deployment-01M4Q37E3HFDBHMK1W8JB7MS24',
 web_deployment='dpl_8VJQfU9A9rGcaCiB8yaKZNXp7mD6',web_changed=False)
(out/'release-manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
print(json.dumps(manifest,indent=2))
