"""Freeze the reviewed free reading changes over the verified production source."""
from pathlib import Path
import hashlib
import json
import os
import shutil
import sys

root = Path(__file__).resolve().parents[1]
base = Path(os.environ['LOCALAPPDATA']) / 'sajudang-paid-value-20261012-r3'
dest = base.parent / 'sajudang-free-persuasion-20261012-r1'
out = root / 'output/free-persuasion-20261012'
sys.path.insert(0, str(root / 'services/api'))
from quality_revision import source_fingerprint, web_fingerprint

assert source_fingerprint(base) == '93082e25790466fa811f3d7a1640b8d7df92dcda929cf4a12d03856c1e2a8774'
files = ['services/api/engine/' + name + '.py' for name in (
    'free_reading_brief', 'free_reading_cases', 'rule_consultation', 'rule_journey', 'rule_reading')]
files += ['apps/web/app/pay/page.tsx', 'apps/web/components/FreeReadingDetail.tsx',
          'apps/web/components/FreeReadingJourney.tsx', 'apps/web/styles/reading-priority.css',
          'packages/shared-types/chart.ts']
assert not dest.exists(), 'Release snapshots are immutable.'
shutil.copytree(base, dest, ignore=shutil.ignore_patterns(
    'node_modules', '.next*', '.git', '__pycache__', '*.pyc', 'output', 'var', '.pytest_cache', '.env*'))
for name in files + ['tests/test_free_reading_brief.py']:
    target = dest / name
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(root / name, target)
(dest / 'seed/quality-source-web.json').write_text(json.dumps({'sha256': web_fingerprint(dest)}), encoding='utf-8')
assert source_fingerprint(dest) == source_fingerprint(root), 'Unaccounted source changes'
manifest = dict(baseline=str(base), release=str(dest), fingerprint=source_fingerprint(dest),
                files={name: hashlib.sha256((dest / name).read_bytes()).hexdigest() for name in files},
                rollback_api='registry.fly.io/sajudang-api:deployment-01M4PY6E0GRZMR9P1TGJR2P475',
                rollback_web='dpl_7bm1ZZncA4Zeum4HeoBNW3Lasi9x')
(out / 'release-manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf-8')
print(json.dumps(manifest, indent=2))
