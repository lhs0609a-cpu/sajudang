"""Freeze the deployed baseline plus masked first-reading changes."""
import hashlib
import json
import os
import shutil
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
BASE=Path(os.environ['LOCALAPPDATA'])/'sajudang-free-consultation-20261004'
DEST=Path(os.environ['LOCALAPPDATA'])/'sajudang-first-reading-teaser-20261004'
OUT=ROOT/'output/first-reading-teaser-20261004'
sys.path.insert(0,str(ROOT/'services/api'))
from quality_revision import source_fingerprint, web_fingerprint

assert source_fingerprint(BASE)=='78f9b87423b6ef711d678ba92a049cada9fa44fe5d82d1d32efb359790805c1a'
assert not DEST.exists(), 'Use the existing frozen snapshot rather than overwriting it.'
changed='''services/api/engine/first_reading_teaser.py
services/api/engine/concern_reading.py
services/api/engine/free_consultation.py
services/api/engine/free_narrative.py
apps/web/app/page.tsx
apps/web/components/HookSegments.tsx
apps/web/components/FreeReadingJourney.tsx
apps/web/styles/plain-reading.css'''.splitlines()
folders=('apps/web/app','apps/web/components','apps/web/lib','apps/web/styles','apps/web/public','packages','services/api','seed','product-os')
for folder in folders:
    shutil.copytree(BASE/folder,DEST/folder,ignore=shutil.ignore_patterns('__pycache__','node_modules','*.pyc','*.log','.env*'))
for name in ('package.json','requirements.txt','Dockerfile','.dockerignore','.vercelignore','fly.toml','alembic.ini',
             'apps/web/package.json','apps/web/tsconfig.json','apps/web/next.config.mjs','apps/web/next-env.d.ts','.vercel/project.json'):
    target=DEST/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(BASE/name,target)
for name in changed:shutil.copy2(ROOT/name,DEST/name)
(DEST/'seed/quality-source-web.json').write_text(json.dumps({'sha256':web_fingerprint(DEST)}),encoding='utf-8')
assert source_fingerprint(DEST)==source_fingerprint(ROOT),'The frozen reading source must match what was tested.'
manifest={'directory':str(DEST),'base_revision':source_fingerprint(BASE),'revision':source_fingerprint(DEST),
          'files':{name:hashlib.sha256((DEST/name).read_bytes()).hexdigest() for name in changed},
          'previous_api_image':'registry.fly.io/sajudang-api:deployment-01M42XH504P78Y144H7WEQ762K',
          'previous_web':'dpl_2QewqJ2RdC6EXq5gjNkxZtApJuKA'}
(OUT/'release-manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
print(json.dumps({'directory':str(DEST),'revision':manifest['revision'],'changed_files':len(changed)}))
