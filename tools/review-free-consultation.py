"""Export actual rendered free readings and a reviewable implementation design."""
import json
import sys
from datetime import date
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'services/api'))
from engine.calendar import build_chart
from engine.features import build_features
from engine.report import build_report
from engine.reading_context import FOCUS
from engine.concern_reading import NAMES
from engine.topic import ask_spec
from engine.free_consultation import CASES
from engine.guard import SAFE_FALLBACK

OUT=ROOT/'output/free-consultation-20261004'
OUT.mkdir(parents=True,exist_ok=True)
f=build_features(build_chart(1993,11,25,None,None,'F',False),as_of=date(2026,10,4))
rows=[]
for concern,label in NAMES.items():
    spec=ask_spec(concern)
    for lens in FOCUS:
        # All 20 views can be compared on the same input. All first-answer
        # scenarios are additionally exported for the time specialist.
        choices=spec['options'] if lens=='pungun' else spec['options'][:1]
        for choice in choices:
            topic={'choice':choice['id'],'choice2':spec['options2'][0]['id'],
                   'choice3':spec['options3'][0]['id'],'choice4':'ready','choice5':'compare'}
            report=build_report(f,'synthetic-review',lens,'free',concern,extras={'topic':topic})
            cuts=[dict(id=c['id'],html=c['reader_html']) for c in report['cuts'] if c['id'] in ('spine_depth','spine_scene','lens_bridge')]
            assert len(cuts)==3
            assert all(SAFE_FALLBACK not in c['html'] for c in cuts)
            rows.append(dict(concern=concern,label=label,lens=lens,name=report['lens']['name'],
                             situation=choice['label'],choice=choice['id'],topic=topic,cuts=cuts,
                             journey=report['free_journey']))

stats={'rendered_examples':len(rows),'characters':len(FOCUS),'concerns':len(NAMES),
       'authored_situations':sum(map(len,CASES.values())),
       'synthetic_input':'1993-11-25 / F / hour unknown / as_of 2026-10-04',
       'production_deployed':False,'human_satisfaction_measured':False}
(OUT/'content-check.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2),encoding='utf-8')
data=json.dumps(rows,ensure_ascii=False).replace('<','\\u003c')
page='''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>무료 상세 풀이 · 설계와 실제 콘텐츠 검토</title>
<style>*{box-sizing:border-box}body{margin:0;background:#f5f2eb;color:#25362e;font:16px/1.9 system-ui,sans-serif}header{padding:36px max(20px,calc((100vw - 1160px)/2));background:#223d31;color:#f5efe0}header a{color:#e7d39b}h1{font-size:32px;line-height:1.4}h2{font-size:24px;line-height:1.5}h3{font-size:19px;margin:28px 0 10px}main{max-width:1160px;padding:24px;margin:auto}.panel,article{padding:26px;background:#fffdf8;border:1px solid #d7ddd2;border-radius:14px;margin-bottom:22px}select{font:inherit;max-width:100%;padding:8px;background:white;border:1px solid #bbc9ba;border-radius:8px}label{display:block}nav{display:grid;grid-template-columns:1fr 1fr 1fr;gap:16px;position:sticky;top:0;background:#f5f2eb;padding:14px 0;z-index:1}p{word-break:keep-all;overflow-wrap:anywhere}details{padding:14px;border:1px solid #d7ddd2;border-radius:8px;margin:16px 0}summary{cursor:pointer}table{border-collapse:collapse;width:100%}td,th{text-align:left;padding:12px;border-bottom:1px solid #d7ddd2;vertical-align:top}small{color:#56705c}.reader-break{display:block;margin-top:10px}.gl{font-size:12px;color:#617260}a{color:#355f46}.next{background:#edf1e7}@media(max-width:700px){main{padding:14px}.panel,article{padding:18px}nav{position:static;grid-template-columns:1fr}h1{font-size:26px}table{font-size:13px}td,th{padding:7px}}</style>
<header><small style="color:#dfce9b">2026.10.04 · 구현 검토본</small><h1>고민의 답에서 다음 질문까지</h1><p>무료 상세 풀이의 설계와 실제 서버 출력입니다. 운영 배포본이나 이용자 만족도 측정 결과가 아닙니다.</p><a href="http://127.0.0.1:3046/pay?step=d0&admin=1">전체 플로우 · 20명 · 대운 검토 화면 열기</a></header>
<main><details class="panel" open><summary>문제 진단과 구현 설계</summary>
<table><tr><th>기존 문제</th><th>구현한 변화</th><th>검증할 기준</th></tr>
<tr><td>성향 소개가 고민보다 앞섬</td><td>선택한 상황 → 마음의 갈등 → 반복 과정 → 구분 기준 → 질문의 답 순으로 작성</td><td>첫 질문에 답하는 문장을 실제로 찾을 수 있는가</td></tr>
<tr><td>캐릭터의 핵심 본문이 같음</td><td>20명 각각 별도의 해석 관점·판단 기준·마무리 작성</td><td>말투를 제거해도 주장이 달라지는가</td></tr>
<tr><td>개수 위주의 개인화</td><td>역할의 드러난 위치와 아래 글자의 뒷받침을 함께 읽음</td><td>개수가 같아도 배치가 다르면 근거와 설명이 달라지는가</td></tr>
<tr><td>일반적인 위로와 반복</td><td>직접 선택한 어려움에서 설명과 위로를 연결, 추가 자료는 선택해서 펼침</td><td>말하지 않은 과거를 지어내지 않고 이해받는가</td></tr>
<tr><td>결제와 캐릭터 이동의 이유가 약함</td><td>결론에 맞는 후속 질문으로 추천 정렬, 기존 추천 자격·제한 유지, 실제 잠긴 챕터만 유료 안내</td><td>버튼의 약속이 도착 화면에 이어지는가</td></tr>
<tr><td>대운 확인 위치가 불명확</td><td>무료 목차와 플로우 패널에 현재·다음 대운 바로가기</td><td>현재 대운과 첫 대운 진입 전을 구분하는가</td></tr></table>
<p>미입력·동률·시간 미상·설명 거절·쉬기·예전 연락 금지 응답을 유지합니다. 결제 안내를 열어도 결제는 실행되지 않습니다.</p>
<p>남은 사람 검토: 공감한 문장, 과장된 문장, 새롭게 알게 된 점, 이어 읽고 싶은 질문을 기록해 주세요. 자동 검사 수를 감동 점수로 환산하지 않습니다.</p></details>
<nav><label>고민<select id="concern"></select></label><label>상담자<select id="lens"></select></label><label>상황<select id="situation"></select></label></nav>
<p id="input"></p><div id="reading"></div><section class="panel next"><h2>여기에서 이어지는 질문</h2><div id="next"></div><p>실제 화면에서는 이미 본 사람·거절한 사람·세션 제한과 서버 추천 자격을 적용합니다.</p></section>
<p><a href="content-check.json">생성 검증 기록</a> · 합성 입력이며 실제 고객 자료는 포함하지 않습니다.</p></main>
<script id="data" type="application/json">'''+data+'''</script><script>
const rows=JSON.parse(document.querySelector('#data').textContent),c=document.querySelector('#concern'),l=document.querySelector('#lens'),s=document.querySelector('#situation');
function options(el,items){el.replaceChildren(...items.map(([value,label])=>{let o=document.createElement('option');o.value=value;o.textContent=label;return o}))}
options(c,[...new Map(rows.map(r=>[r.concern,r.label])).entries()]);options(l,[...new Map(rows.map(r=>[r.lens,r.name])).entries()]);
function situations(){options(s,rows.filter(r=>r.concern===c.value&&r.lens===l.value).map(r=>[r.choice,r.situation]));render()}
function render(){const r=rows.find(r=>r.concern===c.value&&r.lens===l.value&&r.choice===s.value);document.querySelector('#input').textContent=r.name+' · '+r.label+' · '+r.situation+' / 같은 합성 사주로 비교';document.querySelector('#reading').innerHTML=r.cuts.map(c=>'<article>'+c.html+'</article>').join('');const next=document.querySelector('#next');next.replaceChildren();for(const item of r.journey.characters.slice(0,2)){const p=document.createElement('p');p.textContent=item.name+' — '+item.question+' / '+item.reason;next.append(p)}const p=document.createElement('p');p.textContent=r.journey.paid?'유료 상세 질문: '+r.journey.paid.question:'이 경우 유료 후속 안내 없음';next.append(p)}
c.onchange=situations;l.onchange=situations;s.onchange=render;situations();
</script></html>'''
(OUT/'review.html').write_text(page,encoding='utf-8')
print(json.dumps(stats,ensure_ascii=False))
