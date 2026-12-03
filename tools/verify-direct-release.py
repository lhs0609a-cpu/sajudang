"""Read-only production checks; keep synthetic browser evidence separate."""
from pathlib import Path
import json, subprocess, shlex
import httpx

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/direct-reading-20261002'
DEPLOY='dpl_DuAh5EvMGRPLxq7bXzuaifoNeyJ9'
REVISION='b249ab7ac3aea939fc7ed75639c6ef117655c9f8563c6427bcaa81c2e0aa818e'
for folder in ('all-pages','salary-rest','admin-review','final-layout','character-journeys'):
    result=json.loads((OUT/folder/'results.json').read_text(encoding='utf-8'))
    assert result['complete'] and not result['errors'],folder
    assert not any(row.get('error') or row.get('screenshot_error') or row.get('geometry',{}).get('overflow') for row in result['rows']),folder
assert '524 passed' in (ROOT/'direct-final-tests.log').read_text(encoding='utf-16')
assert '551 passed' in (ROOT/'direct-regression-tests.log').read_text(encoding='utf-16')
code="import sys,json;sys.path.insert(0,'/app/services/api');from quality_revision import source_fingerprint;import content_review;from engine.concern_reading import VERSION;print(json.dumps({'revision':source_fingerprint(),'criteria':len(content_review.CRITERIA),'standards_version':content_review.VERSION,'reading_version':VERSION}))"
r=subprocess.run(['fly.exe','ssh','console','--app','sajudang-api','-C','python -c '+shlex.quote(code)],capture_output=True,text=True,encoding='utf-8',timeout=60)
assert r.returncode==0,r.stderr
data=next(json.loads(line) for line in r.stdout.splitlines() if line.startswith('{'))
assert data['revision']==REVISION and data['criteria']==13,data
with httpx.Client(timeout=30,follow_redirects=True) as client:
    page=client.get('https://saju.megaload.co.kr/pay?step=d0')
    assert page.status_code==200 and DEPLOY in page.text
    assert client.get('https://saju.megaload.co.kr/admin').status_code==200
    assert client.get('https://sajudang-api.fly.dev/health').json()['ok']
    assert client.get('https://sajudang-api.fly.dev/v1/admin/content-review').status_code in (401,403)
data.update(frontend=DEPLOY,url='https://saju.megaload.co.kr',api_image='registry.fly.io/sajudang-api:deployment-01M3XJDD2SZ4APRESEGVR6HG0X',browser_environment='Candidate frontend + isolated synthetic API; not a production account or payment test')
(OUT/'production-release.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(data,ensure_ascii=False))
