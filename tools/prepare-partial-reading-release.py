"""Freeze the five reviewed files over the verified production snapshot."""
import hashlib, json, os, shutil, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
BASE = Path(os.environ['LOCALAPPDATA']) / 'sajudang-free-value-20261005'
DEST = Path(os.environ['LOCALAPPDATA']) / 'sajudang-partial-reading-20261006-r2'
OUT = ROOT / 'output/partial-reading-preview-20261006'
sys.path.insert(0, str(ROOT / 'services/api'))
from quality_revision import source_fingerprint, web_fingerprint
assert source_fingerprint(BASE) == 'e585e4c880b018724f6df977dcd6aee334202dc630a2fd104f212c115d8f2694'
changed = ['services/api/engine/first_reading_teaser.py', 'services/api/engine/rule_consultation.py',
           'services/api/engine/rule_perspective.py', 'apps/web/components/HookSegments.tsx',
           'apps/web/styles/plain-reading.css', 'services/api/routers/hook.py']
assert not DEST.exists(), 'Release snapshot already exists.'
for folder in ('apps/web/app','apps/web/components','apps/web/lib','apps/web/styles','apps/web/public','packages','services/api','seed','product-os'):
    shutil.copytree(BASE/folder, DEST/folder, ignore=shutil.ignore_patterns('__pycache__','node_modules','*.pyc','*.log','.env*'))
for name in ('package.json','requirements.txt','Dockerfile','.dockerignore','.vercelignore','fly.toml','alembic.ini',
             'apps/web/package.json','apps/web/tsconfig.json','apps/web/next.config.mjs','apps/web/next-env.d.ts','.vercel/project.json'):
    target=DEST/name
    target.parent.mkdir(parents=True,exist_ok=True)
    shutil.copy2(BASE/name,target)
for name in changed:
    shutil.copy2(ROOT/name,DEST/name)
(DEST/'seed/quality-source-web.json').write_text(json.dumps({'sha256':web_fingerprint(DEST)}),encoding='utf-8')
assert source_fingerprint(DEST)==source_fingerprint(ROOT), 'Release differs from tested reading sources.'
manifest=dict(directory=str(DEST),revision=source_fingerprint(DEST),
    files={name:hashlib.sha256((DEST/name).read_bytes()).hexdigest() for name in changed},
    previous_web='dpl_BwFhX5QGEk2ypFY7PzWurYeAuAis',
    previous_api_image='registry.fly.io/sajudang-api:deployment-01M45HXHH9K0RSWE421M98NGYW')
(OUT/'release-manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
print(json.dumps(manifest))
