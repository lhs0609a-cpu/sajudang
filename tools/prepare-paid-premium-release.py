"""Freeze the reviewed paid resolution changes over the current production build."""
from pathlib import Path
import hashlib,json,os,shutil,sys
root=Path(__file__).resolve().parents[1]
base=Path(os.environ['LOCALAPPDATA'])/'sajudang-paid-overhaul-20261012-r1'
dest=base.parent/'sajudang-paid-premium-20261012-r1'
out=root/'output/paid-premium-20261012'
sys.path.insert(0,str(root/'services/api'))
from quality_revision import source_fingerprint,web_fingerprint
assert source_fingerprint(base)=='2c5804b09125f3c24aaefd06db2e00dc1ed923b5108578d479acd3507c6a80e2'
files=['services/api/engine/'+name+'.py' for name in (
 'paid_life_review','paid_resolution','paid_advanced_cases','paid_followup_cases',
 'rule_chapters','rule_report','rule_journey','rule_reading')]
assert not dest.exists(),'Release snapshots are immutable.'
assert web_fingerprint(root)==web_fingerprint(base),'Unexpected frontend changes'
shutil.copytree(base,dest,ignore=shutil.ignore_patterns(
 'node_modules','.next*','.git','__pycache__','*.pyc','output','var','.pytest_cache','.env*'))
for name in files+['tests/test_paid_resolution_quality.py','tests/test_lens_cuts.py']:
 target=dest/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(root/name,target)
assert source_fingerprint(dest)==source_fingerprint(root),'Unaccounted source changes'
manifest=dict(baseline=str(base),release=str(dest),fingerprint=source_fingerprint(dest),
 files={name:hashlib.sha256((dest/name).read_bytes()).hexdigest() for name in files},
 rollback_api='registry.fly.io/sajudang-api:deployment-01M4Q526CKHEGXKHARA603HTT2',
 web_deployment='dpl_8VJQfU9A9rGcaCiB8yaKZNXp7mD6',web_changed=False)
(out/'release-manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
print(json.dumps(manifest,indent=2))
