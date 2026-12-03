"""Generate reviewable first/free/paid prose, without claiming conversion scores."""
from datetime import date
from html import escape
from html.parser import HTMLParser
from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'services/api'))
from engine.calendar import build_chart
from engine.features import build_features
from engine.rule_reading import analyze,RuleContext
from engine.self_knowledge import build
from engine.self_current_problem import CASES,VERSION,COSTS
from engine.first_reading_teaser import segment
from engine.report import build_report
from engine.guard import scan
class Plain(HTMLParser):
 def __init__(self):super().__init__();self.parts=[]
 def handle_data(self,data):
  if data.strip():self.parts.append(data.strip())
def plain(html):
 p=Plain();p.feed(html);return '\n'.join(p.parts)
TOPICS={'saving':('money',{'choice3':'keep'}),'money':('money',{'choice':'pay'}),'biz':('money',{'choice':'biz'}),'invest':('money',{'choice':'invest'}),'work':('work',{}),'exam':('work',{'choice':'exam'}),'love':('love',{}),'people':('people',{}),'dir':('dir',{}),'health':('health',{}),'real_estate':('real_estate',{})}
out=ROOT/'output/current-problem-20261016';out.mkdir(parents=True,exist_ok=True)
f=build_features(build_chart(1993,11,25,None,None,'F',False),as_of=date(2026,10,16))
rows=[]
for topic,(concern,choice) in TOPICS.items():
 item=build(analyze(f,'pungun',concern,choice))
 for situation,c in CASES[topic].items():
  for ix,reason in enumerate(('a','b')):
   raw=dict(id=item['id'],answer='unsure',problem=dict(version=VERSION,topic=topic,situation=situation,reason=reason))
   extra=dict(topic=choice,self_knowledge=raw)
   free=build_report(f,'review','pungun','free',concern,extras=extra)
   paid=build_report(f,'review','pungun','all',concern,extras=extra)
   assert not scan(free) and not scan(paid)
   body=plain(next(x['html'] for x in paid['cuts'] if x['id']=='concern_pattern'))
   assert all(cost in body for cost in COSTS[(topic,situation)])
   rows.append(dict(topic=topic,situation=situation,reason=reason,first=[plain(segment(RuleContext(f,'pungun',concern,choice),s)['html']) for s in ('portrait','0','2')],free=plain(next(x['html'] for x in free['cuts'] if x['id']=='spine_depth')),paid=body,offer=free['free_journey']['paid']))
(out/'generated-readings.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
html='<!doctype html><meta charset="utf-8"><title>현재 고민별 실제 생성 글 검토</title><style>body{max-width:960px;margin:40px auto;padding:20px;font:17px/1.85 sans-serif;color:#252525}article{border-top:2px solid #ddd;padding:25px 0}pre{white-space:pre-wrap;font:inherit}summary{cursor:pointer;font-weight:bold}h1{font-size:26px}</style><h1>현재 고민별 실제 생성 글 · 32개 분기</h1><p>합성 입력 1건으로 11개 주제·16개 상황·이유 2개를 생성했습니다. 이 자료는 실제 출력 검토용이며 사용자 정확도나 결제 전환율 95점을 입증하지 않습니다.</p>'
for row in rows:
 html+='<article><h2>'+escape('/'.join(row[k] for k in ('topic','situation','reason')))+'</h2>'
 for title,text in [('첫풀이','\n\n'.join(row['first'])),('무료풀이',row['free']),('유료 실행 방법',row['paid']),('결제 안내',json.dumps(row['offer'],ensure_ascii=False,indent=2))]:
  html+='<details><summary>'+title+'</summary><pre>'+escape(text)+'</pre></details>'
 html+='</article>'
(out/'generated-readings.html').write_text(html,encoding='utf-8')
print(json.dumps(dict(samples=len(rows),topics=len(TOPICS),quality95_verified=False)))
