import hashlib,json,os,shutil,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
BASE=Path(os.environ['LOCALAPPDATA'])/'sajudang-reading-value-20261006'
DEST=Path(os.environ['LOCALAPPDATA'])/'sajudang-journey-copy-20261006'
OUT=ROOT/'output/reading-value-20261006'
assert not DEST.exists()
shutil.copytree(BASE,DEST,ignore=shutil.ignore_patterns('node_modules','.next','__pycache__','*.pyc','*.log'))
prior=json.loads((OUT/'release-manifest.json').read_text(encoding='utf-8'))
changed=list(json.loads((OUT/'journey-copy-changes.json').read_text(encoding='utf-8')))
changed+=['apps/web/app/s/[token]/SharedView.tsx','apps/web/app/library/[id]/page.tsx','apps/web/components/FortuneReading.tsx','apps/web/lib/reading-journey.ts']
for name in changed:shutil.copy2(ROOT/name,DEST/name)
sys.path.insert(0,str(DEST/'services/api'))
from quality_revision import source_fingerprint,web_fingerprint
(DEST/'seed/quality-source-web.json').write_text(json.dumps({'sha256':web_fingerprint(DEST)}),encoding='utf-8')
hashes={}
for name in sorted(set(list(prior['files'])+changed)):
 hashes[name]=hashlib.sha256((DEST/name).read_bytes()).hexdigest()
 assert hashes[name]==hashlib.sha256((ROOT/name).read_bytes()).hexdigest(),name
manifest=dict(directory=str(DEST),revision=source_fingerprint(DEST),files=hashes,previous_web=prior['previous_web'],previous_api_image=prior['previous_api_image'],verification='Verified immutable reading candidate plus reviewed journey copy changes')
(OUT/'journey-release-manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
print(json.dumps(dict(directory=str(DEST),revision=manifest['revision'],files=len(hashes))))
