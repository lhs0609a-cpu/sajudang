"""Export comparable synthetic free-to-paid journeys, not customer records."""
import json
import sys
from datetime import date
from html import escape
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'services/api'))
from engine.calendar import build_chart
from engine.features import build_features
from engine.report import build_report

OUT=ROOT/'output/paid-value-20261012'
CASES=[('급여','money',{'choice':'pay'}),('일의 대가','money',{'choice':'biz'}),
       ('저축','money',{'choice3':'keep'}),('투자','money',{'choice':'invest'}),
       ('일','work',{}),('시험','work',{'choice':'exam'}),('연애','love',{}),
       ('관계','people',{}),('진로','dir',{}),('회복과 생활','health',{}),('부동산','real_estate',{})]

def collect():
    rows=[]
    for birth in ((1993,11,25),(1978,7,31),(1984,4,5)):
        f=build_features(build_chart(*birth,None,None,'F',False),as_of=date(2026,10,12))
        for label,concern,topic in CASES:
            free=build_report(f,'paid-value-review','pungun','free',concern,extras={'topic':topic})
            paid=build_report(f,'paid-value-review','pungun','one',concern,extras={'topic':topic})
            rows.append(dict(label=label,birth=birth,topic=topic,
                offers=[c for c in free['locked'] if c['id'] in ('concern_pattern','daeun_now')],
                free_html=next(c['reader_html'] for c in free['cuts'] if c['id']=='spine_depth'),
                paid_html=''.join('<h2>'+escape(c['title'])+'</h2>'+c['reader_html'] for c in paid['cuts'] if c['id'] in ('concern_pattern','daeun_now'))))
    return rows

if __name__=='__main__':
    phase=sys.argv[1]
    assert phase in ('before','after')
    OUT.mkdir(parents=True,exist_ok=True)
    if phase=='before':assert not (OUT/'before.json').exists()
    rows=collect()
    (OUT/(phase+'.json')).write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
    if phase=='after':
        before=json.loads((OUT/'before.json').read_text(encoding='utf-8'))
        cards=[]
        for old,new in zip(before,rows):
            assert (tuple(old['birth']),old['label'])==(tuple(new['birth']),new['label'])
            offer=''.join('<h3>'+escape(c['reader_question'])+'</h3><p>'+escape(c['reader_deliverable'])+'</p><blockquote>'+c['reader_teaser']+'</blockquote>' for c in new['offers'])
            cards.append('<details><summary>'+escape(str(new['birth'])+' · '+new['label'])+'</summary><h2>구매 전에 확인할 내용</h2>'+offer+'<details><summary>무료풀이도 비교하기</summary>'+new['free_html']+'</details><div class="pair"><article><h2>개선 전 유료풀이</h2>'+old['paid_html']+'</article><article><h2>개선 후 유료풀이</h2>'+new['paid_html']+'</article></div></details>')
        html='<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>유료풀이 개선 전후</title><style>body{max-width:1400px;margin:32px auto;padding:20px;background:#f6f4ee;color:#23372d;font:16px/1.9 system-ui}summary{cursor:pointer;padding:16px;background:#e8eee6}details{margin:18px 0}article{background:#fff;padding:24px;min-width:0}h2,h3{line-height:1.5}p{word-break:keep-all;overflow-wrap:anywhere}.pair{display:grid;grid-template-columns:1fr 1fr;gap:24px}.paid-choice-grid>section{padding:16px;border:1px solid #c5cebd;border-radius:10px;margin:12px 0}blockquote{border-left:3px solid #bca86c;padding:12px 20px;margin:16px 0}table{max-width:100%;font-size:13px;overflow-wrap:anywhere}@media(max-width:850px){.pair{grid-template-columns:1fr}}</style><h1>구매 안내부터 유료 답변까지</h1><p>출생 정보 3개 × 상황 11개, 합성 입력 33건의 같은 조건 비교입니다. 무료 내용을 줄여 결제를 유도하지 않고 유료 비교를 보강했습니다. 실제 사용자 만족도·전환율 측정 결과가 아닙니다. 유료 본문은 로컬에서 생성했으며 결제나 고객 기록을 만들지 않았습니다.</p>'+''.join(cards)+'</html>'
        (OUT/'review.html').write_text(html,encoding='utf-8')
    print(json.dumps({'phase':phase,'samples':len(rows)}))
