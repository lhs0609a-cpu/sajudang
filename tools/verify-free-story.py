"""Read-only release verification and the evidence for the free-reading layout."""
from pathlib import Path
import json,subprocess,shlex,httpx
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/free-story-20261002/final'
for name,count in [('salary-rest',6),('unanswered',2)]:
    d=json.loads((OUT/name/'results.json').read_text(encoding='utf-8'))
    assert d['complete'] and not d['errors'] and len(d['rows'])==count
    assert not any(r.get('error') or r.get('geometry',{}).get('overflow') for r in d['rows'])
assert '371 passed' in (ROOT/'free-story-final-tests.log').read_text(encoding='utf-16')
code="import sys,json; sys.path.insert(0,'/app/services/api'); from quality_revision import source_fingerprint; from engine.concern_reading import VERSION; print(json.dumps({'revision':source_fingerprint(),'reading_version':VERSION}))"
r=subprocess.run(['fly.exe','ssh','console','--app','sajudang-api','-C','python -c '+shlex.quote(code)],capture_output=True,text=True,encoding='utf-8',timeout=60)
assert r.returncode==0,r.stderr
data=next(json.loads(line) for line in r.stdout.splitlines() if line.startswith('{'))
assert data['revision']=='49ed61a66e7c0315562f9d5fac49c1cd1c8a15da0543dac5b0e4741e679a696a'
with httpx.Client(timeout=30,follow_redirects=True) as c:
    page=c.get('https://saju.megaload.co.kr/pay?step=d0')
    assert page.status_code==200 and 'dpl_7Mh1Nn6JCefSn3SXKoGxi94W8Pmh' in page.text
    assert c.get('https://sajudang-api.fly.dev/health').json()['ok']
data.update(frontend='dpl_7Mh1Nn6JCefSn3SXKoGxi94W8Pmh',url='https://saju.megaload.co.kr/pay?step=d0',api_image='registry.fly.io/sajudang-api:deployment-01M3XFF8A7R6TMPZ6B0EDGX950')
(OUT/'production-release.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
report='''무료 본문 배치와 내용 수정

- 무료 핵심 본문과 이미 읽은 첫 풀이를 항상 펼쳐 둠.
- 자세한 계산 근거와 유료 상세 내용은 눌러 펼치기.
- 무료 상세 화면의 큰 그림, 사용 안내, 중복 요약을 본문 앞에서 제거.
- 계산한 글자에서 읽는 성향 → 장점과 부담 → 고른 고민 → 현재 시기 순서.
- 성향 해석과 고민 본문을 보강. 알 수 없는 과거 경험을 사실로 만들지 않음.
- 무료 설명을 마친 두 지점에 실제 유료 항목의 다음 질문 배치.
- 중복 구매 안내는 아래의 선택 영역으로 정리.

확인
- 모바일·PC에서 첫 본문 문장이 화면 안에 나타남.
- 무료 핵심 3개 항목이 접히지 않으며, 유료 상세는 닫힌 상태로 시작.
- 월급/수입 늘리기/휴식 및 상황 미응답의 8개 화면 상태 확인.
- 유료 상세 링크가 해당 상품의 가격 화면으로 이동함.
- 실제 결제 승인·청구는 수행하지 않음. 브라우저 검사는 격리된 합성 API 사용.
- 관련 회귀 검사 882개 통과. 마지막 문장 수정 후 관련 검사 371개 통과.
- 캐릭터 20명의 문체 적용 검사 유지. 4개 순차 읽기 경로 확인.
- TypeScript 및 배포 빌드 통과. 운영 API 소스 버전과 웹 배포 확인.

이 기록은 실제 이용자 만족도 조사나 사주 전문가 승인 결과가 아님.
'''
(OUT/'수정내용과-확인.txt').write_text(report,encoding='utf-8')
print(json.dumps(data,ensure_ascii=False))
