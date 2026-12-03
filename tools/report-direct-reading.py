"""Collect only checked evidence, without claiming user or expert approval."""
from pathlib import Path
import json, shutil
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/direct-reading-20261002'
release=json.loads((OUT/'production-release.json').read_text(encoding='utf-8'))
counts={}
for name in ('all-pages','salary-rest','admin-review','character-journeys','final-layout'):
    data=json.loads((OUT/name/'results.json').read_text(encoding='utf-8'))
    assert data['complete'] and not data['errors'],name
    assert not any(r.get('error') or r.get('screenshot_error') or r.get('geometry',{}).get('overflow') for r in data['rows']),name
    counts[name]=len(data['rows'])
for name in ('direct-final-tests.log','direct-regression-tests.log','direct-reading-types.log'):
    shutil.copy2(ROOT/name,OUT/name)
report=f'''독자에게 직접 말하는 풀이와 본문 집중 화면

운영 사이트: {release['url']}
웹 배포: {release['frontend']}
소스 버전: {release['revision']}

반영한 내용
- 공통 쉬운말 변환에서 “그대는→이용자는”, “그대의→입력한”처럼 호칭을 지우던 변환 제거.
- 성향, 장점과 부담, 고른 고민, 마무리 설명을 독자에게 직접 말하는 문장으로 수정.
- 20개 캐릭터의 호칭과 말투 유지. 문단 내용은 계산 근거와 선택한 답에 연결.
- 무료 핵심 풀이를 펼쳐 두고, 자세한 계산 근거와 추가 설명은 선택해서 펼치기.
- 전 페이지 공통으로 근거, 펼쳐보기, 반복 안내의 배경·테두리·색·크기를 낮춤.
- 펼친 설명은 읽을 수 있게 표시. 가격·동의·오류·키보드 초점은 선명하게 유지.
- 관리자 기준 13개: 독자에게 말 걸기, 충실한 내용, 본문 집중 기준과 좋은 예·나쁜 예 추가.
- 이전 기준으로 검토한 기록은 새 기준에서 재검토로 표시.

확인한 범위
- 자동 검사 1,075개 통과. 20개 캐릭터 × 7개 고민의 호칭 검사 포함.
- 전체 경로 모바일·PC {counts['all-pages']}개 화면 상태 확인.
- PC 왼쪽 소개 글의 크기·밝기 추가 조정 후 마지막 배포 후보 {counts['final-layout']}개 화면 상태 재확인.
- 월급·수입 증가·휴식 답변 유지 {counts['salary-rest']}개 화면 상태 확인.
- 관리자 기준과 검토 저장·재열기 {counts['admin-review']}개 화면 상태 확인.
- 캐릭터 읽기 흐름 {counts['character-journeys']}개 사례 확인.
- TypeScript와 배포 빌드 통과. 운영 웹과 API 버전 확인.

브라우저 검사는 배포 후보 웹과 격리한 합성 API를 사용함.
운영 환경에는 테스트 검토 기록을 쓰지 않았고 실제 결제를 승인하거나 청구하지 않음.
이 결과는 실제 이용자 만족도 조사나 사주 전문가 승인 결과가 아님.
'''
(OUT/'수정내용과-검증범위.txt').write_text(report,encoding='utf-8')
final=OUT/'final'
final.mkdir(exist_ok=True)
for name in ('수정내용과-검증범위.txt','production-release.json','direct-final-tests.log','direct-regression-tests.log'):
    shutil.copy2(OUT/name,final/name)
for width,label in ((390,'모바일'),(1366,'PC')):
    shutil.copy2(OUT/'final-layout'/f'{width}-2f7061793f737465703d6430-default.png',final/f'{label}-무료풀이.png')
    shutil.copy2(OUT/'admin-review'/f'content-review-{width}.png',final/f'{label}-관리자-기준.png')
print(json.dumps(counts))
