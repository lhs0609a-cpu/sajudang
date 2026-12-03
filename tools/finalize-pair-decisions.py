from pathlib import Path
import os,sys,json,subprocess,shlex,hashlib
import httpx
out=Path(os.environ['LOCALAPPDATA'])/'sajudang-pair-decisions-review-20261007'
manifest=json.loads((out/'release-manifest.json').read_text(encoding='utf-8'))
root=Path(__file__).resolve().parents[1]
assert all(hashlib.sha256((root/f).read_bytes()).hexdigest()==h for f,h in manifest['files'].items())
code="import sys,json;sys.path.insert(0,'/app/services/api');from quality_revision import source_fingerprint;from engine.paid_pair_decisions import DECISIONS;from engine.paid_specialist_decisions import ROWS;from engine.paid_pair_followup import ROWS as FOLLOWUPS;from engine.calendar import build_chart;from engine.features import build_features;from engine.report import build_report;from datetime import date;f=build_features(build_chart(1993,11,25,None,None,'F',False),as_of=date(2026,10,7));free=build_report(f,'synthetic-release-check','pungun','free','love');paid=build_report(f,'synthetic-release-check','pungun','all','love');pc=next(x['html'] for x in paid['cuts'] if x['id']=='concern_pattern');locked=next(x for x in free['locked'] if x['id']=='concern_pattern');print(json.dumps({'fingerprint':source_fingerprint(),'pair_decisions':sum(len(x) for x in DECISIONS.values()),'specialist_decisions':sum(len(x) for x in ROWS.values()),'pair_followups':sum(len(x) for x in FOLLOWUPS.values()),'paid_personal_decision':'data-paid-pair' in pc,'preview_present_in_paid':locked['reader_teaser'] in pc,'no_paid_body_in_free':not any('data-paid-pair' in x['html'] for x in free['cuts']),'scope':'in-memory synthetic reports; no customer record or payment created'}))"
result=subprocess.run(['fly.exe','ssh','console','--app','sajudang-api','-C','python -c '+shlex.quote(code)],capture_output=True,text=True,encoding='utf-8',timeout=60,creationflags=subprocess.CREATE_NO_WINDOW)
assert result.returncode==0,result.stderr
live=next(json.loads(x) for x in result.stdout.splitlines() if x.startswith('{'))
assert live['fingerprint']==manifest['fingerprint']
assert all(live[k] for k in ('paid_personal_decision','preview_present_in_paid','no_paid_body_in_free'))
assert (live['pair_decisions'],live['specialist_decisions'],live['pair_followups'])==(100,25,40)
deployment='dpl_FFS7KaX4BERw9rCm5RMwKsRgNag7'
with httpx.Client(timeout=35,follow_redirects=True) as client:
    assert client.get('https://sajudang-api.fly.dev/health').json()['ok']
    response=client.get('https://saju.megaload.co.kr/pay?step=d0')
    assert response.status_code==200 and deployment in response.text
    assert client.get('https://saju.megaload.co.kr/api/sales-status').json()['ready'] is True
browser=json.loads((out/'experiment-browser-check.json').read_text(encoding='utf-8'))
assert len(browser['checks'])==11 and not browser['errors']
live.update(url='https://saju.megaload.co.kr',web=deployment,tests_passed=734,preexisting_test_failures_excluded=7,browser_flow_cases=8,paid_html_layout_fixtures=3,sales_ready=True,conversion_lift='not established',api_image=sys.argv[1])
(out/'production-release.json').write_text(json.dumps(live,ensure_ascii=False,indent=2),encoding='utf-8')
assert (out/'quality-review.html').stat().st_size>10000
assert len(json.loads((out/'actual-pair-matrix.json').read_text(encoding='utf-8')))==20
print(json.dumps(live,ensure_ascii=True))
os.startfile(str(out))
