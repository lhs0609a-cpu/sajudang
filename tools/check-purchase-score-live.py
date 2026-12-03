from pathlib import Path
from urllib.request import Request,urlopen
from html import unescape
from datetime import datetime,timezone
import json,re,sys
out=Path(__file__).resolve().parents[1]/(sys.argv[1] if len(sys.argv)>1 else 'output/purchase-score-20261016')
out.mkdir(parents=True,exist_ok=True)
base='https://saju.megaload.co.kr'
def call(path,body):
    with urlopen(Request(base+'/api/backend/v1/'+path,data=json.dumps(body).encode(),headers={'Content-Type':'application/json','Origin':base}),timeout=60) as r:return json.load(r)
records=[]
for birth,concern,topic in [(dict(year=1993,month=11,day=25),'money',{'choice':'pay'}),(dict(year=1988,month=4,day=14),'work',{'choice':'exam'})]:
    chart=call('chart',dict(birth,hour=None,minute=None,sex='F',hour_known=False,birth_city='서울'))
    args=dict(chart_id=chart['chart_id'],lens_id='pungun',concern=concern)
    hook=call('hook',dict(args,topic=topic))
    html=''.join(s.get('reader_html',s.get('html','')) for s in hook['segments'])
    ident=unescape(re.search(r'data-self-id="([^"]+)"',html).group(1))
    for reason,outcome in [('a','eases'),('b','persists')]:
        response=dict(id=ident,answer='yes',choice=reason,recognition=dict(version='recognition-v1',reason=reason,outcome=outcome))
        report=call('report',dict(args,tier='free',extras={'topic':topic,'self_knowledge':response}))
        assert report['reading_basis']['version']==(sys.argv[2] if len(sys.argv)>2 else 'rule-reading-v31-concrete-paid-value')
        assert all('html' not in c and 'reader_html' not in c for c in report['locked'])
        records.append(dict(synthetic_birth=birth,concern=concern,topic=topic,response=response,hook=hook,report=report))
result=dict(origin=base,checked_at=datetime.now(timezone.utc).isoformat(),actual_payment_executed=False,records=records)
(out/'live-generated.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
for r in records:print(json.dumps(dict(concern=r['concern'],outcome=r['response']['recognition']['outcome'],offer=r['report']['free_journey']['paid']),ensure_ascii=False))
