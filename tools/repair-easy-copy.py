"""Repair an overbroad pronoun replacement using its exact recorded edits."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
p=ROOT/'seed/easy-display-copy.json';rules=json.loads(p.read_text(encoding='utf-8'))
rules['phrases'].pop('그대',None)
p.write_text(json.dumps(rules,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
p=ROOT/'seed/easy-display-blocks.json';blocks=json.loads(p.read_text(encoding='utf-8'))
rows=json.loads((ROOT/'output/all-pages-easy-20261001/ui-copy-changes.json').read_text(encoding='utf-8'))
for r in rows:
    if '그대로' in r['before']:
        blocks[' '.join(r['after'].split())]=' '.join(r['after'].replace('이용자로','그대로').split())
p.write_text(json.dumps(blocks,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
