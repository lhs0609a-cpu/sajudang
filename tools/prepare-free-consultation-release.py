"""Freeze the verified production baseline plus the 14 reviewed changes."""
import hashlib
import json
import os
import shutil
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
BASE=Path(os.environ['LOCALAPPDATA'])/'sajudang-release-easy-20261001'
DEST=Path(os.environ['LOCALAPPDATA'])/'sajudang-free-consultation-20261004'
OUT=ROOT/'output/free-consultation-20261004'
sys.path.insert(0,str(ROOT/'services/api'))
from quality_revision import source_fingerprint, web_fingerprint

assert source_fingerprint(BASE)=='135863e7b16a69a1099e076ce63bbcc4ec913d9e4c94fb2b884dcd025864b76f'
assert not DEST.exists(), 'Use the existing frozen snapshot rather than overwriting it.'
changed='''services/api/engine/free_answers.py
services/api/engine/free_consultation.py
services/api/engine/free_journey.py
services/api/engine/free_narrative.py
services/api/engine/reading_intent.py
services/api/engine/report.py
services/api/schemas/api.py
apps/web/app/pay/page.tsx
apps/web/components/DevRail.tsx
apps/web/components/FreeReadingDetail.tsx
apps/web/components/FreeReadingJourney.tsx
apps/web/components/NextSeats.tsx
apps/web/styles/plain-reading.css
packages/shared-types/chart.ts'''.splitlines()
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
          'previous_api_image':'registry.fly.io/sajudang-api:deployment-01M40BE3CJSATJ2M5TWTT3MSF7',
          'previous_web':'dpl_3aowFHNukPX57LwrHpe28DHXfTo6'}
(OUT/'release-manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
print(json.dumps({'directory':str(DEST),'revision':manifest['revision'],'changed_files':len(changed)}))
