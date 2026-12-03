from pathlib import Path
import os,json,subprocess,shlex
import httpx
out=Path(os.environ['LOCALAPPDATA'])/'sajudang-concern-links-review-20261007'
manifest=json.loads((out/'release-manifest.json').read_text(encoding='utf-8'))
code="import sys,json;sys.path.insert(0,'/app/services/api');from quality_revision import source_fingerprint;from engine.portrait_concern_links import LINKS;from engine.calendar import build_chart;from engine.features import build_features;from engine.report import build_report;from datetime import date;f=build_features(build_chart(1993,11,25,None,None,'F',False),as_of=date(2026,10,7));r=build_report(f,'synthetic-release-check','pungun','free','love');paid=build_report(f,'synthetic-release-check','pungun','all','love');c=next(x for x in r['locked'] if x['id']=='concern_pattern');body=next(x['html'] for x in paid['cuts'] if x['id']=='concern_pattern');print(json.dumps({'fingerprint':source_fingerprint(),'context_scenes':sum(len(v) for v in LINKS.values()),'preview_is_paid_paragraph':c['reader_teaser'] in body,'scope':'in-memory synthetic report, no customer record or payment created'}))"
r=subprocess.run(['fly.exe','ssh','console','--app','sajudang-api','-C','python -c '+shlex.quote(code)],capture_output=True,text=True,encoding='utf-8',timeout=60,creationflags=subprocess.CREATE_NO_WINDOW)
assert r.returncode==0,r.stderr
live=next(json.loads(x) for x in r.stdout.splitlines() if x.startswith('{'))
assert live['fingerprint']==manifest['fingerprint']
assert live['preview_is_paid_paragraph'] and live['context_scenes']==100
deployment='dpl_FFS7KaX4BERw9rCm5RMwKsRgNag7'
with httpx.Client(timeout=35,follow_redirects=True) as client:
    assert client.get('https://sajudang-api.fly.dev/health').json()['ok']
    response=client.get('https://saju.megaload.co.kr/pay?step=d0')
    assert response.status_code==200 and deployment in response.text
    assert client.get('https://saju.megaload.co.kr/api/sales-status').json()['ready'] is True
browser=json.loads((out/'experiment-browser-check.json').read_text(encoding='utf-8'))
assert len(browser['checks'])==7 and not browser['errors']
live.update(url='https://saju.megaload.co.kr',web=deployment,tests_passed=448,preexisting_test_failures=7,browser_cases=7,sales_ready=True,conversion_lift='not established')
live['api_image']='registry.fly.io/sajudang-api:deployment-01M4A8E4WTRJG5257FWZGYY75N'
(out/'production-release.json').write_text(json.dumps(live,ensure_ascii=False,indent=2),encoding='utf-8')
assert (out/'reading-redesign.html').stat().st_size>10000
print(json.dumps(live,ensure_ascii=True))
os.startfile(str(out))
