from pathlib import Path
from urllib.request import Request,urlopen
from html.parser import HTMLParser
from html import unescape,escape
from concurrent.futures import ThreadPoolExecutor
import json,re
BASE='https://saju.megaload.co.kr'
out=Path(__file__).resolve().parents[1]/'output/self-knowledge-quality-20261013';out.mkdir(parents=True,exist_ok=True)
def api(path,body):
    with urlopen(Request(BASE+'/api/backend/v1/'+path,data=json.dumps(body).encode(),headers={'Content-Type':'application/json','Origin':BASE}),timeout=45) as r:return json.load(r)
def plain(value):return ' '.join(unescape(re.sub('<[^>]+>',' ',value)).split())
class Visible(HTMLParser):
    def __init__(self):super().__init__();self.hidden=0;self.text=[]
    def handle_starttag(self,tag,attrs):
        if tag=='details':self.hidden+=1
    def handle_endtag(self,tag):
        if tag=='details':self.hidden-=1
    def handle_data(self,data):
        if not self.hidden and data.strip():self.text.append(data.strip())
charts=[]
for birth in [(1993,11,25),(1978,7,31),(1984,4,5)]:
    charts.append((birth,api('chart',dict(zip(('year','month','day'),birth),hour=None,minute=None,sex='F',hour_known=False,birth_city='서울'))))
def sample(args):
    birth,chart,concern,topic=args
    hook=api('hook',dict(chart_id=chart['chart_id'],lens_id='pungun',concern=concern,topic=topic))
    report=api('report',dict(chart_id=chart['chart_id'],lens_id='pungun',concern=concern,tier='free',extras={'topic':topic}))
    segments=[s['reader_html'] for s in hook['segments']]
    core=next(c['reader_html'] for c in report['cuts'] if c['id']=='spine_depth')
    visible=Visible();visible.feed(core)
    return dict(birth=birth,concern=concern,version=report['reading_basis']['version'],headlines=[plain(re.search(r'<h3[^>]*>(.*?)</h3>',s,re.S).group(1)) for s in segments],first=[plain(s) for s in segments],free=visible.text,core_html=core,paid=report['free_journey']['paid'])
jobs=[(b,c,k,t) for b,c in charts for k,t in [('money',{'choice':'pay'}),('work',{'choice':'exam'}),('love',{})]]
with ThreadPoolExecutor(max_workers=3) as pool:rows=list(pool.map(sample,jobs))
(out/'live-samples.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
html='<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>실제 첫풀이·무료풀이 품질 검토</title><style>body{max-width:1000px;margin:35px auto;padding:0 20px;font:17px/1.9 system-ui;background:#faf7ef;color:#25382e}article{border:1px solid #acbba0;border-radius:12px;padding:20px;margin:18px 0}h1,h2,h3{line-height:1.5}select{font:inherit;padding:8px;max-width:100%}</style><h1>운영 첫풀이·무료풀이 원문 검토</h1><p>가상 생년월일 3개 × 급여·시험·연애 3개. 운영 API에서 새로 받은 원문입니다. 아래 무료 본문은 처음 펼쳐진 글만 보여줍니다.</p><select id="pick" aria-label="검토할 풀이"></select><h2>첫풀이</h2><div id="first"></div><h2>무료풀이</h2><article id="free"></article><script>const rows=DATA;const pick=document.querySelector("#pick");rows.forEach((r,i)=>{const o=document.createElement("option");o.value=i;o.textContent=r.birth.join("-")+" · "+r.concern;pick.append(o)});function draw(){const r=rows[pick.value];for(const k of ["first","free"]){const box=document.querySelector("#"+k);box.replaceChildren();r[k].forEach(t=>{const p=document.createElement(k==="first"?"article":"p");p.textContent=t;box.append(p)})}}pick.onchange=draw;draw();</script></html>'
(out/'live-reading-review.html').write_text(html.replace('DATA',json.dumps(rows,ensure_ascii=False).replace('<','\\u003c')),encoding='utf-8')
for row in rows:print(json.dumps({k:row[k] for k in ('birth','concern','version','headlines','first','free')},ensure_ascii=False))
