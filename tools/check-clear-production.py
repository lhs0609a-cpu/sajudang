"""Read-only production verification of all twenty speakers; no charges/shares."""
from pathlib import Path
import sys,json,httpx,os
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'services/api'))
from engine.character_speech import DATA,render,VERSION
from engine.reading_journey import OPENINGS
OUT=ROOT/'output/page-clarity-20261002';OUT.mkdir(parents=True,exist_ok=True)
rows=[]
with httpx.Client(timeout=90,follow_redirects=True,headers={'Origin':'https://saju.megaload.co.kr'}) as client:
    def request(path,body=None):
        url='https://saju.megaload.co.kr/api/backend'+path
        r=client.get(url) if body is None else client.post(url,json=body)
        r.raise_for_status();rows.append({'path':path,'status':r.status_code});return r.json()
    for sex,known in [('F',False),('M',True)]:
        c=request('/v1/chart',dict(year=1993,month=11,day=25,hour=15 if known else None,minute=55 if known else None,sex=sex,hour_known=known,birth_city='서울'))
        for lid in DATA['characters']:
            body=dict(chart_id=c['chart_id'],lens_id=lid,concern='real_estate')
            h=request('/v1/hook',body)
            expected=render(OPENINGS['real_estate'],lid,'real_estate',sex)
            assert h['speech_version']==VERSION
            assert [s['response_kind'] for s in h['segments']]==['continue','experience','continue']
            assert expected in h['segments'][0]['html'],(lid,'hook speaker')
            assert h['segments'][0]['no']==render(DATA['characters'][lid]['no'],lid,'real_estate',sex)
            r=request('/v1/report',{**body,'tier':'free'})
            assert r['speech_version']==VERSION and r['tier']=='free'
            assert r['opening']==expected,(lid,'report speaker')
            assert all('html' not in cut and 'reader_html' not in cut for cut in r['locked'])
            s=request('/v1/summary',body)
            assert s['speech_version']==VERSION
            assert len(s['pillars'])==(4 if known else 3)
            print(sex,lid,'verified',flush=True)
    web=client.get('https://saju.megaload.co.kr');web.raise_for_status()
    deployment=os.environ['SJD_WEB_DEPLOYMENT']
    assert deployment in web.text,'Production domain has a different deployment'
    result={'passed':True,'characters':20,'birth_cases':2,'api_requests':len(rows),'checks':rows,
            'web_deployment':deployment,'checked_at':datetime.now(timezone.utc).isoformat(),'actual_charge':False}
    (OUT/'production-smoke.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'passed':True,'characters':20,'api_requests':len(rows)}))
