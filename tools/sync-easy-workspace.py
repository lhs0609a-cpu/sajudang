"""Copy source and QA files to local disk without secrets or dependencies."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import shutil,os
ROOT=Path(__file__).resolve().parents[1]
DEST=Path(os.environ['LOCALAPPDATA'])/'sajudang-easy-20261001'
files=[]
for directory in ('apps/web/app','apps/web/components','apps/web/lib','apps/web/styles','packages','services/api','seed','tests','tools','docs','product-os'):
    for p in (ROOT/directory).rglob('*'):
        if p.is_file() and not set(p.parts)&{'node_modules','__pycache__','.venv'} and p.suffix not in ('.pyc','.sqlite','.log') and not p.name.startswith('.env'):
            files.append(p)
for name in ('CLAUDE.md','dev.ps1','.env.example','apps/web/.env.example','.github/workflows/backup.yml','package.json','requirements.txt','apps/web/package.json','apps/web/next.config.mjs','apps/web/tsconfig.json','apps/web/next-env.d.ts'):
    p=ROOT/name
    if p.is_file():files.append(p)
def copy(p):
    target=DEST/p.relative_to(ROOT)
    if target.exists() and target.stat().st_size==p.stat().st_size and target.stat().st_mtime_ns==p.stat().st_mtime_ns:return 0
    target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,target);return 1
with ThreadPoolExecutor(max_workers=12) as pool:count=sum(pool.map(copy,files))
print(f'Synchronized {count} of {len(files)} source/QA files into {DEST}',flush=True)
