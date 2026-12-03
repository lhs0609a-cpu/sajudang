"""Render comparable real-engine samples; never equate structural checks to quality scores."""
from datetime import date
from html import escape
from html.parser import HTMLParser
from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'services/api'))
from engine.calendar import build_chart
from engine.features import build_features
from engine.rule_reading import analyze,RuleContext
from engine.personal_portrait import select
from engine.self_knowledge import build
from engine.self_recognition import VERSION
from engine.first_reading_teaser import segment
from engine.report import build_report

class Plain(HTMLParser):
    def __init__(self):super().__init__();self.parts=[]
    def handle_data(self,data):
        if data.strip():self.parts.append(data.strip())
def plain(html):
    p=Plain();p.feed(html);return '\n'.join(p.parts)

phase=sys.argv[1] if len(sys.argv)>1 else 'after'
if phase not in ('before','after'):raise SystemExit('before or after')
out=ROOT/(sys.argv[2] if len(sys.argv)>2 else 'output/purchase-value-20261016');out.mkdir(parents=True,exist_ok=True)
dest=out/(phase+'.json')
if phase=='before' and dest.exists():raise SystemExit('Baseline already exists; refusing overwrite')
charts={}
for year in range(1970,2000):
    for month in (1,4,7,10):
        f=build_features(build_chart(year,month,14,None,None,'F',False),as_of=date(2026,10,16))
        q=select(analyze(f,'pungun','money'))
        if q.secondary:charts.setdefault((q.primary,q.secondary),f)
cases=[('money',{'choice':'pay'}),('money',{'choice':'biz'}),('money',{'choice':'invest'}),('money',{'choice3':'keep'}),('work',{'choice':'exam'}),('work',{}),('love',{'choice':'conflict'}),('people',{'choice':'home'}),('dir',{'choice':'move'}),('real_estate',{})]
rows=[]
for i,(pair,f) in enumerate(charts.items()):
    concern,topic=cases[i%len(cases)]
    p=analyze(f,'pungun',concern,topic);item=build(p)
    for reason,outcome in [('a','eases'),('b','persists')]:
        extra={'topic':topic,'self_knowledge':dict(id=item['id'],answer='yes',choice=reason,recognition=dict(version=VERSION,reason=reason,outcome=outcome))}
        free=build_report(f,'review','pungun','free',concern,extras=extra)
        paid=build_report(f,'review','pungun','all',concern,extras=extra)
        cut=next(c for c in paid['cuts'] if c['id']=='concern_pattern')
        rows.append(dict(pair=pair,concern=concern,topic=topic,reason=reason,outcome=outcome,first=[plain(segment(RuleContext(f,'pungun',concern,topic),s)['html']) for s in ('portrait','0','2')],free=plain(next(c['html'] for c in free['cuts'] if c['id']=='spine_depth')),paid=plain(cut['html']),offer=free['free_journey']['paid']))
dest.write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
print(f'{phase}: {len(rows)} generated readings saved')
if phase=='after':
    before=json.loads((out/'before.json').read_text(encoding='utf-8'))
    assert len(before)==len(rows)==40
    page=['<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>40건 실제 풀이 전후 비교</title><style>body{max-width:1200px;margin:30px auto;padding:16px;font:16px/1.8 system-ui;background:#f6f5ee;color:#26372d}section{background:white;padding:20px;margin:20px 0}pre{white-space:pre-wrap;font:inherit}summary{padding:12px;cursor:pointer}.compare{display:grid;grid-template-columns:1fr 1fr;gap:24px}@media(max-width:700px){.compare{display:block}}</style><h1>20가지 성향 조합 · 40건 실제 생성 글 비교</h1><p>같은 입력의 변경 전·후입니다. 자동 점검 결과는 품질 점수나 결제 전환율이 아닙니다.</p>']
    for a,b in zip(before,rows):
        assert (tuple(a['pair']),a['concern'],a['reason'])==(tuple(b['pair']),b['concern'],b['reason'])
        page.append('<section><h2>'+escape(' / '.join(b['pair'])+' · '+b['concern']+' · '+b['reason']+' / '+b['outcome'])+'</h2>')
        for key,title in [('first','첫풀이'),('free','무료풀이'),('paid','유료 본문'),('offer','결제 전 약속')]:
            def text(row):return '\n\n'.join(row[key]) if key=='first' else json.dumps(row[key],ensure_ascii=False,indent=2) if key=='offer' else row[key]
            page.append('<details><summary>'+title+' 전후 비교</summary><div class="compare"><div><h3>변경 전</h3><pre>'+escape(text(a))+'</pre></div><div><h3>변경 후</h3><pre>'+escape(text(b))+'</pre></div></div></details>')
        page.append('</section>')
    (out/'review.html').write_text(''.join(page)+'</html>',encoding='utf-8')
