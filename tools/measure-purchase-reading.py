"""Descriptive measurements of saved generated prose, not conversion or accuracy scores."""
from pathlib import Path
from collections import Counter
import json,statistics,hashlib,sys
root=Path(__file__).resolve().parents[1]
src=root/(sys.argv[1] if len(sys.argv)>1 else 'output/purchase-value-20261016/after.json')
rows=json.loads(src.read_text(encoding='utf-8'))
out=root/(sys.argv[2] if len(sys.argv)>2 else 'output/purchase-score-20261016');out.mkdir(exist_ok=True)
def paragraphs(s):return [p.strip() for p in s.splitlines() if len(p.strip())>=40]
freq=Counter(p for r in rows for p in set(paragraphs(r['free'])))
measured=[]
for i,r in enumerate(rows):
    free=paragraphs(r['free']);paid=paragraphs(r['paid'])
    measured.append(dict(index=i,pair=r['pair'],concern=r['concern'],topic=r['topic'],outcome=r['outcome'],
      first_chars=sum(map(len,r['first'])),free_chars=len(r['free']),paid_main_chars=len(r['paid']),
      free_common_paragraph_char_percent=round(100*sum(len(p) for p in free if freq[p]>=20)/sum(map(len,free)),1),
      paid_exact_free_paragraph_char_percent=round(100*sum(len(p) for p in paid if p in set(free))/sum(map(len,paid)),1),
      promised_headings_present=all(p in r['paid'] for p in r['offer']['answer_points'])))
summary=dict(sample_count=len(rows),role_pairs=len({tuple(r['pair']) for r in rows}),topic_variants=len({json.dumps([r['concern'],r['topic']],sort_keys=True) for r in rows}),
 sample_limitations=['Synthetic profiles, female, birth hour unknown, no MBTI; not representative of all users.','Two bundled conditions per role pair: a/eases and b/persists. This sample alone cannot isolate the effect of reason versus outcome.','Free text measures spine_depth; paid text measures concern_pattern, not every paid chapter.','Text lengths include collapsed details; not initial screen length.'],
 unique_first_readings=len({tuple(r['first']) for r in rows}),
 unique_paid_opening_paragraphs=len({r['paid'].splitlines()[1] for r in rows}),
 eases_paid_questions=dict(Counter(r['offer']['question'] for r in rows if r['outcome']=='eases')),
 paid_promised_headings_present=sum(x['promised_headings_present'] for x in measured),
 free_common_paragraph_char_percent_mean=round(statistics.mean(x['free_common_paragraph_char_percent'] for x in measured),1),
 paid_exact_free_paragraph_char_percent_mean=round(statistics.mean(x['paid_exact_free_paragraph_char_percent'] for x in measured),1),
 lengths={k:dict(min=min(x[k] for x in measured),mean=round(statistics.mean(x[k] for x in measured)),max=max(x[k] for x in measured)) for k in ['first_chars','free_chars','paid_main_chars']},
 definitions={'common_free':'Exact paragraphs of at least 40 characters present in at least 20 of 40 records; character weighted per record, then mean. Includes intentional guidance.','paid_reuse':'Paid paragraphs of at least 40 characters exactly matching a paragraph in that same record free text, character weighted; headings excluded.'},
 source_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),real_user_accuracy=None,real_user_purchase_intent=None,conversion_rate=None)
(out/'measurements.json').write_text(json.dumps(dict(summary=summary,cases=measured),ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(summary,ensure_ascii=False,indent=2))
