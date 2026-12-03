from pathlib import Path
from urllib.request import Request,urlopen
import json,re
from html import unescape
BASE='https://saju.megaload.co.kr'
out=Path(__file__).resolve().parents[1]/'output/first-reading-hook-review-20261013'
out.mkdir(parents=True,exist_ok=True)
def api(path,body):
    with urlopen(Request(BASE+'/api/backend/v1/'+path,data=json.dumps(body).encode(),headers={'Content-Type':'application/json','Origin':BASE}),timeout=45) as response:return json.load(response)
def plain(html):return unescape(re.sub('<[^>]+>',' ',html)).strip()
rows=[]
for birth in [(1993,11,25),(1978,7,31),(1984,4,5)]:
    chart=api('chart',dict(zip(('year','month','day'),birth),hour=None,minute=None,sex='F',hour_known=False,birth_city='서울'))
    for concern,topic in [('money',{'choice':'pay'}),('work',{'choice':'exam'}),('love',{})]:
        hook=api('hook',dict(chart_id=chart['chart_id'],lens_id='pungun',concern=concern,topic=topic))
        segments=[s['reader_html'] for s in hook['segments']]
        row=dict(birth=birth,concern=concern,headlines=[plain(re.search(r'<h3[^>]*>(.*?)</h3>',s,re.S).group(1)) for s in segments],text=[plain(s) for s in segments],links=[link for s in segments for link in re.findall(r'href="([^"]+)"',s)])
        rows.append(row)
(out/'live-samples.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
for row in rows:print(json.dumps(row,ensure_ascii=True))
