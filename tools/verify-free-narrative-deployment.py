"""Verify the promoted web and deployed API; update the existing review bundle."""
from pathlib import Path
import json, os, shlex, subprocess
from datetime import datetime, timezone
import httpx

ROOT=Path(__file__).resolve().parents[1]
FINAL=ROOT/'output/free-narrative-20261003/final'
REVISION='135863e7b16a69a1099e076ce63bbcc4ec913d9e4c94fb2b884dcd025864b76f'
DEPLOYMENT='dpl_3aowFHNukPX57LwrHpe28DHXfTo6'
code="import sys,json;sys.path.insert(0,'/app/services/api');from quality_revision import source_fingerprint;from engine.free_narrative import VERSION;from content_review import VERSION as REVIEW;print(json.dumps({'revision':source_fingerprint(),'narrative':VERSION,'review':REVIEW}))"
r=subprocess.run(['fly.exe','ssh','console','--app','sajudang-api','-C','python -c '+shlex.quote(code)],capture_output=True,text=True,encoding='utf-8',timeout=60,creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0)
assert r.returncode==0,r.stderr
release=next(json.loads(line) for line in r.stdout.splitlines() if line.startswith('{'))
assert release['revision']==REVISION,release
assert release['narrative']=='free-narrative-v1'
assert release['review']=='reader-design-v6-free-narrative'
with httpx.Client(timeout=30,follow_redirects=True) as client:
    page=client.get('https://saju.megaload.co.kr/pay?step=d0')
    assert page.status_code==200 and DEPLOYMENT in page.text
    assert client.get('https://sajudang-api.fly.dev/health').json()['ok']
release.update(frontend=DEPLOYMENT,production_promoted=True,verified_at=datetime.now(timezone.utc).isoformat())
FINAL.mkdir(exist_ok=True)
(FINAL/'production-release.json').write_text(json.dumps(release,indent=2),encoding='utf-8')
status_path=FINAL/'status.json'
status=json.loads(status_path.read_text(encoding='utf-8'))
status.update(production_promoted=True,api_blocker=None,production_verification=release)
status_path.write_text(json.dumps(status,indent=2),encoding='utf-8')
note=FINAL/'구현내용.txt'
text=note.read_text(encoding='utf-8')
start=text.index('배포 상태:')
note.write_text(text[:start]+'배포 상태: Fly.io 재로그인 후 API 배포와 웹 후보 승격을 완료했습니다. 운영 무료 풀이 페이지의 웹 배포 ID, API의 소스 지문과 무료 본문 버전, 관리자 기준 버전, 상태 확인을 통과했습니다. 실제 이용자 만족도를 검증한 결과는 아닙니다.\n',encoding='utf-8')
print(json.dumps(release))
