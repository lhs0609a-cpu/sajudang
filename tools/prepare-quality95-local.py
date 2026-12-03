"""Copy only application sources to a local QA workspace; never copy secrets."""
from pathlib import Path
import os
import shutil

ROOT = Path(__file__).resolve().parents[1]
DEST = Path(os.environ['LOCALAPPDATA']) / 'sajudang-quality95-20260930'
for relative in ('apps/web/app', 'apps/web/components', 'apps/web/lib', 'apps/web/styles', 'packages/shared-types'):
    for source in (ROOT / relative).rglob('*'):
        if source.is_file() and 'node_modules' not in source.parts:
            target = DEST / source.relative_to(ROOT)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, target)
for name in ('package.json', 'tsconfig.json', 'next.config.mjs', 'next-env.d.ts'):
    source = ROOT / 'apps/web' / name
    if source.exists():
        shutil.copy2(source, DEST / 'apps/web' / name)
print(DEST)
