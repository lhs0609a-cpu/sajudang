"""Synthetic read-only production verification. No order or payment is created."""
from pathlib import Path
from collections import Counter
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from datetime import datetime,timezone
import sys,json,re,time
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'services/api'))
from engine.rule_reading import analyze
from consultation_quality import evaluate
from engine.features import Features
from engine.evidence_packet import LENS_AXES
from engine.reading_context import CONCERN_GROUP
OUT=ROOT/'output/free-value-20261005'
BASE='https://sajudang-api.fly.dev'
def request(path,body=None):
    req=Request(BASE+path,data=json.dumps(body).encode() if body is not None else None,headers={'Content-Type':'application/json'})
    with urlopen(req,timeout=60) as response:return json.load(response)
health=request('/health')
assert health['ok'] and health['store']['durable'] and health['db']['enabled']
birth=dict(year=1993,month=11,day=25,hour=None,minute=None,sex='F',hour_known=False,birth_city='서울')
chart=request('/v1/chart',birth);f=Features(**chart['features'])
checks=[];started=time.monotonic()
for concern in CONCERN_GROUP:
    spec=request('/v1/report/topic/'+concern+'?lens_id=pungun')
    topic={('choice' if n==1 else 'choice'+str(n)):spec['options'+('' if n==1 else str(n))][0]['id'] for n in range(1,4)}
    topic.update(choice4='ready',choice5='compare')
    for lid in LENS_AXES:
        payload=dict(chart_id=chart['chart_id'],lens_id=lid,concern=concern,tier='free',extras={'topic':topic})
        report=request('/v1/report',payload)
        audit=report['reading_basis']['interpretation']
        expected=analyze(f,lid,concern,topic)
        assert audit['fingerprint']==expected.packet['fingerprint'],(lid,concern,'fingerprint')
        assert audit['selected_rule']==expected.decision
        content_check=evaluate(report,expected)
        assert content_check['passed'],(lid,concern,content_check)
        free_ids={c['id'] for c in report['cuts']}
        assert {'spine_depth','concern_scale','concern_turn','spine_scene','lens_bridge'}<=free_ids
        assert not {'concern_scale','concern_turn'} & {c['id'] for c in report['locked']}
        core=next(c for c in report['cuts'] if c['id']=='spine_depth')
        assert 'data-free-analysis="complete"' in core['reader_html']
        paragraphs=re.findall(r'<p[^>]*>(.*?)</p>',core['reader_html'],re.S)
        assert len(paragraphs)==len(set(paragraphs)),(lid,concern,'duplicate')
        assert all(not {'html','reader_html'} & row.keys() for row in report['locked'])
        if lid=='dongja':assert not report['locked'] and not report['sells']
        checks.append(dict(lens=lid,concern=concern,rule=audit['selected_rule'],fingerprint=audit['fingerprint']))
    print(concern+': 20 character reports verified',flush=True)
payload=dict(chart_id=chart['chart_id'],lens_id='pungun',concern='money',topic={'choice3':'earn'})
hook=request('/v1/hook',payload)
assert [x['stage'] for x in hook['segments']]==['portrait','0','2']
assert all('teaser-mask' in x['html'] for x in hook['segments'])
summary=request('/v1/summary',payload)
report=request('/v1/report',{**payload,'extras':{'topic':payload['topic']},'tier':'free'})
assert summary['interpretation']==report['reading_basis']['interpretation']
for topic in ({'choice5':'pause'},{'choice4':'overloaded'}):
    report=request('/v1/report',{**payload,'extras':{'topic':topic},'tier':'free'})
    assert not report['practice']['suggestion_available'] and not report['free_journey']['paid']
try:
    result=request('/v1/report',{**payload,'tier':'all','session_id':'rule-release-no-entitlement'})
    assert result['tier']=='free','Unpaid request obtained paid content'
except HTTPError as exc:assert exc.code in (402,403)
result=dict(checked_at=datetime.now(timezone.utc).isoformat(),reports=len(checks),checks=checks,
    summary_consistent=True,masked_hook=True,rest_respected=True,entitlement_enforced=True,
    durable_store=True,elapsed_seconds=round(time.monotonic()-started,2))
(OUT/'production-api-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),'utf-8')
print(json.dumps({k:v for k,v in result.items() if k!='checks'},ensure_ascii=False))
