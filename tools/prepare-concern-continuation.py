from pathlib import Path
import hashlib,json,os,shutil,sys
root=Path(__file__).resolve().parents[1]
base=Path(os.environ['LOCALAPPDATA'])/'sajudang-first-reading-20261013-r1'
dest=base.parent/'sajudang-concern-continuation-20261013-r3'
out=root/'output/concern-continuation-20261013';out.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(root/'services/api'))
from quality_revision import source_fingerprint,web_fingerprint
assert source_fingerprint(base)=='e14d83f303d8c670435c3c033b93851ab6d45e765bcee49bc0c85bf52ff96741'
files=['services/api/engine/'+n for n in ['first_reading_teaser.py','rule_reading.py','free_reading_editorial.py','free_portrait_reading.py','rule_journey.py']]
files+=['apps/web/components/Shell.tsx','apps/web/components/HookSegments.tsx','apps/web/components/FreeReadingDetail.tsx','apps/web/components/FreeReadingAnchors.tsx','apps/web/app/pay/page.tsx','apps/web/app/report/[id]/page.tsx','apps/web/styles/reading-priority.css']
assert not dest.exists()
shutil.copytree(base,dest,ignore=shutil.ignore_patterns('node_modules','.next*','.git','__pycache__','*.pyc','output','var','.pytest_cache','.env*'))
for name in files+['tests/test_complete_first_reading.py','tests/test_free_portrait_reading.py','tests/test_free_reading_brief.py']:
    target=dest/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(root/name,target)
fingerprint=source_fingerprint(dest)
assert fingerprint==source_fingerprint(root),'Unaccounted source changes'
(dest/'seed/quality-source-web.json').write_text(json.dumps({'sha256':web_fingerprint(dest)}),encoding='utf-8')
m=dict(baseline=str(base),release=str(dest),fingerprint=fingerprint,files={n:hashlib.sha256((dest/n).read_bytes()).hexdigest() for n in files},rollback_api='registry.fly.io/sajudang-api:deployment-01M4SA9577PDCASBZTY4PKFM6C',rollback_web='dpl_4zQGvyy9f81pkALVmbvcL21aWgAA',web_changed=True)
(out/'release-manifest.json').write_text(json.dumps(m,indent=2),encoding='utf-8');print(json.dumps(m,indent=2))
