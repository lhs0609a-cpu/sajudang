"""Inspectable synthetic examples; never represented as human acceptance tests."""
import json,sys
from pathlib import Path
from datetime import date
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'services/api'))
from engine.calendar import build_chart
from engine.features import build_features
from engine.reading_context import ReadingContext, FOCUS
from engine.concern_reading import NAMES
from engine.interpretation_plan import build,overview,depth,catalog
from engine.character_speech import render
from engine.reading_journey import SITUATIONS

out=ROOT/'output/interpretation-20261002';out.mkdir(parents=True,exist_ok=True)
rows=[]
for n,(year,month,day,hour,sex) in enumerate([(1993,11,25,None,'F'),(1984,6,3,9,'M'),(2000,2,17,12,'F')],1):
    f=build_features(build_chart(year,month,day,hour,0 if hour is not None else None,sex,hour is not None),as_of=date(2026,10,2))
    for concern in NAMES:
        for lens in FOCUS:
            choices=[None,{'choice':next(iter(SITUATIONS[concern]))},{'choice5':'pause'}]
            for state,topic in zip(['상황 미응답','상황 선택','쉬고 싶다는 답'],choices):
                ctx=ReadingContext(f,lens,concern,topic);p=build(ctx)
                rows.append(dict(chart='시험 구성 '+str(n),lens=lens,concern=NAMES[concern],state=state,
                                 rule_ids=p['unit_ids'],
                                 html=render(overview(ctx)+depth(ctx),lens,concern,sex)))
payload=json.dumps(rows,ensure_ascii=False).replace('<','\\u003c')
page='''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>사주 풀이 내용 비교</title>
<style>body{max-width:900px;margin:30px auto;padding:20px;background:#f6f4ec;color:#253129;font:17px/1.8 system-ui}select{padding:10px;margin:5px;max-width:100%}article{padding:24px;background:white;border:1px solid #ccc}h3{margin-top:26px}code{overflow-wrap:anywhere}</style>
<h1>사주 풀이 내용 비교</h1><p>시험용 출생 구성 3개 × 고민 7개 × 캐릭터 20개 × 응답 상태 3개. 실제 이용자 평가가 아닙니다. 아래 내용은 새 해석의 비교 자료이며 사주 전문가의 검수를 완료한 자료가 아닙니다.</p>
<p>핵심 풀이에는 장점·부담·예외 조건을, 상세 설명에는 두 역할의 관계와 계절·전체 비중을 연결했습니다. 현재 비교 화면은 두 설명을 함께 보여줍니다.</p>
<div id="filters"></div><p id="basis"></p><article id="reading"></article>
<script id="data" type="application/json">DATA</script><script>
const rows=JSON.parse(document.querySelector('#data').textContent),keys=['chart','concern','lens','state'];
const names={chart:'출생 구성',concern:'고민',lens:'캐릭터 ID',state:'응답 상태'};
for(const key of keys){const label=document.createElement('label');label.textContent=names[key];const select=document.createElement('select');select.id=key;for(const v of new Set(rows.map(r=>r[key]))){const o=document.createElement('option');o.textContent=v;o.value=v;select.append(o)}select.onchange=show;label.append(select);document.querySelector('#filters').append(label)}
function show(){const row=rows.find(r=>keys.every(k=>r[k]===document.getElementById(k).value));document.querySelector('#reading').innerHTML=row.html;document.querySelector('#basis').textContent='사용한 해석: '+row.rule_ids.join(' · ')}show();
</script></html>'''.replace('DATA',payload)
(out/'examples.html').write_text(page,encoding='utf-8')
(out/'catalog.json').write_text(json.dumps(catalog(),ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(dict(examples=len(rows),units=len(catalog()),file=str(out/'examples.html'))))
