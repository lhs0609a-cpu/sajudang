from pathlib import Path
import os,json,subprocess,shlex
import httpx
out=Path(os.environ['LOCALAPPDATA'])/'sajudang-turning-points-review-20261007'
manifest=json.loads((out/'release-manifest.json').read_text(encoding='utf-8'))
code="import sys,json;sys.path.insert(0,'/app/services/api');from quality_revision import source_fingerprint;from engine.portrait_turning_points import READINGS;from engine.calendar import build_chart;from engine.features import build_features;from engine.report import build_report;from datetime import date;f=build_features(build_chart(1993,11,25,None,None,'F',False),as_of=date(2026,10,7));r=build_report(f,'synthetic-release-check','pungun','free','money');h=next(c['html'] for c in r['cuts'] if c['id']=='spine_depth');print(json.dumps({'fingerprint':source_fingerprint(),'authored_pairs':len(READINGS),'new_reading_visible':'data-turning-point=' in h,'scope':'in-memory synthetic report, no customer record or payment created'}))"
r=subprocess.run(['fly.exe','ssh','console','--app','sajudang-api','-C','python -c '+shlex.quote(code)],capture_output=True,text=True,encoding='utf-8',timeout=60,creationflags=subprocess.CREATE_NO_WINDOW)
assert r.returncode==0,r.stderr
live=next(json.loads(x) for x in r.stdout.splitlines() if x.startswith('{'))
assert live['fingerprint']==manifest['fingerprint']
assert live['new_reading_visible'] and live['authored_pairs']==20
with httpx.Client(timeout=35,follow_redirects=True) as client:
    assert client.get('https://sajudang-api.fly.dev/health').json()['ok']
    response=client.get('https://saju.megaload.co.kr/pay?step=d0')
    assert response.status_code==200
    assert 'dpl_2QJQauKvReujad4YTzEWsydgH1HJ' in response.text
    assert client.get('https://saju.megaload.co.kr/api/sales-status').json()['ready'] is True
browser=json.loads((out/'experiment-browser-check.json').read_text(encoding='utf-8'))
assert len(browser['checks'])==6 and not browser['errors']
live.update(url='https://saju.megaload.co.kr',web='dpl_2QJQauKvReujad4YTzEWsydgH1HJ',tests_passed=248,browser_cases=6,sales_ready=True,conversion_lift='not established')
live['api_image']='registry.fly.io/sajudang-api:deployment-01M4A6XQARC6PSHKGVWE57HNFA'
(out/'production-release.json').write_text(json.dumps(live,ensure_ascii=False,indent=2),encoding='utf-8')
assert (out/'reading-redesign.html').stat().st_size>10000
print(json.dumps(live,ensure_ascii=True))
os.startfile(str(out))
