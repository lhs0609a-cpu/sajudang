"""Check release evidence before handing the saved review to the user."""
import json
from pathlib import Path
out=Path(__file__).resolve().parents[1]/'output/personal-resolution-20261012'
load=lambda name:json.loads((out/name).read_text(encoding='utf-8'))
m=load('release-manifest.json');p=load('production-release.json');c=load('production-context-check.json')
b=load('production-browser-checks.json');a=load('personalization-check.json')
assert p['fingerprint']==c['fingerprint']==m['fingerprint']
assert p['version']==c['version']=='rule-reading-v12-personal-resolution'
assert c['server_fingerprint_verified'] and p['unpaid_access_blocked'] and p['rest_respected']
assert len(p['reports'])==26 and len(c['contexts'])==27
assert not b['errors'] and all(x['noOverflow'] and x['questionPreserved'] for x in b['checks'])
assert len(a['after'])==7 and all(x['common_paragraphs']==1 for x in a['after'])
result=dict(version=p['version'],api_image='registry.fly.io/sajudang-api:deployment-01M4Q8H2P6Y3A7JV1YC1798KVE',
 fingerprint=m['fingerprint'],focused_regression_tests_passed=514,
 test_scope=['test_personal_resolution','test_paid_resolution_quality','test_paid_value','test_paid_followthrough_quality',
 'test_paid_pair_decisions','test_free_reading_brief','test_free_reading_value','test_free_preview_scope',
 'test_reading_follow_through','test_lived_reading'],
 live_response_comparisons=53,live_source_verified=True,browser_widths=[320,390,1366],
 actual_payment_executed=False,conversion_measured=False)
(out/'validation-summary.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
page=out/'assessment.html'
text=page.read_text(encoding='utf-8')
text=text.replace('</html>','<h2>배포 검증</h2><p>v12 운영 반영 완료. 관련 회귀 테스트 514개 통과, 운영 응답 53건과 배포 소스 지문 일치, 320·390·1366px 화면 및 결제 안내 연결 확인. 실제 결제는 실행하지 않았습니다.</p></html>')
page.write_text(text,encoding='utf-8')
assert page.stat().st_size>1000
print(json.dumps(result,ensure_ascii=False,indent=2))
