"""Freeze the reviewed generosity changes over the last production snapshot."""
import hashlib,json,os,shutil,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
BASE=Path(os.environ['LOCALAPPDATA'])/'sajudang-partial-reading-20261006-r2'
DEST=Path(os.environ['LOCALAPPDATA'])/'sajudang-reading-value-20261006'
OUT=ROOT/'output/reading-value-20261006'
sys.path.insert(0,str(ROOT/'services/api'))
from quality_revision import source_fingerprint,web_fingerprint
assert source_fingerprint(BASE)=='cab1e6f6ee0b8981423d4fa04e88a2d58249b1deb0c7cfc9a792fe2cdc58f825'
assert not DEST.exists(),'Use the existing immutable release.'
changed=['services/api/engine/'+name+'.py' for name in ('first_reading_teaser','teaser_story','free_reading_cases','rule_consultation','rule_perspective','rule_journey','rule_report')]
changed+=['apps/web/components/'+name+'.tsx' for name in ('HookSegments','FreeReadingDetail','FreeReadingJourney')]
changed+=['apps/web/styles/plain-reading.css']
for folder in ('apps/web/app','apps/web/components','apps/web/lib','apps/web/styles','apps/web/public','packages','services/api','seed','product-os'):
    shutil.copytree(BASE/folder,DEST/folder,ignore=shutil.ignore_patterns('__pycache__','node_modules','*.pyc','*.log','.env*'))
for name in ('package.json','requirements.txt','Dockerfile','.dockerignore','.vercelignore','fly.toml','alembic.ini','apps/web/package.json','apps/web/tsconfig.json','apps/web/next.config.mjs','apps/web/next-env.d.ts','.vercel/project.json'):
    target=DEST/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(BASE/name,target)
for name in changed:shutil.copy2(ROOT/name,DEST/name)
(DEST/'seed/quality-source-web.json').write_text(json.dumps({'sha256':web_fingerprint(DEST)}),encoding='utf-8')
assert source_fingerprint(DEST)==source_fingerprint(ROOT),'Frozen reading source differs from tested source.'
manifest=dict(directory=str(DEST),revision=source_fingerprint(DEST),files={name:hashlib.sha256((DEST/name).read_bytes()).hexdigest() for name in changed},
    previous_web='dpl_4DM7kGiMvdRjJ14uYn8BJfBnnVTm',previous_api_image='registry.fly.io/sajudang-api:deployment-01M47X4RPES5G6K6P1SQ3WFYXH')
(OUT/'release-manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
print(json.dumps(dict(directory=str(DEST),revision=manifest['revision'],files=len(changed))))
