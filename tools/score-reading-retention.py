"""Recount saved engine outputs; editorial scores are not user measurements."""
import collections,gzip,json,re
from pathlib import Path
out=Path('output/reading-retention-20261016')
rows=[]
for file in (out/'generated').glob('texts-*.jsonl.gz'):
 with gzip.open(file,'rt',encoding='utf-8') as f:rows.extend(json.loads(line) for line in f)
rows.sort(key=lambda r:r['id'])
stripped=[re.sub(r'이 모습을 먼저 읽은 근거\n.*?(?=겉모습과 속마음 이어 읽기)','',r['first'],flags=re.S) for r in rows]
metrics=dict(rows=len(rows),unique_headlines=len({r['headline'] for r in rows}),
 first_without_basis_unique=len(set(stripped)),
 free_selected_unique=len({r['free_selected'] for r in rows}),
 paid_next_reason_unique=len({r['offer']['next_reason'] for r in rows}),
 paid_answer_points_unique=len({tuple(r['offer']['answer_points']) for r in rows}),
 grammar_error_rows=sum(any(t in r['free_selected'] for t in ['방식”를','방식”는','방식”가']) for r in rows))
print(json.dumps(metrics,ensure_ascii=False))
(out/'score-metrics.json').write_text(json.dumps(metrics,ensure_ascii=False,indent=2),encoding='utf-8')
for r in rows:
 if r['id'] in (4,5):print(r['topic'],r['first'] if r['id']==4 else '',r['free_selected'],sep='\n')
 if r['id']==6:print('LOVE FIRST:',r['first'])
