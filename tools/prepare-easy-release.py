"""Freeze tested sources and assets; omit credentials, caches and QA output."""
from pathlib import Path
import os,sys,json,hashlib,shutil
ROOT=Path(__file__).resolve().parents[1]
DEST=Path(os.environ['LOCALAPPDATA'])/'sajudang-release-easy-20261001'
folders=('apps/web/app','apps/web/components','apps/web/lib','apps/web/styles','apps/web/public','packages','services/api','seed','product-os')
configs=('package.json','requirements.txt','Dockerfile','.dockerignore','.vercelignore','fly.toml','alembic.ini','apps/web/package.json','apps/web/next.config.mjs','apps/web/next-env.d.ts','.vercel/project.json')
paths=[p for folder in folders for p in (ROOT/folder).rglob('*') if p.is_file() and not set(p.parts)&{'__pycache__','node_modules','.venv'} and not p.name.startswith('.env') and p.suffix not in ('.pyc','.log','.sqlite')]
paths += [ROOT/p for p in configs]
manifest={}
for source in paths:
    relative=source.relative_to(ROOT);target=DEST/relative
    target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,target)
    manifest[str(relative).replace('\\','/')]=hashlib.sha256(target.read_bytes()).hexdigest()
# QA dist directories added by Next must not become release type dependencies.
config=json.loads((ROOT/'apps/web/tsconfig.json').read_text(encoding='utf-8'))
config['include']=[v for v in config['include'] if not v.startswith('.next-')]
target=DEST/'apps/web/tsconfig.json';target.write_text(json.dumps(config,indent=2)+'\n',encoding='utf-8')
manifest['apps/web/tsconfig.json']=hashlib.sha256(target.read_bytes()).hexdigest()
sys.path.insert(0,str(ROOT/'services/api'))
from quality_revision import source_fingerprint,web_fingerprint
stamp=DEST/'seed/quality-source-web.json';stamp.write_text(json.dumps({'sha256':web_fingerprint(DEST)}),encoding='utf-8')
manifest['seed/quality-source-web.json']=hashlib.sha256(stamp.read_bytes()).hexdigest()
assert source_fingerprint(ROOT)==source_fingerprint(DEST)
(DEST/'release-manifest.json').write_text(json.dumps({'source_revision':source_fingerprint(DEST),'files':manifest},indent=2),encoding='utf-8')
print(json.dumps({'release':str(DEST),'files':len(manifest),'source_revision':source_fingerprint(DEST)}),flush=True)
