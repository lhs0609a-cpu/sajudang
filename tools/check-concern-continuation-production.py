from pathlib import Path
from urllib.request import Request,urlopen
import sys,json
root=Path(__file__).resolve().parents[1];out=root/(sys.argv[1] if len(sys.argv)>1 else 'output/concern-continuation-20261013')
manifest=json.loads((out/'release-manifest.json').read_text())
sys.path.insert(0,str(Path(manifest['release'])/'services/api'))
from engine.features import Features
from engine.rule_reading import RuleContext
from engine.concern_reading import present_hook_segments
BASE='https://saju.megaload.co.kr'
def api(path,body):
    with urlopen(Request(BASE+'/api/backend/v1/'+path,data=json.dumps(body).encode(),headers={'Content-Type':'application/json','Origin':BASE}),timeout=45) as response:return json.load(response)
chart=api('chart',dict(year=1993,month=11,day=25,hour=None,minute=None,sex='F',hour_known=False,birth_city='서울'))
f=Features(**chart['features']);checks=[]
for concern,topic in [('money',{}),('money',{'choice':'pay'}),('money',{'choice3':'keep'}),('money',{'choice':'invest'}),('money',{'choice':'estate'}),('work',{}),('work',{'choice':'exam'}),('love',{}),('people',{}),('dir',{}),('health',{})]:
    req=dict(chart_id=chart['chart_id'],lens_id='pungun',concern=concern,topic=topic)
    live=api('hook',req);expected=present_hook_segments(RuleContext(f,'pungun',concern,topic),[])
    assert [r['reader_html'] for r in live['segments']]==[r['reader_html'] for r in expected]
    assert all('data-complete-first-reading' in r['reader_html'] and 'teaser-mask' not in r['reader_html'] for r in live['segments'])
    cached=api('hook',req)
    assert cached['cached'] and cached['segments']==live['segments']
    checks.append(dict(concern=concern,topic=topic,exact_match=True,cache_current=True))
for topic in ({'choice5':'pause'},{'choice4':'overloaded'}):
    live=api('hook',dict(chart_id=chart['chart_id'],lens_id='pungun',concern='money',topic=topic))
    assert 'data-complete-first-reading' not in str(live)
revised=api('hook',dict(chart_id=chart['chart_id'],lens_id='pungun',concern='money',misses=1))
assert 'data-complete-first-reading' not in str(revised)
(out/'production-first-checks.json').write_text(json.dumps(dict(checks=checks,rest_and_rejection=True,actual_payment_executed=False),ensure_ascii=False,indent=2),encoding='utf-8')
print('11 live first readings match source; repeated cached requests, rest and rejected interpretation passed.')
