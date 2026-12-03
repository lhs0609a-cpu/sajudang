"""Freeze only the reviewed conversion changes over the committed baseline."""
import hashlib
import json
import shutil
import subprocess
import tarfile
from pathlib import Path

root = Path(__file__).resolve().parents[1]
destination = root / 'output' / 'conversion-release-26093001'
destination.mkdir(exist_ok=False)
archive = destination / 'baseline.tar'
baseline = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root, text=True).strip()
paths = ['apps/web', 'packages', 'services', 'seed', 'product-os', 'tests',
         'package.json', 'pytest.ini', 'requirements.txt', 'requirements-dev.txt',
         'Dockerfile', '.dockerignore', '.vercelignore', 'fly.toml', 'alembic.ini']
subprocess.run(['git', 'archive', '--format=tar', f'--output={archive}', baseline, *paths], cwd=root, check=True)
with tarfile.open(archive) as source:
    source.extractall(destination, filter='data')
archive.unlink()
reviewed = [
    'apps/web/.env.example', 'apps/web/app/admin/page.tsx', 'apps/web/app/page.tsx',
    'apps/web/app/pay/page.tsx', 'apps/web/app/report/[id]/page.tsx',
    'apps/web/components/InlinePaidReading.tsx', 'apps/web/components/SituationAsk.tsx',
    'apps/web/components/TopicAsk.tsx', 'apps/web/lib/toss.ts', 'apps/web/lib/track.ts',
    'services/api/analytics.py', 'services/api/routers/events.py', 'tests/test_analytics.py',
]
manifest = {'baseline': baseline, 'release': 26093001, 'files': {}}
for relative in reviewed:
    data = (root / relative).read_bytes()
    (destination / relative).write_bytes(data)
    manifest['files'][relative] = hashlib.sha256(data).hexdigest()
(destination / '.vercel').mkdir()
shutil.copyfile(root / '.vercel/project.json', destination / '.vercel/project.json')
(destination / 'release-manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf8')
print(destination)
print(f'Frozen {len(reviewed)} reviewed files over {baseline[:12]}')
