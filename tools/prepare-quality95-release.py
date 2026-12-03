"""Freeze the current application into a deployable, secret-free release directory."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
DEST = Path(os.environ['LOCALAPPDATA']) / 'sajudang-release-quality95-20261001'
DEST.mkdir(parents=True, exist_ok=True)
allowed = ('apps/web/app/', 'apps/web/components/', 'apps/web/lib/', 'apps/web/styles/',
           'apps/web/public/', 'packages/', 'services/api/', 'seed/', 'product-os/')
files = subprocess.check_output(['git', 'ls-files', '--cached', '--others', '--exclude-standard'], cwd=ROOT, text=True).splitlines()
config = ['package.json', 'requirements.txt', 'Dockerfile', '.dockerignore', '.vercelignore',
          'fly.toml', 'alembic.ini', 'apps/web/package.json', 'apps/web/tsconfig.json',
          'apps/web/next.config.mjs', 'apps/web/next-env.d.ts']
manifest = {}
for name in sorted(set(config + [f for f in files if f.startswith(allowed)])):
    source = ROOT / name
    if not source.is_file() or '__pycache__' in source.parts or 'node_modules' in source.parts:
        continue
    if source.name.startswith('.env') or source.suffix in ('.pyc', '.sqlite', '.log'):
        continue
    target = DEST / name
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, target)
    manifest[name] = hashlib.sha256(target.read_bytes()).hexdigest()
(DEST / '.vercel').mkdir(exist_ok=True)
shutil.copy2(ROOT / '.vercel/project.json', DEST / '.vercel/project.json')
(DEST / 'release-manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf-8')
sys.path.insert(0,str(ROOT/'services/api'))
from quality_revision import web_fingerprint
stamp=DEST/'seed/quality-source-web.json'
stamp.write_text(json.dumps({'sha256':web_fingerprint(DEST)}),encoding='utf-8')
manifest['seed/quality-source-web.json']=hashlib.sha256(stamp.read_bytes()).hexdigest()
(DEST / 'release-manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf-8')
print(f'{DEST}: {len(manifest)} application files frozen; no environment files.')
