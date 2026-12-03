"""Review a fixed birth chart and first answer with opposite observed outcomes."""
from datetime import date
from html import escape,unescape
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'services/api'))
from engine.calendar import build_chart
from engine.features import build_features
from engine.rule_reading import analyze
from engine.self_knowledge import build
from engine.self_recognition import VERSION
from engine.report import build_report

out=ROOT/'output/recognition-20261015';out.mkdir(parents=True,exist_ok=True)
f=build_features(build_chart(1993,11,25,None,None,'F',False),as_of=date(2026,10,15))
topic={'choice':'exam'};item=build(analyze(f,'pungun','work',topic))
rows=[]
for outcome in ('eases','persists','mixed','unknown'):
    raw=dict(id=item['id'],answer='yes',choice='a',recognition=dict(version=VERSION,reason='a',outcome=outcome))
    extras=dict(topic=topic,self_knowledge=raw)
    free=build_report(f,'review','pungun','free','work',extras=extras)
    full=build_report(f,'review','pungun','all','work',extras=extras)
    cut=next(c for c in free['locked'] if c['id']=='concern_pattern')
    body=next(c['html'] for c in full['cuts'] if c['id']=='concern_pattern')
    offer=free['free_journey']['paid'];result=item['recognition']['branches']['a'][outcome]
    assert cut['reader_question']==offer['question']==result['question']
    assert all(point in unescape(body) for point in offer['answer_points'])
    label=next(o['label'] for o in item['recognition']['options'] if o['id']==outcome)
    rows.append('<section><p class="eyebrow">실제 경험에 대한 답</p><h2>'+escape(label)+'</h2><h3>'+escape(result['headline'])+'</h3><p>'+escape(result['summary'])+'</p><blockquote>'+escape(result['insight'])+'</blockquote><h3>같은 반응의 과정</h3>'+''.join('<p>'+escape(p)+'</p>' for p in result['chapters']['loop'])+'<h3>관계에서 드러나는 차이</h3>'+''.join('<p>'+escape(p)+'</p>' for p in result['chapters']['relationship'])+'<h3>유료 미리보기도 같은 질문으로</h3><p>'+escape(offer['question'])+'</p>'+cut['reader_teaser']+'<details><summary>실제 유료 본문 확인</summary>'+body+'</details></section>')
page='''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>실제 경험으로 달라지는 개인화</title><style>body{max-width:1000px;margin:40px auto;padding:0 20px;background:#f4f3ed;color:#21382e;font:17px/1.9 system-ui}section{background:#fff;padding:24px;border:1px solid #d4d7cb;border-radius:12px;margin:24px 0}h1,h2,h3{line-height:1.5}blockquote{border-left:3px solid #a58a49;padding:12px 20px;background:#f7f6ed;margin:20px 0}summary{cursor:pointer;padding:14px 0}.eyebrow{color:#806a2e}p{overflow-wrap:anywhere}</style><h1>같은 사주, 같은 첫 답 — 실제 경험이 다르면 해석도 다르게</h1><p>합성 입력: 1993-11-25 · 여성 · 출생시간 모름 · 시험 고민. 아래는 같은 사람·같은 첫 응답을 고정하고 경험 답만 바꾼 실제 생성 결과입니다.</p><p>정확히 짚었다는 체감은 아직 이용자에게 검증하지 않았습니다. 이번 검토는 응답이 설명·적용·미리보기·유료 본문을 실제로 바꾸는지 확인합니다.</p><h2>처음 고른 이유</h2><p>'''+escape(item['depth']['options'][0]['label'])+'</p><h2>한 장면으로 구분하는 질문</h2><p>'+escape(item['recognition']['question'])+'</p>'+''.join(rows)+'</html>'
target=out/'review.html';target.write_text(page,encoding='utf-8')
assert target.stat().st_size>5000 and '\ufffd' not in page
print(target)
