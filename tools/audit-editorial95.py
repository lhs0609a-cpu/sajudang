"""Audit actual report output against explicit, limited design contracts."""
from pathlib import Path
from datetime import date
from html import escape
import json,sys,socket,re,os,ast
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'services/api'))
from engine.calendar import build_chart
from engine.features import build_features
from engine.evidence_packet import LENS_AXES
from engine.rule_reading import analyze
from engine import rule_consultation as c
from engine.report import build_report
from engine.topic import ask_spec,CONCERNS
from engine import lens
from consultation_quality import evaluate,CRITERIA,paragraphs

def no_network(*a,**kw):raise AssertionError('This audit must not call any model or remote service')
socket.socket.connect=no_network
OUT=Path(os.environ.get('READING_REVIEW_OUTPUT',str(ROOT/'output/editorial95-20261005')));OUT.mkdir(parents=True,exist_ok=True)
before=json.loads((OUT/'before.json').read_text(encoding='utf-8'))
old={(x['concern'],x['lens']):x['html'] for x in before['samples']}
results=[];samples=[]
for i in range(12):
    y,m,d=(1993,11,25) if i==0 else (1971+i*3,1+i%12,2+i*2)
    h=None if i%2==0 else 7+i%12
    f=build_features(build_chart(y,m,d,h,0 if h is not None else None,'F' if i%2==0 else 'M',h is not None),as_of=date(2026,10,5))
    for concern in CONCERNS:
        spec=ask_spec(concern)
        topic={('choice' if n==1 else 'choice'+str(n)):spec['options'+('' if n==1 else str(n))][i%len(spec['options'+('' if n==1 else str(n))])]['id'] for n in range(1,4)}
        characters=LENS_AXES
        for lid in characters:
            plan=analyze(f,lid,concern,topic)
            report=build_report(f,'editorial-audit',lid,'free',concern,extras={'topic':topic})
            result=evaluate(report,plan)
            result.update(case=f'{i}-{concern}-{lid}',lens=lid,concern=concern,rule=plan.decision,topic=topic)
            results.append(result)
            if i==0:
                by_id={x['id']:x for x in report['cuts']}
                body=''.join('<h2>'+escape(by_id[k]['title'])+'</h2>'+by_id[k]['html'] for k in ('spine_depth','concern_scale','concern_turn','spine_scene','lens_bridge','solace','closing_cut') if k in by_id)
                paid=build_report(f,'editorial-audit',lid,'all',concern,extras={'topic':topic})
                paid_body=''.join('<h2>'+escape(x['title'])+'</h2>'+x['html'] for x in paid['cuts'] if x['id'] not in {row['id'] for row in report['cuts']})
                samples.append(dict(paid_html=paid_body,name=lens.public(lid)['name'],concern=concern,lens=lid,html=body,before=old[(concern,lid)],result=result))
    print(f'Chart {i+1}/12: {len(results)} reports checked',flush=True)

# Vary every goal for Pungun on fixed facts. Includes absent time, declined
# interpretation, rest and rejected contact as separate executable tests.
for concern in CONCERNS:
    spec=ask_spec(concern)
    for option in spec['options3']:
        topic={'choice3':option['id']}
        p=analyze(f,'pungun',concern,topic)
        report=build_report(f,'editorial-goal','pungun','free',concern,extras={'topic':topic})
        result=evaluate(report,p);result.update(case=concern+'-'+option['id'],lens='pungun',concern=concern,rule=p.decision,topic=topic)
        results.append(result)

data=dict(version=c.VERSION,target=95,overall_quality_score=None,target_met=False,score_kind='quality unmeasured; automatic checks are pass/fail only',
 automatic_checks=CRITERIA,
 source_criteria=['docs/43_상담문_품질개선_설계.md','docs/21_쉬운말_기준.md','services/api/content_review.py','seed/quality95-rubric.json'],
 reports=len(results),automatic_failures=sum(not x['passed'] for x in results),
 human_quality='not measured; independent reader comprehension and emotional impact remain unmeasured',
 llm_calls=0,results=results,samples=samples)
(OUT/'audit.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
encoded=json.dumps(samples,ensure_ascii=False).replace('<','\\u003c')
rubric=''.join(f'<li>{escape(v)}</li>' for v in CRITERIA.values())
original=json.loads((ROOT/'seed/quality95-rubric.json').read_text(encoding='utf-8'))
from content_review import CRITERIA as reader
status=dict(target=95,overall_score=None,target_met=False,reason='Original full criteria have NOT all been evaluated; no overall 95-point claim.',reader_criteria=[dict(**x,score=None,status='unmeasured') for x in reader],service_quality=[dict(title=x[0],score=None,status='unmeasured',required_checks=x[1]) for x in original['quality']],journey=[dict(title=x[0],route=x[1],score=None,status='unmeasured',required_checks=x[2]) for x in original['dropout']],unmeasured=original['unmeasured'])
(OUT/'full-criteria-status.json').write_text(json.dumps(status,ensure_ascii=False,indent=2),encoding='utf-8')
original_list=''.join('<li>'+escape(x['title'])+' — 점수 미측정</li>' for x in reader)
baseline_label=escape(before.get('label','2026-10-04 검토 자료. 일부 선택지·성별·기준일이 다른 과거 원고입니다.'))
html='''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>풍운도령 무료 상담 · 개선 검토 중 · 전체 품질 미측정</title><style>body{max-width:1350px;margin:32px auto;padding:20px;background:#f5f1e7;color:#20372b;font:16px/1.9 system-ui}h1,h2,h3{line-height:1.5}h3{margin-top:2em}nav{position:sticky;top:0;padding:12px;background:#f5f1e7;z-index:1}select{font:inherit;max-width:100%;padding:12px}main{display:grid;grid-template-columns:1fr 1fr;gap:24px}article{padding:26px;background:white;border-radius:12px;min-width:0}p{overflow-wrap:anywhere}details{font-size:14px;color:#536459;margin:20px 0}summary{cursor:pointer;min-height:44px}small{color:#526355}@media(max-width:800px){main{grid-template-columns:1fr}}</style>
<h1>무료풀이 전후 비교 · 20개 캐릭터 × 7개 고민</h1><p>핵심 판단 · 강점 활용 · 결과로 이어지는 과정 · 구체적인 적용 예시 · 다섯 역할과 세부 십신 · 올해의 상세 분석 · 현재와 다음 대운 · 상담자의 추가 관점.</p>
<p>전체 품질 95점은 아직 달성으로 판정하지 않았습니다. 아래 10개 자동검사는 합격/실패만 기록하며 품질 점수로 환산하지 않습니다. 원래 기준은 본문 기존 13개와 추가 8개·서비스 품질 12개·이용 흐름 28개이며, 감동·이해도·문학적 완성도는 미측정입니다.</p>
<details><summary>평가 항목과 미측정 범위</summary><ul>'''+rubric+'''</ul><p>기존 기준: docs/43, docs/21, content_review.py, quality95-rubric.json. 실제 독자 이해도와 정서 반응은 별도 평가가 필요합니다. 사주 해석은 전통적 상징 해석이며 생활 사건의 측정값이 아닙니다.</p></details>
<details><summary>본문 검토 기준 21개 (기존 13개 유지)</summary><ol>'''+original_list+'''</ol><a href="full-criteria-status.json">서비스 12개·이용 흐름 28개를 포함한 전체 상태</a></details><p id="total">자동검사 대상 '''+str(len(results))+'''건 · 실패 '''+str(data['automatic_failures'])+'''건 · 전체 품질 점수: 미측정</p>
<nav><label>캐릭터·고민 선택 <select id="pick"></select></label><p id="trace"></p></nav>
<main><article><h2>이전 배포 본문</h2><small>'''+baseline_label+'''</small><div id="before"></div></article><article><h2>개선 본문</h2><div id="reading"></div><details><summary>이 사례의 실제 유료 추가 본문</summary><div id="paid"></div></details></article></main>
<script id="data" type="application/json">'''+encoded+'''</script><script>const rows=JSON.parse(document.getElementById('data').textContent),pick=document.getElementById('pick');rows.forEach((r,i)=>{const o=document.createElement('option');o.value=i;o.textContent=r.name+' · '+r.concern;pick.append(o)});function show(){const r=rows[pick.value||0];document.getElementById('before').innerHTML=r.before;document.getElementById('reading').innerHTML=r.html;document.getElementById('paid').innerHTML=r.paid_html;document.getElementById('trace').textContent='자동검사 '+(r.result.passed?'통과':'실패')+' · '+r.result.rule+' · 전체 품질 점수 미측정';}pick.onchange=show;show();</script></html>'''
(OUT/'review.html').write_text(html,encoding='utf-8')
print(json.dumps({k:v for k,v in data.items() if k not in ('results','samples')},ensure_ascii=False))
if data['automatic_failures']:
    print(json.dumps([x for x in results if not x['passed']][:12],ensure_ascii=False));sys.exit(1)
