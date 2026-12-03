"""Package checked UI and content results without claiming production release."""
from pathlib import Path
import json, shutil
import httpx

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/free-narrative-20261003'
FINAL=OUT/'final'
tests=(ROOT/'free-narrative-tests.log').read_text(encoding='utf-16')
assert '673 passed' in tests and 'failed' not in tests
for folder, count in [('final-browser',2),('candidate-browser',1)]:
    data=json.loads((OUT/folder/'results.json').read_text(encoding='utf-8'))
    assert data['complete'] and len(data['rows'])==count and not data.get('errors')
    assert all(not r.get('error') and not r.get('screenshot_error') and not r['geometry']['overflow'] for r in data['rows'])
with httpx.Client(timeout=30,follow_redirects=True) as client:
    page=client.get('https://saju.megaload.co.kr')
    assert page.status_code==200 and 'dpl_7Hfvxhs4W5hNR9jJ8visC7BEWNJE' in page.text
FINAL.mkdir(exist_ok=True)
for width in (390,1366):
    shutil.copy2(OUT/'final-browser'/f'{width}-2f7061793f737465703d6430-default.png',FINAL/f'{width}-무료풀이.png')
for folder in ('final-browser','candidate-browser'):
    shutil.copy2(OUT/folder/'results.json',FINAL/f'{folder}.json')
(FINAL/'tests.txt').write_text(tests,encoding='utf-8')
(FINAL/'status.json').write_text(json.dumps({
    'source_revision':'135863e7b16a69a1099e076ce63bbcc4ec913d9e4c94fb2b884dcd025864b76f',
    'web_candidate':'dpl_3aowFHNukPX57LwrHpe28DHXfTo6',
    'production_promoted':False,
    'api_blocker':'Fly.io: no access token available',
    'browser_scope':'Local/candidate frontend + synthetic isolated API, no actual charge',
},indent=2),encoding='utf-8')
(FINAL/'구현내용.txt').write_text('''무료 풀이 본문 개편

사주에서 읽은 특징 → 그 특징이 도움이 되는 이유와 부담이 되는 경우 → 직접 고른 고민 → 질문의 답 → 기억할 결론으로 연결했습니다.
5개 성향의 본문과 10가지 두 성향 조합을 작성했습니다. 개수가 같은 특징은 함께 읽고, 두 번째 특징이 동률이면 임의로 조합을 선택하지 않습니다. 7개 고민과 20개 캐릭터의 실제 보고서에 적용했습니다.
선택한 돈 고민의 목표에 따라 본문의 답을 달리하고, 쉬고 싶다는 답을 숙제로 바꾸지 않습니다. 미입력 상황을 경험으로 지어내지 않으며 출생 시간 미입력과 거절한 설명을 처리합니다.
올해 풀이도 고른 고민의 생활 장면으로 설명합니다. 실제 사건이나 수익을 예측했다고 말하지 않습니다.
무료 본문은 펼쳐 두고, 제목 이름표는 작게, 근거는 접어서 표시합니다. 유료 추가 설명 안내는 세 개의 핵심 무료 본문 뒤로 옮겼습니다.
관리자 기준에는 공감한 문장, 어색하거나 지어낸 것 같은 문장, 새롭게 이해한 점, 공유하고 싶은 문장을 기록하도록 반영했습니다.

검증: 자동 검사 673건 통과, TypeScript 검사와 웹 배포 후보 빌드 통과. 휴대폰·PC 화면 확인. 배포 후보 웹은 격리된 합성 API로 확인했으며 실제 이용자 만족도나 감동을 검증한 결과는 아닙니다.

배포 상태: 웹 후보 준비 완료. API 배포는 Fly.io 로그인 토큰이 없어 중단되었습니다. 운영 도메인에는 이전 웹 배포가 유지되는 것을 확인했습니다. Fly.io 재로그인 후 API 배포, 상태 확인, 웹 후보 승격이 남아 있습니다.
''',encoding='utf-8')
print(str(FINAL))
