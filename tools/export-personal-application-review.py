"""Export actual first/free/paid copy for a synthetic reader, without API writes."""
from datetime import date
from html import escape, unescape
from pathlib import Path
import json
import re
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'services/api'))
from engine.calendar import build_chart
from engine.features import build_features
from engine.rule_reading import analyze,RuleContext
from engine.self_knowledge import build
from engine.first_reading_teaser import segment
from engine.report import build_report

out=ROOT/'output/personal-application-20261015'
out.mkdir(parents=True,exist_ok=True)
f=build_features(build_chart(1993,11,25,None,None,'F',False),as_of=date(2026,10,15))
topic={'choice':'pay','choice3':'earn'}
p=analyze(f,'pungun','money',topic)
item=build(p)
ctx=RuleContext(f,'pungun','money',topic)
first=[]
for stage in ('portrait','0','2'):
    # Keep rendered copy; remove large serialized attributes from the review artifact.
    html=segment(ctx,stage)['html']
    html=re.sub(r' data-self-[\w-]+="[^"]*"','',html)
    html=re.sub(r'<a\b[^>]*>.*?</a>','',html,flags=re.S)
    first.append(html)
rows=[]
for choice in ('a','b'):
    extras={'topic':topic,'self_knowledge':dict(id=item['id'],answer='yes',choice=choice)}
    free=build_report(f,'synthetic-review','pungun','free','money',extras=extras)
    full=build_report(f,'synthetic-review','pungun','all','money',extras=extras)
    cut=next(c for c in free['locked'] if c['id']=='concern_pattern')
    body=next(c['html'] for c in full['cuts'] if c['id']=='concern_pattern')
    offer=free['free_journey']['paid']
    app=item['application'][choice]
    assert cut['reader_question']==offer['question']==app['question']
    assert all(point in unescape(body) for point in offer['answer_points'])
    rows.append(f'<section><h2>응답 {choice.upper()} · {escape(app["reason"])}</h2><h3>무료에서 바로 받는 답</h3><p>{escape(app["distinction"])}</p><p><b>{escape(app["action"])}</b></p><h3>실제 결제 전 미리보기</h3><h4>{escape(offer["question"])}</h4><ul>'+''.join('<li>'+escape(v)+'</li>' for v in offer['answer_points'])+f'</ul><blockquote>{cut["reader_teaser"]}</blockquote><details><summary>실제 유료 본문 전체 확인</summary>{body}</details></section>')
page='''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>첫풀이·무료풀이 개인화 구현 검토</title><style>body{max-width:980px;margin:40px auto;padding:0 20px;background:#f7f5ef;color:#24372d;font:17px/1.9 system-ui}section{background:white;padding:24px;margin:24px 0;border:1px solid #d5dacc;border-radius:12px}h1,h2,h3{line-height:1.5}blockquote{border-left:3px solid #9c7e3d;padding-left:20px}summary{cursor:pointer;padding:14px 0}details{margin:16px 0}p{overflow-wrap:anywhere}.first-reading-teaser{border-top:1px solid #ddd;padding:16px 0}</style><h1>첫풀이 → 무료의 개인화 → 유료 후속 판단</h1><p>합성 입력: 1993-11-25, 여성, 출생시간 모름 · 월급·수입 고민. 실제 생성 엔진의 출력이며 만족도나 전환율을 측정한 자료는 아닙니다.</p><p>첫풀이에서 답을 완결하고 근거를 공개합니다. 무료에서는 직접 고른 이유에 따라 확인 행동이 달라집니다. 유료는 그 행동 뒤의 결과별 판단을 이어갑니다. 답을 거부하면 개인화 행동과 유료 권유를 숨깁니다.</p><details><summary>실제 첫풀이 세 카드</summary>'''+''.join(first)+'</details>'+''.join(rows)+'</html>'
target=out/'review.html'
target.write_text(page,encoding='utf-8')
assert target.stat().st_size>5000 and '\ufffd' not in page
print(str(target))
