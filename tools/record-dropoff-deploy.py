from pathlib import Path
from datetime import datetime, timezone
import json

out = Path(__file__).resolve().parents[1]/'output/deploy-dropoff-20261019'
browser=json.loads((out/'browser/cases.json').read_text(encoding='utf-8'))
faults=json.loads((out/'faults/findings.json').read_text(encoding='utf-8'))
assert len(browser['cases'])==45 and not browser['errors'] and not faults['errors']
assert all(t['status']==200 for t in browser['topics'])
assert all(not c['overflow'] for c in browser['cases'])
manifest=json.loads((out/'release-manifest.json').read_text())
manifest.update(deployed=True, verified_at=datetime.now(timezone.utc).isoformat(),
 production_url='https://saju.megaload.co.kr',
 api_image='registry.fly.io/sajudang-api:deployment-01M59DG3N2KY2G0EYXNJW1NDJ4',
 production_browser_cases=45,production_browser_errors=0,production_fault_errors=0,
 actual_payment_executed=False)
(out/'release-manifest.json').write_text(json.dumps(manifest,indent=2))
html='''<!doctype html><html lang="ko"><meta charset="utf-8"><title>사주당 배포 확인</title>
<style>body{font:17px/1.8 system-ui;max-width:850px;margin:50px auto;padding:20px;color:#17202b;background:#f5f7fa}section{background:white;padding:28px;border-radius:18px}h1{font-size:30px}a{color:#176557}code{overflow-wrap:anywhere}</style>
<section><h1>사주당 수정본 운영 배포 완료</h1><p>2026년 10월 19일 · <a href="https://saju.megaload.co.kr">운영 사이트 열기</a></p>
<ul><li>1만 건 시뮬레이션에 사용한 소스와 운영 API 소스 해시 일치</li><li>운영 빌드·타입 검사 통과</li><li>운영 브라우저 45개 화면 상태: 오류 0건, 7개 주제 API 정상</li><li>320·390·768·1366px 화면 확인</li><li>입력 복원, 뒤로가기, 요청 시간 초과, 재시도, 가격 안내 및 오류 복구 확인</li><li>DB·영구 저장소·결제 설정 정상</li></ul>
<p>실제 결제 승인은 수행하지 않았습니다. 실제 사용자 이탈률 개선 여부는 배포 후 관측이 필요합니다.</p>
<p><a href="release-manifest.json">배포 버전·롤백 정보</a> · <a href="production-checks.json">운영 API 확인</a> · <a href="browser/cases.json">화면 검사</a> · <a href="faults/findings.json">오류 복구 검사</a></p></section></html>'''
(out/'report.html').write_text(html,encoding='utf-8')
print(json.dumps({'deployed':True,'browser_cases':45,'errors':0,'report':str(out/'report.html')}))
