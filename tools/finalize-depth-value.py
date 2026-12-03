from pathlib import Path
import os,json,subprocess,shlex
import httpx
out=Path(os.environ['LOCALAPPDATA'])/'sajudang-depth-value-review-20261007'
manifest=json.loads((out/'release-manifest.json').read_text(encoding='utf-8'))
code="import sys,json;sys.path.insert(0,'/app/services/api');from quality_revision import source_fingerprint;from engine.paid_decision_comparison import CASES;from engine.calendar import build_chart;from engine.features import build_features;from engine.report import build_report;from datetime import date;f=build_features(build_chart(1993,11,25,None,None,'F',False),as_of=date(2026,10,7));free=build_report(f,'synthetic-release-check','pungun','free','love');paid=build_report(f,'synthetic-release-check','pungun','all','love');h=next(x['html'] for x in free['cuts'] if x['id']=='spine_depth');pc=next(x['html'] for x in paid['cuts'] if x['id']=='concern_pattern');print(json.dumps({'fingerprint':source_fingerprint(),'paid_topics':len(CASES),'free_distinction':'data-natal-distinction' in h,'paid_comparison':'data-paid-route' in pc,'no_paid_body_in_free':not any('data-paid-route' in x['html'] for x in free['cuts']),'scope':'in-memory synthetic reports; no customer record or payment created'}))"
r=subprocess.run(['fly.exe','ssh','console','--app','sajudang-api','-C','python -c '+shlex.quote(code)],capture_output=True,text=True,encoding='utf-8',timeout=60,creationflags=subprocess.CREATE_NO_WINDOW)
assert r.returncode==0,r.stderr
live=next(json.loads(x) for x in r.stdout.splitlines() if x.startswith('{'))
assert live['fingerprint']==manifest['fingerprint']
assert live['free_distinction'] and live['paid_comparison'] and live['no_paid_body_in_free'] and live['paid_topics']==10
deployment='dpl_FFS7KaX4BERw9rCm5RMwKsRgNag7'
with httpx.Client(timeout=35,follow_redirects=True) as client:
    assert client.get('https://sajudang-api.fly.dev/health').json()['ok']
    response=client.get('https://saju.megaload.co.kr/pay?step=d0')
    assert response.status_code==200 and deployment in response.text
    assert client.get('https://saju.megaload.co.kr/api/sales-status').json()['ready'] is True
browser=json.loads((out/'experiment-browser-check.json').read_text(encoding='utf-8'))
assert len(browser['checks'])==11 and not browser['errors']
live.update(url='https://saju.megaload.co.kr',web=deployment,tests_passed=701,preexisting_test_failures_excluded=7,browser_flow_cases=8,paid_html_layout_fixtures=3,sales_ready=True,conversion_lift='not established')
live['api_image']='registry.fly.io/sajudang-api:deployment-01M4ACY0Q63DQMKTZNB7QE7WEM'
(out/'production-release.json').write_text(json.dumps(live,ensure_ascii=False,indent=2),encoding='utf-8')
assert (out/'quality-review.html').stat().st_size>10000
print(json.dumps(live,ensure_ascii=True))
os.startfile(str(out))
