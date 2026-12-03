from pathlib import Path
import hashlib, json, os, shutil, sys

root = Path(__file__).resolve().parents[1]
out = root / 'output/deploy-dropoff-20261019'
out.mkdir(exist_ok=True)
dest = Path(os.environ['LOCALAPPDATA']) / 'sajudang-dropoff-fixed-20261019-r1'
base = Path(os.environ['LOCALAPPDATA']) / 'sajudang-current-problem-20261016-r1'
checks = json.loads((root/'output/dropoff-fixed-10000-20261019/source-checksums.json').read_text())
for name, digest in checks.items():
    assert hashlib.sha256((root/name).read_bytes()).hexdigest() == digest, name
assert not dest.exists(), dest
ignore = shutil.ignore_patterns('node_modules', '.next*', '.git', '__pycache__', '*.pyc', 'output', 'var', '.pytest_cache', '.env*', '*.tsbuildinfo')
shutil.copytree(base, dest, ignore=ignore)
for name in ('apps/web/app','apps/web/components','apps/web/lib','apps/web/styles','apps/web/public','packages','services/api','seed','product-os','tests'):
    target = dest/name
    if target.exists():
        assert target.resolve().is_relative_to(dest.resolve())
        shutil.rmtree(target)
    shutil.copytree(root/name, target, ignore=ignore)
for name in ('package.json','package-lock.json','Dockerfile','.dockerignore','fly.toml','requirements.txt','alembic.ini','apps/web/package.json','apps/web/next.config.mjs','apps/web/tsconfig.json','apps/web/next-env.d.ts','.vercel/project.json'):
    if (root/name).exists():
        (dest/name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(root/name, dest/name)
sys.path.insert(0, str(root/'services/api'))
from quality_revision import source_fingerprint, web_fingerprint
(dest/'seed/quality-source-web.json').write_text(json.dumps({'sha256':web_fingerprint(dest)}))
assert source_fingerprint(dest) == source_fingerprint(root)
manifest = {'release':str(dest), 'fingerprint':source_fingerprint(dest), 'verified_files':checks,
 'rollback_api':'registry.fly.io/sajudang-api:deployment-01M50ZWNJH471GZZVGSMTMG4H2',
 'rollback_web':'dpl_VcCA6DdKqmtZaoonwfb2ZztLqDjS', 'deployed':False}
(out/'release-manifest.json').write_text(json.dumps(manifest, indent=2))
print(json.dumps({'release':str(dest),'fingerprint':manifest['fingerprint']}))
