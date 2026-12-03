"""Generate a reproducible review of actual rule-engine output, not a quality score."""
from pathlib import Path
from datetime import date
from collections import Counter
from html import unescape,escape
import sys,json,re,socket

def prohibit_network(*args,**kwargs):raise AssertionError("The rule audit must run without network access")
socket.socket.connect=prohibit_network
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'services/api'))
from engine.calendar import build_chart
from engine.features import build_features
from engine.rule_reading import analyze,conclusion,character,VERSION
from engine.evidence_packet import LENS_AXES
from engine.report import build_report
from engine.topic import ask_spec
from engine.concern_reading import NAMES
from engine.summary_current import build as summary
from engine import lens

OUT=ROOT/'output/rule-readings-20261004'
OUT.mkdir(parents=True,exist_ok=True)
def f(y,m,d):return build_features(build_chart(y,m,d,None,None,'F',False),as_of=date(2026,10,4))
def plain(s):return re.sub(r'\s+',' ',unescape(re.sub('<[^>]*>','',s))).strip()
charts=[f(1975+i*2,1+i%12,3+i) for i in range(12)]
base=f(1993,11,25)
topics={}
for concern in NAMES:
    spec=ask_spec(concern)
    topics[concern]={('choice' if n==1 else 'choice'+str(n)):spec['options'+('' if n==1 else str(n))][0]['id'] for n in range(1,4)}
    topics[concern].update(choice4='ready',choice5='compare')
samples=[];sensitivity=[]
for concern in NAMES:
    topic=topics[concern]
    plans=[analyze(chart,'pungun',concern,topic) for chart in charts]
    sensitivity.append(dict(concern=concern,charts=12,distinct_core_answers=len({conclusion(p) for p in plans}),
        selected_rules=dict(Counter(p.decision for p in plans))))
    for lid in LENS_AXES:
        report=build_report(base,'rule-audit',lid,'free',concern,extras={'topic':topic})
        core=next(c['html'] for c in report['cuts'] if c['id']=='spine_depth')
        paragraphs=[plain(x) for x in re.findall(r'<p[^>]*>(.*?)</p>',core,re.S)]
        duplicates=[text for text,count in Counter(paragraphs).items() if count>1]
        audit=report['reading_basis']['interpretation']
        other=summary(None,base,concern,lens_id=lid,topic=topic)
        assert audit==other['interpretation']
        assert all('html' not in row and 'reader_html' not in row for row in report['locked'])
        assert len([x for x in audit['alternatives'] if x['selected']])==1
        samples.append(dict(concern=concern,lens=lid,name=lens.public(lid)['name'],topic=topic,
            selected_rule=audit['selected_rule'],fingerprint=audit['fingerprint'],duplicates=duplicates,
            html=''.join('<h2>'+escape(c['title'])+'</h2>'+c['html'] for c in report['cuts'] if c['id'] in ('spine_depth','spine_scene','lens_bridge','solace','closing_cut')),
            locked_count=len(report['locked']),core_characters=len(plain(core))))
result=dict(version=VERSION,scope='20 characters × 7 concerns; 12 birth charts per fixed concern; unknown time; 2026-10-04',
    llm_calls=0,reports=len(samples),reports_with_exact_repeated_core_paragraphs=sum(bool(x['duplicates']) for x in samples),
    cross_surface_consistency=len(samples),sensitivity=sensitivity,samples=samples)
(OUT/'audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),'utf-8')
table=''.join('<tr><td>'+escape(NAMES[x['concern']])+'</td><td>12</td><td>'+str(x['distinct_core_answers'])+'</td><td>'+escape(', '.join(x['selected_rules']))+'</td></tr>' for x in sensitivity)
data=json.dumps(samples,ensure_ascii=False).replace('<','\\u003c')
html='''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>사주 근거 규칙 엔진 · 실제 풀이 검토</title><style>body{max-width:1000px;margin:40px auto;padding:22px;background:#f7f4eb;color:#263b32;font:16px/1.9 system-ui}h1,h2,h3{line-height:1.5}h2{margin-top:2.4em}td,th{border-bottom:1px solid #ccc;padding:12px;text-align:left}select{padding:12px;margin:10px;font:inherit}article{background:#fff;padding:28px;border-radius:16px}p{margin:1em 0}code{overflow-wrap:anywhere}nav{position:sticky;top:0;background:#f7f4eb;padding:12px}table{width:100%;font-size:14px}</style>
<h1>고정 답변 대신 근거로 결론을 선택하기</h1><p>생년월일 → 사주 계산 → 배치·생극·계절·시기 비교 → 우선 결론 선택 → 문장 구성. 외부 AI 호출 없이 동작합니다. 명리 규칙과 어휘·문법은 명시적으로 정의하며, 완성된 상황별 답변을 골라 붙이지 않습니다.</p>
<p>아래는 실제 새 코드로 생성한 140개 무료 풀이입니다. 예시 출생 정보는 1993-11-25, 여성, 시간 미상이며 시주는 제외했습니다. 검사 통과는 구현의 일관성에 관한 결과입니다. 사건 예측의 정확도나 AI보다 우수하다는 뜻은 아닙니다.</p>
<h2>생일을 바꿨을 때 핵심 결론도 바뀌는가</h2><p>직전 진단과 같은 12개 출생 정보·같은 선택지를 비교했습니다. 이전에는 모든 고민에서 핵심 답이 1종류였습니다. 새 결과에서는 이름이나 근거 줄을 제외한 결론 자체를 셉니다.</p>
<table><tr><th>고민</th><th>사주 수</th><th>결론 종류</th><th>실제로 선택된 규칙</th></tr>'''+table+'''</table>
<p>140개 무료 핵심 본문에서 동일 문단 반복: '''+str(result['reports_with_exact_repeated_core_paragraphs'])+'''건. 보고서와 요약의 판단 근거 일치: 140/140. 잠긴 항목의 전체 본문 전송: 0건.</p>
<nav><label>실제 풀이 선택 <select id="pick"></select></label><p id="trace"></p></nav><article id="reading"></article>
<p><a href="audit.json">전체 검사 데이터</a></p><script id="data" type="application/json">'''+data+'''</script><script>
const rows=JSON.parse(document.getElementById('data').textContent),pick=document.getElementById('pick');
rows.forEach((r,i)=>{const o=document.createElement('option');o.value=i;o.textContent=r.concern+' · '+r.name;pick.append(o)});
function show(){const r=rows[pick.value||0];document.getElementById('reading').innerHTML=r.html;document.getElementById('trace').textContent='선택한 규칙: '+r.selected_rule+' · 핵심 '+r.core_characters+'자 · 유료 목차 '+r.locked_count+'개';}pick.onchange=show;show();</script></html>'''
(OUT/'review.html').write_text(html,'utf-8')
print(json.dumps({k:v for k,v in result.items() if k!='samples'},ensure_ascii=False))
