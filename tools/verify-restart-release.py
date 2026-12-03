from pathlib import Path
import json, subprocess, shlex, shutil
import httpx

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/restart-reading-20261002'
FINAL=OUT/'final'
data=json.loads((OUT/'browser/results.json').read_text(encoding='utf-8'))
assert data['complete'] and not data['errors'] and len(data['rows'])==2
assert all(r['newStartSelected']==0 and r['reloadSelected']==0 and r['editSelected']==5 and r['homeStartCleared'] and r['birthChartPreserved'] for r in data['rows'])
code="import sys,json;sys.path.insert(0,'/app/services/api');from quality_revision import source_fingerprint;print(json.dumps({'revision':source_fingerprint()}))"
r=subprocess.run(['fly.exe','ssh','console','--app','sajudang-api','-C','python -c '+shlex.quote(code)],capture_output=True,text=True,encoding='utf-8',timeout=60)
assert r.returncode==0,r.stderr
release=next(json.loads(line) for line in r.stdout.splitlines() if line.startswith('{'))
assert release['revision']=='2650d8ec44e1c26cabfb9a4eb9b607fbf9363f266674b8142b61accbf0b01d9a'
with httpx.Client(timeout=30,follow_redirects=True) as client:
    page=client.get('https://saju.megaload.co.kr')
    assert page.status_code==200 and 'dpl_Es8DvaqWZtVm7kDepXb7wsmFSjRF' in page.text
    assert client.get('https://sajudang-api.fly.dev/health').json()['ok']
FINAL.mkdir(exist_ok=True)
release.update(frontend='dpl_Es8DvaqWZtVm7kDepXb7wsmFSjRF',api_image='registry.fly.io/sajudang-api:deployment-01M3XQ1XS94RC8NJMYBCJHFZQK')
(FINAL/'production-release.json').write_text(json.dumps(release,indent=2),encoding='utf-8')
shutil.copy2(OUT/'browser/results.json',FINAL/'browser-results.json')
for width in (390,1366):shutil.copy2(OUT/'browser'/f'{width}-empty.png',FINAL/f'{width}-새상담-선택없음.png')
(FINAL/'수정내용.txt').write_text('''새 상담에 이전 상황 답변이 선택되던 오류

원인: “새로 시작”이 홈으로 이동만 하고, 홈의 시작 버튼도 이전 답을 그대로 둠. 같은 고민을 다시 고르면 저장된 답 5개가 재사용됨.
수정: 새로 시작 링크와 홈 시작 버튼에 답변 초기화 동작 적용. 고민 선택, 상황 답변, 이전 풀이에 대한 응답을 비움. 생년월일과 계산한 사주, 계정 정보는 유지.
같은 풀이에서 상황을 수정하러 돌아오면 직접 고른 답을 유지.
다른 고민·캐릭터의 질문으로 바뀌면 입력 컴포넌트도 새로 시작.

모바일·PC 브라우저 확인: 이전 답 5개 → 새 상담 0개 → 새로고침 후 0개 → 직접 답 5개 제출 → 같은 풀이에서 수정하면 5개 유지. 홈 시작 버튼에서도 이전 답 초기화 확인.
TypeScript와 배포 빌드 통과. 운영 웹·API 버전 확인.
브라우저는 배포 후보 웹과 격리한 합성 API를 사용. 실제 이용자나 결제 기록을 생성하지 않음.
''',encoding='utf-8')
print(json.dumps(release))
