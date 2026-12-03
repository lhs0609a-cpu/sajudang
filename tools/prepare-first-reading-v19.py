from pathlib import Path
import hashlib,json,os,shutil,sys
root=Path(__file__).resolve().parents[1]
base=Path(os.environ['LOCALAPPDATA'])/'sajudang-free-portrait-20261013-r4'
dest=base.parent/'sajudang-first-reading-20261013-r1'
out=root/'output/first-reading-20261013';out.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(root/'services/api'))
from quality_revision import source_fingerprint,web_fingerprint
assert source_fingerprint(base)=='351a8faed8eafa28191e3d1ce55aa27965c86f7a8196467b2ba04fd29eb3e69a'
files=['services/api/engine/first_reading_teaser.py','services/api/engine/rule_reading.py','apps/web/components/HookSegments.tsx']
assert not dest.exists()
shutil.copytree(base,dest,ignore=shutil.ignore_patterns('node_modules','.next*','.git','__pycache__','*.pyc','output','var','.pytest_cache','.env*'))
for name in files+['tests/test_complete_first_reading.py']:
    target=dest/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(root/name,target)
fingerprint=source_fingerprint(dest)
assert fingerprint==source_fingerprint(root),'Unaccounted source changes'
(dest/'seed/quality-source-web.json').write_text(json.dumps({'sha256':web_fingerprint(dest)}),encoding='utf-8')
m=dict(baseline=str(base),release=str(dest),fingerprint=fingerprint,files={n:hashlib.sha256((dest/n).read_bytes()).hexdigest() for n in files},rollback_api='registry.fly.io/sajudang-api:deployment-01M4S9V8XKHRYZY4JPX93KKG4K',rollback_web='dpl_8bXLfwFwTMKc82KCZjS8KHCLa8D3',web_changed=True)
(out/'release-manifest.json').write_text(json.dumps(m,indent=2),encoding='utf-8');print(json.dumps(m,indent=2))
