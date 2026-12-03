"""Read-only release checks and curated review artifacts."""
from pathlib import Path
import json, os, subprocess, shlex, shutil
import httpx

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/first-payoff-20261002'
FINAL=OUT/'final'
REVISION='1855611d80b6659a695093d9f9ade9a464fe8b8298fbb1b989526e93b5a67ed6'
DEPLOYMENT='dpl_7Hfvxhs4W5hNR9jJ8visC7BEWNJE'
IMAGE='registry.fly.io/sajudang-api:deployment-01M3XZQNR6Q9VNA3DGN54TRRK5'

journey=json.loads((OUT/'candidate-journey/results.json').read_text(encoding='utf-8'))
assert journey['complete'] and not journey['errors'] and len(journey['rows'])==4
content=json.loads((OUT/'candidate-content/results.json').read_text(encoding='utf-8'))
assert len(content['rows'])==4
for row in content['rows']:
    assert not row.get('error') and not row.get('screenshot_error'),row['route']
    assert not row['geometry']['overflow']
test_log=(ROOT/'first-payoff-tests.log').read_text(encoding='utf-16')
assert '685 passed' in test_log and 'failed' not in test_log
code="import sys,json;sys.path.insert(0,'/app/services/api');from quality_revision import source_fingerprint;from engine.concern_reading import VERSION;from content_review import VERSION as REVIEW;print(json.dumps({'revision':source_fingerprint(),'reading':VERSION,'review':REVIEW}))"
r=subprocess.run(['fly.exe','ssh','console','--app','sajudang-api','-C','python -c '+shlex.quote(code)],capture_output=True,text=True,encoding='utf-8',timeout=60,creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0)
assert r.returncode==0,r.stderr
release=next(json.loads(line) for line in r.stdout.splitlines() if line.startswith('{'))
assert release['revision']==REVISION,release
with httpx.Client(timeout=30,follow_redirects=True) as client:
    page=client.get('https://saju.megaload.co.kr')
    assert page.status_code==200 and DEPLOYMENT in page.text
    assert client.get('https://sajudang-api.fly.dev/health').json()['ok']
FINAL.mkdir(exist_ok=True)
release.update(frontend=DEPLOYMENT,api_image=IMAGE,browser='Candidate frontend with isolated synthetic API; no real payment or user records')
(FINAL/'production-release.json').write_text(json.dumps(release,indent=2),encoding='utf-8')
for name in ('candidate-content','candidate-journey'):
    shutil.copy2(OUT/name/'results.json',FINAL/f'{name}.json')
for width in (390,1366):
    shutil.copy2(OUT/'candidate-content'/f'{width}-2f3f737465703d6137-default.png',FINAL/f'{width}-첫풀이.png')
(FINAL/'tests.txt').write_text(test_log,encoding='utf-8')
(FINAL/'수정내용.txt').write_text('''첫 풀이에서 핵심 질문을 먼저 보여주도록 수정했습니다.

20개 캐릭터의 말투를 유지하고 7개 고민에 적용했습니다. 큰 안내와 중복 진행 설명을 줄이고, 계산한 성향과 고민에서 생길 수 있는 구체적인 차이를 먼저 읽게 했습니다.
다음 버튼에는 이어서 답할 질문을 적었습니다. 다음 무료 풀이에서 해당 질문을 답합니다. 알려주지 않은 경험을 실제 경험으로 단정하지 않습니다.
돈 고민의 연도는 현재 사주 연도부터 5년 안의 해 글자를 비교해 돈을 뜻하는 글자가 처음 나오는 경우에만 표시합니다. 실제 수입 예측이나 가장 돈을 잘 버는 해라는 뜻이 아닙니다. 선택 기준과 계산 글자는 접힌 근거에서 확인할 수 있습니다.
무료 풀이와 근거는 계속 읽을 수 있으며, 첫 질문의 답을 결제로 막지 않습니다.
관리자 내용 기준에 첫 발견, 다음 질문의 실제 답, 근거 없는 연도 단정 금지를 반영했습니다.

검증: 자동 검증 685건, TypeScript 검사, 배포 빌드 통과. 모바일·PC 첫 풀이와 무료 상세 페이지를 확인했습니다. 미응답·시험·휴식·월급 수입/쉬고 싶은 상황에서 다음 내용과 선택 보존을 확인했습니다.
브라우저 확인은 배포 후보 웹과 격리한 합성 API로 진행했습니다. 실제 이용자 만족도나 전환율을 검증한 결과는 아닙니다. 운영 웹과 API 배포 버전 및 상태를 별도로 확인했습니다.
이번 변경은 웹 1회, API 이미지 1회 빌드로 묶었습니다. 무료 호스팅으로 이전하는 작업은 포함하지 않았습니다.
''',encoding='utf-8')
print(json.dumps(release))
