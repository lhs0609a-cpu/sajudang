from pathlib import Path
from urllib.request import Request,urlopen
from html import unescape
import json,re,sys
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'output/integrated-self-20261013'
m=json.loads((OUT/'release-manifest.json').read_text(encoding='utf-8'))
sys.path.insert(0,str(Path(m['release'])/'services/api'))
from engine.features import Features
from engine.rule_reading import RuleContext,analyze
from engine.concern_reading import present_hook_segments
from engine.self_knowledge import build
from engine.report import build_report
from engine.first_reading_teaser import VERSION
BASE='https://saju.megaload.co.kr'
def api(path,body):
    with urlopen(Request(BASE+'/api/backend/v1/'+path,data=json.dumps(body).encode(),headers={'Content-Type':'application/json','Origin':BASE}),timeout=60) as r:return json.load(r)
chart=api('chart',dict(year=1993,month=11,day=25,hour=None,minute=None,sex='F',hour_known=False,birth_city='서울'))
f=Features(**chart['features']);checks=[]
for concern,topic in [('money',{'choice':'pay','choice3':'earn'}),('work',{'choice':'exam','choice4':'unclear'}),('love',{'choice':'dating','choice2':'talk'})]:
    for mbti in ['INFP','ESTJ',None]:
        ask=dict(chart_id=chart['chart_id'],lens_id='pungun',concern=concern,axis4=mbti,topic=topic)
        ctx=RuleContext(f,'pungun',concern,topic);ctx.axis4=mbti
        expected=present_hook_segments(ctx,[])
        live=api('hook',ask);again=api('hook',ask)
        assert [s['reader_html'] for s in live['segments']]==[s['reader_html'] for s in expected]
        assert live['segments']==again['segments'] and again['cached']
        p=analyze(f,'pungun',concern,topic);p.packet['self_mbti']=mbti;item=build(p)
        questions=[]
        for choice in ['a','b']:
            extras={'topic':topic,'self_knowledge':{'id':item['id'],'answer':'sometimes','choice':choice,'context':'evaluation'}}
            report=api('report',dict(chart_id=chart['chart_id'],lens_id='pungun',concern=concern,axis4=mbti,tier='all',session_id='integrated-unpaid-audit',extras=extras))
            assert report['tier']=='free'
            local=build_report(f,chart['chart_id'],'pungun','free',concern,axis4=mbti,extras=extras)
            assert [c['reader_html'] for c in report['cuts']]==[c['reader_html'] for c in local['cuts']]
            assert report['free_journey']==local['free_journey']
            assert not any('data-self-continuation' in c['reader_html'] for c in report['cuts'])
            preview=next(c for c in report['locked'] if c['id']=='concern_pattern')
            full=build_report(f,chart['chart_id'],'pungun','all',concern,axis4=mbti,extras=extras)
            paid=next(c for c in full['cuts'] if c['id']=='concern_pattern')
            assert unescape(preview['teaser']) in unescape(paid['reader_html'])
            questions.append(report['free_journey']['paid']['question'])
        assert questions[0]!=questions[1]
        checks.append(dict(concern=concern,mbti=mbti,first_exact=True,cache_exact=True,paid_branch_preview_exact=True,unpaid_blocked=True))
(OUT/'production-integrated-check.json').write_text(json.dumps(dict(teaser_version=VERSION,checks=checks,actual_payment_executed=False),ensure_ascii=False,indent=2),encoding='utf-8')
print('9 first readings, cache hits and 18 selected continuations match frozen source; unpaid bodies remain locked.')
