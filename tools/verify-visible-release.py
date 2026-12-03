from pathlib import Path
import json, subprocess, shlex, shutil
import httpx

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/visible-final-20261002'
FINAL=OUT/'final'
FINAL.mkdir(exist_ok=True)
for name,count in [('salary-rest',6),('housing',4)]:
    result=json.loads((OUT/name/'results.json').read_text(encoding='utf-8'))
    assert result['complete'] and len(result['rows'])==count and not result['errors']
    assert not any(r.get('error') or r.get('screenshot_error') or r.get('geometry',{}).get('overflow') for r in result['rows'])
assert '587 passed' in (ROOT/'visible-final-tests.log').read_text(encoding='utf-16')
code="import sys,json;sys.path.insert(0,'/app/services/api');from quality_revision import source_fingerprint;from engine.concern_reading import VERSION;print(json.dumps({'revision':source_fingerprint(),'reading_version':VERSION}))"
r=subprocess.run(['fly.exe','ssh','console','--app','sajudang-api','-C','python -c '+shlex.quote(code)],capture_output=True,text=True,encoding='utf-8',timeout=60)
assert r.returncode==0,r.stderr
data=next(json.loads(line) for line in r.stdout.splitlines() if line.startswith('{'))
assert data['revision']=='671aa256fd86b5551bf45929f8c10f9c96b45c7797608c34426108bf802857cb'
with httpx.Client(timeout=30,follow_redirects=True) as client:
    page=client.get('https://saju.megaload.co.kr/pay?step=d0')
    assert page.status_code==200 and 'dpl_GDfoX6fy431bnaHV9JVHPTjFCy3R' in page.text
    assert client.get('https://sajudang-api.fly.dev/health').json()['ok']
data.update(frontend='dpl_GDfoX6fy431bnaHV9JVHPTjFCy3R',api_image='registry.fly.io/sajudang-api:deployment-01M3XMY3G7T13HPQH7WMX1DRXZ')
(FINAL/'production-release.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
(FINAL/'수정내용.txt').write_text('''무료 항목이 비어 보이던 오류 수정

- 원인: .blk 본문의 기본 opacity가 0인데 표시 클래스를 붙이는 과정과 연결되지 않음.
- 해결: 읽기 본문은 기본 표시. 제목과 공간만 남는 상태를 제거.
- 앞에서 이미 읽은 항목을 제외한 실제 추가 항목 수로 안내 숫자 수정. 0개면 빈 안내도 표시하지 않음.
- 7개 고민 × 5개 사주 성향에 맞는 구체적인 장면 35개 추가. 가장 많이 계산된 성향과 연결하고 동률도 함께 읽음.
- 고민 첫 설명과 월급·수입 증가 답변을 구체화. 휴식 답변에는 새 과제를 붙이지 않음.
- 관리자 쉬운말 기준에 실제 장면과 비교 대상을 요구하는 기준과 예시 반영.

검증
- 모바일·PC 10개 화면 상태 확인. 추가 무료 본문을 하나씩 스크롤하여 실제 표시·상위 투명도·본문 길이·항목 수 확인.
- 마지막 문장 수정 후 관련 회귀 검사와 새 장면 선택 검사 587개 통과.
- TypeScript 및 배포 빌드 통과. 운영 웹·API 버전 확인.
- 브라우저는 배포 후보 웹과 격리한 합성 API를 사용. 실제 결제나 이용자 평가를 수행한 기록이 아님.
''',encoding='utf-8')
for name in ('visible-final-tests.log','visible-types.log'):
    shutil.copy2(ROOT/name,FINAL/name)
for width in (390,1366):
    shutil.copy2(OUT/'housing'/f'{width}-cut-1.png',FINAL/f'{width}-추가무료본문.png')
    shutil.copy2(OUT/'housing'/f'{width}-cut-2.png',FINAL/f'{width}-다음본문.png')
print(json.dumps(data))
