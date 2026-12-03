"""Freeze the scoped v12 changes over the verified v11 release."""
from pathlib import Path
import hashlib,json,os,shutil,sys
root=Path(__file__).resolve().parents[1]
base=Path(os.environ['LOCALAPPDATA'])/'sajudang-paid-premium-20261012-r1'
dest=base.parent/'sajudang-personal-resolution-20261012-r1'
out=root/'output/personal-resolution-20261012'
sys.path.insert(0,str(root/'services/api'))
from quality_revision import source_fingerprint,web_fingerprint
assert source_fingerprint(base)=='035e606c73a02f4f4da879fd82169a0bd57ed3ce1d7c7ec1fd62235cacd0651e'
files=['services/api/engine/'+name+'.py' for name in (
 'resolution_cases','resolution_plan','paid_resolution','rule_journey',
 'paid_chart_context','paid_life_review','personal_portrait','rule_chapters','rule_depth','rule_reading')]
assert not dest.exists(),'Release snapshots are immutable.'
assert web_fingerprint(root)==web_fingerprint(base),'Unexpected frontend changes'
shutil.copytree(base,dest,ignore=shutil.ignore_patterns(
 'node_modules','.next*','.git','__pycache__','*.pyc','output','var','.pytest_cache','.env*'))
for name in files+['tests/test_personal_resolution.py','tests/test_paid_resolution_quality.py']:
 target=dest/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(root/name,target)
assert source_fingerprint(dest)==source_fingerprint(root),'Unaccounted source changes'
manifest=dict(baseline=str(base),release=str(dest),fingerprint=source_fingerprint(dest),
 files={name:hashlib.sha256((dest/name).read_bytes()).hexdigest() for name in files},
 rollback_api='registry.fly.io/sajudang-api:deployment-01M4Q6ESV9XJ07XHXQ2A6HPVSJ',
 web_deployment='dpl_8VJQfU9A9rGcaCiB8yaKZNXp7mD6',web_changed=False)
(out/'release-manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
print(json.dumps(manifest,indent=2))
