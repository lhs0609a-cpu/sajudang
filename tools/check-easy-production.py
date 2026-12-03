"""Verify deployed anonymous reading paths; never make a payment or public share."""
from pathlib import Path
from datetime import datetime,timezone
import json,httpx
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/all-pages-easy-20261001'
rows=[]
with httpx.Client(timeout=90,follow_redirects=True,headers={'Origin':'https://saju.megaload.co.kr'}) as client:
    def request(path,body=None,origin='https://saju.megaload.co.kr/api/backend'):
        r=client.get(origin+path) if body is None else client.post(origin+path,json=body)
        r.raise_for_status();d=r.json();rows.append({'path':path,'status':r.status_code});return d
    health=request('/health',origin='https://sajudang-api.fly.dev')
    birth=dict(year=1993,month=11,day=25,hour=None,minute=None,sex='F',hour_known=False,birth_city='서울')
    chart=request('/v1/chart',birth);cid=chart['chart_id']
    headings={}
    concerns=['work','money','love','people','health','dir','real_estate']
    for concern in concerns:
        common=dict(chart_id=cid,lens_id='pungun',concern=concern)
        h=request('/v1/hook',common)
        assert h['segments']
        assert all(s['reader_html']==s['html'] for s in h['segments'])
        assert all('겠소' not in s['no'] for s in h['segments'])
        headings[concern]=h['segments'][0]['html']
        report=request('/v1/report',{**common,'tier':'free'})
        assert report['tier']=='free'
        assert report['cuts'] and report['locked']
        assert all(not cut.get('html') and not cut.get('reader_html') for cut in report['locked'])
        summary=request('/v1/summary',common)
        assert summary['concern']==concern and not summary['hour_known']
        assert len(summary['pillars'])==3
        assert len(summary['three_lines'])==3
    assert headings['work']!=headings['real_estate']
    assert '주거 비용' in headings['real_estate']
    assert '단톡방' not in headings['real_estate']
    profiles=json.loads((ROOT/'apps/web/lib/character-profiles.json').read_text(encoding='utf-8'))
    for lens in profiles:
        common=dict(chart_id=cid,lens_id=lens,concern='real_estate')
        h=request('/v1/hook',common)
        assert '부동산' in h['segments'][0]['reader_html']
    spec=request('/v1/report/topic/real_estate?lens_id=pungun')
    topic={'choice5':spec['options5'][0]['id']}
    common=dict(chart_id=cid,lens_id='pungun',concern='real_estate')
    partial=request('/v1/report',{**common,'tier':'free','extras':{'topic':topic}})
    assert partial['reading_basis']['input_answers']
    daily=request('/v1/daily?chart_id='+cid+'&concern=real_estate')
    r=client.get('https://saju.megaload.co.kr');r.raise_for_status()
    result={'passed':True,'checked_at':datetime.now(timezone.utc).isoformat(),'checks':rows,
            'web_status':r.status_code,'actual_charge':False,'health':health,
            'concerns':len(concerns),'housing_lenses':len(profiles),
            'unknown_hour_pillars':3,'partial_answer_retained':True}
    (OUT/'production-smoke.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'passed':True,'api_requests':len(rows),'web_status':r.status_code}))
