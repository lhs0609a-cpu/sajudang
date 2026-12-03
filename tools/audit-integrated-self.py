from pathlib import Path
from urllib.request import Request,urlopen
from concurrent.futures import ThreadPoolExecutor
from html import unescape
import json,re

OUT=Path(__file__).resolve().parents[1]/'output/integrated-self-20261013'
BASE='https://saju.megaload.co.kr'
def api(path,body):
    with urlopen(Request(BASE+'/api/backend/v1/'+path,data=json.dumps(body).encode(),headers={'Content-Type':'application/json','Origin':BASE}),timeout=60) as r:return json.load(r)
def plain(s):return ' '.join(unescape(re.sub('<[^>]+>',' ',s)).split())
def chart(b):return b,api('chart',dict(zip(('year','month','day'),b),hour=None,minute=None,sex='F',hour_known=False,birth_city='서울'))
def sample(job):
    birth,c,concern,topic,mbti=job
    args=dict(chart_id=c['chart_id'],lens_id='pungun',concern=concern,axis4=mbti)
    h=api('hook',dict(args,topic=topic))
    r=api('report',dict(args,tier='free',extras={'topic':topic}))
    first=[plain(s['reader_html']) for s in h['segments']]
    core=next(c['reader_html'] for c in r['cuts'] if c['id']=='spine_depth')
    data=json.loads(unescape(re.search(r'data-self-reading="([^"]+)"',core).group(1)))
    return dict(birth=birth,concern=concern,mbti=mbti,version=r['reading_basis']['version'],first=first,first_chars=[len(t) for t in first],reading=data,paid=r['free_journey']['paid'])
with ThreadPoolExecutor(max_workers=3) as pool:
    charts=list(pool.map(chart,[(1993,11,25),(1978,7,31),(1984,4,5)]))
jobs=[]
for b,c in charts:
    for concern,topic in [('money',{'choice':'pay'}),('work',{'choice':'exam'}),('love',{})]:jobs.append((b,c,concern,topic,'INFP'))
    for mbti in ['ESTJ',None]:jobs.append((b,c,'money',{'choice':'pay'},mbti))
with ThreadPoolExecutor(max_workers=3) as pool:rows=list(pool.map(sample,jobs))
(OUT/'live-samples.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
summary=[]
for i in range(0,len(rows),5):
    base=rows[i];group=rows[i:i+5]
    summary.append(dict(birth=base['birth'],first=base['first'],first_chars=base['first_chars'],no_mbti_chars=group[4]['first_chars'],first_identical_across_concerns=all(x['first']==base['first'] for x in group[:3]),story_identical_across_concerns=all(x['reading']['story']==base['reading']['story'] for x in group[:3]),story_identical_when_mbti_changes=group[3]['reading']['story']==base['reading']['story'],narrative_changes_with_mbti=group[3]['reading']['narrative']['branches']!=base['reading']['narrative']['branches'],narrative_changes_with_concern=all(x['reading']['narrative']['branches']['b']['value']!=base['reading']['narrative']['branches']['b']['value'] for x in group[1:3]),period_unique_texts=len(set(x['text'] for x in base['reading']['periods'])),story_b=base['reading']['story']['b'],paid=base['paid']))
(OUT/'comparison.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps([dict(birth=x['birth'],first_chars=x['first_chars'],no_mbti_chars=x['no_mbti_chars'],first_identical_across_concerns=x['first_identical_across_concerns'],narrative_changes_with_mbti=x['narrative_changes_with_mbti'],narrative_changes_with_concern=x['narrative_changes_with_concern']) for x in summary],ensure_ascii=False))
