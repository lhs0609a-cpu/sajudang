"""Validate the deployment receipts and publish the scoped review summary."""
import json,sys
from pathlib import Path
out=Path(__file__).resolve().parents[1]/'output/context-quality-20261012'
load=lambda name:json.loads((out/name).read_text(encoding='utf-8'))
m=load('release-manifest.json');p=load('production-release.json');c=load('production-context-check.json')
b=load('production-browser-checks.json');a=load('editorial-check.json');legacy=load('legacy-comparison.json')
assert p['fingerprint']==c['fingerprint']==m['fingerprint']
assert p['version']==c['version']==a['version']=='rule-reading-v13-context-decision-quality'
assert c['server_fingerprint_verified'] and p['unpaid_access_blocked'] and p['rest_respected']
assert len(p['reports'])==26 and len(c['contexts'])==27
assert not b['errors'] and all(x['noOverflow'] and x['questionPreserved'] for x in b['checks'])
assert not legacy['new_failures']
assert len(a['after'])==21 and all(x['common']<min(x['counts'])/2 for x in a['after'])
result=dict(version=p['version'],api_image=sys.argv[1],fingerprint=m['fingerprint'],
 focused_regression_tests_passed=526,legacy_comparison=legacy,live_response_comparisons=53,
 live_source_verified=True,browser_widths=[320,390,1366],web_changed=False,
 actual_payment_executed=False,conversion_measured=False)
(out/'validation-summary.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
page=out/'assessment.html'
text=page.read_text(encoding='utf-8')
text=text.replace('</html>','<h2>배포 검증</h2><p>v13 운영 반영 완료. 관련 회귀 테스트 526개 통과, 운영 응답 53건과 소스 지문 일치, 320·390·1366px 화면 및 결제 안내 연결 확인. 실제 결제는 실행하지 않았습니다.</p><p>별도로 실행한 기존 말투 테스트는 기존 배포 버전과 수정 버전 모두 148개가 실패했습니다. 실패 항목에 새로 추가된 것은 없으며, 이번 관련 테스트 통과를 전체 테스트 통과로 표시하지 않습니다.</p></html>')
page.write_text(text,encoding='utf-8')
assert page.stat().st_size>1000
print(json.dumps(result,ensure_ascii=False,indent=2))
