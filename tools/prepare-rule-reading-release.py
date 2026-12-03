"""Freeze only the reviewed changes on top of the last production snapshot."""
import hashlib,json,os,shutil,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
BASE=Path(os.environ['LOCALAPPDATA'])/'sajudang-situation-first-20261004'
DEST=Path(os.environ['LOCALAPPDATA'])/'sajudang-rule-reading-20261004'
OUT=ROOT/'output/rule-readings-20261004'
sys.path.insert(0,str(ROOT/'services/api'))
from quality_revision import source_fingerprint,web_fingerprint
assert source_fingerprint(BASE)=='045b30ec8822dd57524d2115fb87734977237df88b093f478cbd574496bbd56b'
assert not DEST.exists(),'The release snapshot is immutable.'
changed=[]
for folder in ('services/api','apps/web/app','apps/web/components','apps/web/lib','apps/web/styles','packages','seed'):
    for path in (ROOT/folder).rglob('*'):
        if not path.is_file() or path.suffix not in ('.py','.ts','.tsx','.json','.css'):continue
        rel=path.relative_to(ROOT);old=BASE/rel
        if not old.exists() or path.read_bytes()!=old.read_bytes():changed.append(str(rel).replace('\\','/'))
assert len(changed)==24,changed
for folder in ('apps/web/app','apps/web/components','apps/web/lib','apps/web/styles','apps/web/public','packages','services/api','seed','product-os'):
    shutil.copytree(BASE/folder,DEST/folder,ignore=shutil.ignore_patterns('__pycache__','node_modules','*.pyc','*.log','.env*'))
for name in ('package.json','requirements.txt','Dockerfile','.dockerignore','.vercelignore','fly.toml','alembic.ini',
             'apps/web/package.json','apps/web/tsconfig.json','apps/web/next.config.mjs','apps/web/next-env.d.ts','.vercel/project.json'):
    target=DEST/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(BASE/name,target)
for name in changed:shutil.copy2(ROOT/name,DEST/name)
(DEST/'seed/quality-source-web.json').write_text(json.dumps(dict(sha256=web_fingerprint(DEST))),'utf-8')
revision=source_fingerprint(DEST)
assert revision==source_fingerprint(ROOT),'Frozen code differs from tested code.'
manifest=dict(directory=str(DEST),base_revision=source_fingerprint(BASE),revision=revision,
    files={name:hashlib.sha256((DEST/name).read_bytes()).hexdigest() for name in changed},
    previous_web='dpl_Dw7eLRPKy4hBkjZwmiC738RApP7q',
    previous_api_image='registry.fly.io/sajudang-api:deployment-01M42ZAKGBRVGFB77M8733QJ9M')
(OUT/'release-manifest.json').write_text(json.dumps(manifest,indent=2),'utf-8')
print(json.dumps(dict(directory=str(DEST),revision=revision,changed_files=len(changed))))
