"""Fingerprint API interpretation code independently of published QA results."""
import hashlib
import json
from pathlib import Path

def web_fingerprint(root):
    root=Path(root);digest=hashlib.sha256()
    for folder in ('apps/web/app','apps/web/components','apps/web/lib','apps/web/styles','packages'):
        for path in sorted((root/folder).rglob('*')):
            if path.suffix not in ('.tsx','.ts','.json','.css') or not path.is_file():continue
            digest.update(str(path.relative_to(root)).replace('\\','/').encode());digest.update(path.read_bytes())
    return digest.hexdigest()

def source_fingerprint(root=None):
    root=Path(root) if root else Path(__file__).resolve().parents[2]
    digest=hashlib.sha256()
    if (root/'apps/web/app').exists():
        web=web_fingerprint(root)
    else:
        stamp=root/'seed/quality-source-web.json'
        web=json.loads(stamp.read_text(encoding='utf-8')).get('sha256','missing') if stamp.exists() else 'missing'
    digest.update(web.encode())
    paths=list((root/'services/api').rglob('*.py'))
    paths+=list((root/'seed').glob('*.json'))
    for path in sorted(paths):
        if path.name.startswith(('quality95-evidence','shipos_facts','quality-source')):continue
        digest.update(str(path.relative_to(root)).replace('\\','/').encode())
        digest.update(path.read_bytes())
    return digest.hexdigest()
