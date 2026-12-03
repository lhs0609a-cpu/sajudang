from pathlib import Path
import hashlib,json,os,shutil,sys
root=Path(__file__).resolve().parents[1]
old=json.loads((root/'output/concern-continuation-20261013/release-manifest.json').read_text())
base=Path(old['release']);dest=base.parent/'sajudang-plain-free-reading-20261013-r2'
out=root/'output/plain-free-reading-20261013';out.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(root/'services/api'))
from quality_revision import source_fingerprint,web_fingerprint
assert source_fingerprint(base)==old['fingerprint']
files=['services/api/engine/'+n for n in ['free_reading_plain.py','free_reading_editorial.py','free_portrait_reading.py','first_reading_teaser.py','rule_reading.py']]
assert not dest.exists()
shutil.copytree(base,dest,ignore=shutil.ignore_patterns('node_modules','.next*','.git','__pycache__','*.pyc','output','var','.pytest_cache','.env*'))
for name in files:
    target=dest/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(root/name,target)
fingerprint=source_fingerprint(dest)
assert fingerprint==source_fingerprint(root),'Unaccounted source changes'
(dest/'seed/quality-source-web.json').write_text(json.dumps({'sha256':web_fingerprint(dest)}),encoding='utf-8')
m=dict(baseline=str(base),release=str(dest),fingerprint=fingerprint,files={n:hashlib.sha256((dest/n).read_bytes()).hexdigest() for n in files},rollback_api=old['api_image'],rollback_web=old['web_deployment'],web_changed=False,web_deployment=old['web_deployment'],candidate_url=old['candidate_url'])
(out/'release-manifest.json').write_text(json.dumps(m,indent=2),encoding='utf-8');print(json.dumps(m,indent=2))
