"""Preserve the newly deployed reading release when shipping conversion fixes."""
import hashlib
from concurrent.futures import ThreadPoolExecutor
import json
import subprocess
from pathlib import Path

root = Path(__file__).resolve().parents[1]
target = root / 'output/conversion-release-26093001'
deployed = root / 'output/deploy-reading-journey-v5'
evidence = json.loads((root / 'output/reading-journey-v5/release-manifest.json').read_text(encoding='utf-8-sig'))
manifest_path = target / 'release-manifest.json'
manifest = json.loads(manifest_path.read_text(encoding='utf8'))
reviewed = set(manifest['files'])
def apply(item):
    relative = item['path'].replace('\\', '/')
    content = (deployed / relative).read_bytes()
    assert hashlib.sha256(content).hexdigest().lower() == item['sha256'].lower(), relative
    destination = target / relative
    destination.parent.mkdir(parents=True, exist_ok=True)
    if relative in reviewed:
        base = (root / 'output/reading-journey-baseline' / relative).read_bytes()
        ours = destination.read_bytes()
        normalize = lambda data: data.replace(b'\r\n', b'\n')
        assert normalize(content) in {normalize(base), normalize(ours)}, f'Review overlap: {relative}'
        content = ours
    if not destination.exists() or destination.read_bytes() != content:
        destination.write_bytes(content)
        print('Updated '+relative, flush=True)
with ThreadPoolExecutor(max_workers=16) as executor:
    list(executor.map(apply, evidence['files']))
manifest['deployed_baseline'] = {
    'web': evidence['new_web'], 'api': 'registry.fly.io/sajudang-api:reading-journey-v5-20260930',
    'verified_files': len(evidence['files']),
}
manifest['files'] = {p: hashlib.sha256((target / p).read_bytes()).hexdigest() for p in reviewed}
manifest_path.write_text(json.dumps(manifest, indent=2), encoding='utf8')
print(f'Preserved {len(evidence["files"])} verified deployed files; merged {len(reviewed)} conversion files.')
