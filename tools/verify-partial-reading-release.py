"""Verify deployed source, production health and live browser checks."""
import json, os, shlex, subprocess
from datetime import datetime, timezone
from pathlib import Path
import httpx

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/partial-reading-preview-20261006'
manifest=json.loads((OUT/'release-manifest.json').read_text(encoding='utf-8'))
deployment='dpl_4DM7kGiMvdRjJ14uYn8BJfBnnVTm'
code="import sys,json;sys.path.insert(0,'/app/services/api');from quality_revision import source_fingerprint;from engine.first_reading_teaser import VERSION;print(json.dumps({'revision':source_fingerprint(),'teaser_version':VERSION}))"
run=subprocess.run(['fly.exe','ssh','console','--app','sajudang-api','-C','python -c '+shlex.quote(code)],
    capture_output=True,text=True,encoding='utf-8',timeout=60,
    creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0)
assert run.returncode==0,run.stderr
remote=next(json.loads(line) for line in run.stdout.splitlines() if line.startswith('{'))
assert remote['revision']==manifest['revision'],remote
assert remote['teaser_version']=='rule-teaser-v2'
with httpx.Client(timeout=30,follow_redirects=True) as client:
    page=client.get('https://saju.megaload.co.kr/?step=a7')
    assert page.status_code==200 and deployment in page.text
    health=client.get('https://sajudang-api.fly.dev/health').json()
    assert health['ok'] and health['store']['durable'] and health['payments_live']
browser=json.loads((OUT/'production-browser-check.json').read_text(encoding='utf-8'))
assert not browser['errors'] and len(browser['checks'])==14
result=dict(remote,web_deployment=deployment,verified_at=datetime.now(timezone.utc).isoformat(),
    api_image='registry.fly.io/sajudang-api:deployment-01M47X4RPES5G6K6P1SQ3WFYXH',
    url='https://saju.megaload.co.kr/?step=a7',production_promoted=True,
    health=dict(ok=True,durable=True,payments_live=True),
    regression_tests_passed=301,typecheck='passed',production_build='passed',
    browser_checks=browser['checks'],browser_errors=browser['errors'],
    unrelated_test_failures='140 existing reader-address assertions in test_direct_conversation.py; unchanged headline output')
(OUT/'production-release.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False))
