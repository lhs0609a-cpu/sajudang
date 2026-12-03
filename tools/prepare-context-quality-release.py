"""Freeze only the reviewed quality changes over the verified v12 release."""
from pathlib import Path
import hashlib,json,os,shutil,sys
root=Path(__file__).resolve().parents[1]
base=Path(os.environ['LOCALAPPDATA'])/'sajudang-personal-resolution-20261012-r1'
dest=base.parent/'sajudang-context-quality-20261012-r1'
out=root/'output/context-quality-20261012'
sys.path.insert(0,str(root/'services/api'))
from quality_revision import source_fingerprint,web_fingerprint
assert source_fingerprint(base)=='d4187274455abf42efeb35411788580ddd7a492b75039da3b8c3b66d0b3f28ac'
files=['services/api/engine/'+name+'.py' for name in (
 'exam_context','resolution_variants','resolution_plan','resolution_cases','free_reading_brief',
 'period_questions','rule_free_depth','rule_speech','rule_reading','paid_followup_cases',
 'paid_decision_brief','paid_period_comparison','paid_chart_context')]
assert not dest.exists(),'Release snapshots are immutable.'
assert web_fingerprint(root)==web_fingerprint(base),'Unexpected frontend changes'
shutil.copytree(base,dest,ignore=shutil.ignore_patterns('node_modules','.next*','.git','__pycache__','*.pyc','output','var','.pytest_cache','.env*'))
for name in files+['tests/test_context_decision_quality.py']:
 target=dest/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(root/name,target)
assert source_fingerprint(dest)==source_fingerprint(root),'Unaccounted source changes'
manifest=dict(baseline=str(base),release=str(dest),fingerprint=source_fingerprint(dest),
 files={name:hashlib.sha256((dest/name).read_bytes()).hexdigest() for name in files},
 rollback_api='registry.fly.io/sajudang-api:deployment-01M4Q8H2P6Y3A7JV1YC1798KVE',
 web_deployment='dpl_8VJQfU9A9rGcaCiB8yaKZNXp7mD6',web_changed=False)
(out/'release-manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
print(json.dumps(manifest,indent=2))
