from pathlib import Path
from collections import Counter,defaultdict
from statistics import mean,median
import json,re,hashlib,sys
from html import unescape

OUT=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'output/quality-100-20261014'
rows=json.loads((OUT/'samples.json').read_text(encoding='utf-8'))
def plain(s):return ' '.join(unescape(re.sub('<[^>]+>',' ',s)).split())
def stats(v):return dict(min=min(v),median=round(median(v),1),mean=round(mean(v),1),max=max(v))
def digest(v):return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True).encode()).hexdigest()
def paragraphs(r):return [p for ps in r['reading']['narrative']['branches'][r['choice']].values() for p in ps]
fixed_groups=defaultdict(list)
for r in rows:fixed_groups[digest(r['controlled_fixed']['branches'])].append(r['id'])
norm=lambda p:re.sub(r'\b[IE][NS][TF][JP]\b','[MBTI]',p)
frequency=Counter(norm(p) for r in rows for p in set(paragraphs(r)))
details=[];grammar=[]
bad=['이해은','이해과','여지을','월급를','결과이라면','절차을','경계을','의 운용의',
     '결과과','여지”이라는','범위을','결정”라고','과정가','과정를','시점가','항목가','부분가','뜻가']
for r in rows:
    n=r['reading']['narrative'];b=n['branches'][r['choice']];ps=paragraphs(r)
    periods=[p for period in r['reading']['periods'] for p in period['paragraphs']]
    disclosures=[d['text'] for d in n['disclosures']]
    first=' '.join(r['first']);free=' '.join(ps+periods+disclosures)
    paid=' '.join(c['text'] for c in r['paid_local'])
    paid_html=''.join(c['html'] for c in r['paid_local'])
    paid_ps=[plain(p) for p in re.findall(r'<p(?:\s[^>]*)?>(.*?)</p>',paid_html,re.S)]
    core=next(c for c in r['paid_local'] if c['id']=='concern_pattern')
    continuation=re.search(r'<section data-self-continuation=.*?</section>',core['html'],re.S).group(0)
    legacy=core['html'].replace(continuation,'',1)
    repeated=[p for p in ps if norm(p) in frequency and frequency[norm(p)]>=50]
    changes={k:b[k]!=r['changed_concern']['branches'][r['choice']][k] for k in b}
    mt_changes={k:b[k]!=r['changed_mbti']['branches'][r['choice']][k] for k in b}
    row=dict(id=r['id'],pair=r['pair'],concern=r['concern'],mbti=r['mbti'],choice=r['choice'],
      first_chars=len(first),first_card_chars=[len(t) for t in r['first']],free_core_chars=len(' '.join(ps)),free_lower_chars=len(free),
      paid_incremental_chars=len(paid),paid_cut_count=len(r['paid_local']),paid_continuation_chars=len(plain(continuation)),paid_legacy_main_chars=len(plain(legacy)),
      first_reused_paragraphs=sum(p in first for p in ps),core_paragraphs=len(ps),
      common_50_cases_paragraphs=len(repeated),common_50_cases_char_share=round(sum(map(len,repeated))/sum(map(len,ps)),4),
      concern_changes=changes,mbti_changes=mt_changes,grammar_first=[w for w in bad if w in first],grammar_free=[w for w in bad if w in free],grammar_paid=[w for w in bad if w in paid],
      paid_repeat_within_chars=sum((c-1)*len(p) for p,c in Counter(paid_ps).items() if c>1),
      offer_points=r['paid_offer']['answer_points'])
    details.append(row)
    for stage,body in [('first',first),('free',free),('paid',paid)]:
      for w in bad:
       if w in body:
        at=body.index(w);grammar.append(dict(id=r['id'],stage=stage,word=w,quote=body[max(0,at-35):at+75]))
summary=dict(cases=len(rows),unique_birth_dates=len({(r['birth']['year'],r['birth']['month'],r['birth']['day']) for r in rows}),
    cohort=dict(year_min=min(r['birth']['year'] for r in rows),year_max=max(r['birth']['year'] for r in rows),sex=dict(Counter(r['birth']['sex'] for r in rows)),known_hour=dict(Counter(str(r['birth']['hour_known']) for r in rows)),mbti=dict(Counter(str(r['mbti']) for r in rows)),concern=dict(Counter(r['concern'] for r in rows))),
    price=dict(Counter(str(r['price']) for r in rows)),versions=dict(Counter(r['version'] for r in rows)),
    first_chars=stats([d['first_chars'] for d in details]),free_lower_chars=stats([d['free_lower_chars'] for d in details]),paid_incremental_chars=stats([d['paid_incremental_chars'] for d in details]),
    fixed_input_unique_free_bodies=len(fixed_groups),fixed_input_duplicate_groups=list(fixed_groups.values()),
    first_reused_core_paragraphs=sum(d['first_reused_paragraphs'] for d in details),
    common_50_cases_paragraphs=stats([d['common_50_cases_paragraphs'] for d in details]),common_50_cases_char_share=stats([d['common_50_cases_char_share'] for d in details]),
    concern_changed_chapters=dict(Counter(sum(d['concern_changes'].values()) for d in details)),mbti_changed_chapters=dict(Counter(sum(d['mbti_changes'].values()) for d in details)),
    paid_offer_unique_points=len({tuple(d['offer_points']) for d in details}),
    grammar_cases={stage:len({g['id'] for g in grammar if g['stage']==stage}) for stage in ['first','free','paid']},
    paid_continuation_chars=stats([d['paid_continuation_chars'] for d in details]),paid_legacy_main_chars=stats([d['paid_legacy_main_chars'] for d in details]))
(OUT/'measurements.json').write_text(json.dumps(dict(summary=summary,cases=details,grammar=grammar,common_paragraphs=[dict(text=p,cases=c) for p,c in frequency.most_common(15)]),ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(summary,ensure_ascii=False,indent=2))
