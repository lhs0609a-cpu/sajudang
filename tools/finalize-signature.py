from pathlib import Path
from datetime import datetime,timezone
from html import escape
import json,xml.etree.ElementTree as ET
root=Path(__file__).resolve().parents[1];out=root/'output/personal-signature-20261012'
read=lambda name:json.loads((out/name).read_text(encoding='utf-8'))
m=read('release-manifest.json');browser=read('workbench-browser-checks.json');release=read('production-release.json');contexts=read('production-context-check.json');legacy=read('legacy-comparison.json');checkout=read('production-browser-checks.json')
assert contexts['fingerprint']==release['fingerprint']==m['fingerprint']
assert release['web_deployment']==m['web_deployment']
assert not browser['errors'] and browser['freeHasNoWorkbench'] and browser['noMemoNetworkTransmission']
assert browser['origin']=='https://saju.megaload.co.kr' and {r['width'] for r in browser['checks']}=={320,390,1366}
assert release['unpaid_access_blocked'] and release['rest_respected'] and not legacy['new_failures']
tests=list(ET.parse(out/'targeted-tests.xml').iter('testcase'))
assert len(tests)==373 and all(t.find('failure') is None and t.find('error') is None for t in tests)
samples=read('signature-samples.json');assert len(samples)==220 and len({r['pair'] for r in samples})==20
summary=dict(checked_at=datetime.now(timezone.utc).isoformat(),version=release['version'],fingerprint=m['fingerprint'],targeted_tests_passed=len(tests),legacy=legacy,
 contexts=len(contexts['contexts']),reports=len(release['reports']),browser=browser,checkout=checkout,
 paid_signature_samples=len(samples),ordered_natal_pairs=20,actual_payment_executed=False,conversion_or_satisfaction_measured=False)
(out/'validation-summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
s=read('paid-fixture.json')['report']['decision_workbench']['signature']
page='''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>개인 핵심 풀이 · 구현과 검증</title><style>body{font:17px/1.9 system-ui;background:#faf6ee;color:#263d35;max-width:1050px;margin:auto;padding:30px 20px}h1{line-height:1.45}section{background:#fffdf7;border:1px solid #c8cdbd;border-radius:18px;padding:24px;margin:24px 0}a{color:#2d6547}blockquote{margin:20px 0;padding:18px;background:#e8efdf;border-left:3px solid #718567}img{max-width:100%;border-radius:15px}.images{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:20px}code{overflow-wrap:anywhere;font-size:13px}</style>
<p>성신당 · 2026-10-12</p><h1>내 강점이 부담으로 바뀌는 과정과<br>그 반복을 끊을 지점을 읽는 유료 풀이</h1><p><a href="https://saju.megaload.co.kr">운영 사이트</a> · <a href="signature-review.html">220개 핵심 풀이 직접 비교</a> · <a href="review.html">전체 본문 21건 전후 비교</a> · <a href="validation-summary.json">검증 기록</a></p>
<section><h2>문제와 구현한 해결</h2><p>기존 첫 화면에서는 독자가 사주의 근거와 일반적인 조언을 스스로 연결해야 했습니다. 새 첫 화면은 개인의 두 성향이 만날 때 생길 수 있는 반복 과정부터 읽고, 살려야 할 강점과 바꿀 한 지점을 구분합니다. 세부 계산과 판단표는 필요할 때 펼쳐 사용합니다.</p><p>두 성향의 순서를 구분한 20개 본문을 작성했습니다. 같은 두 역할이라도 무엇이 중심인지에 따라 반복 과정과 바꿀 지점이 달라집니다. 11개 고민의 실제 적용을 연결했고, 급여는 평가·보상에 맞춘 20개 설명을 별도로 작성했습니다.</p><p>무료의 성향 이해와 유료의 반복 과정·선택 적용이 구분되도록 결제 전 안내도 수정했습니다. 두 번째 성향의 근거가 없는 경우에는 두 성향을 만들어 내거나 해당 결과물을 약속하지 않습니다.</p></section>
<section><h2>실제 출력 · 급여 고민</h2><p>합성 출생일 1993-11-25, 출생 시간 미상. 고객 후기나 실제 경험의 판정이 아닙니다.</p>'''
page+='<h3>'+escape(s['title'])+'</h3><p>'+escape(s['loop'])+'</p><blockquote>'+escape(s['turn'])+'</blockquote><p>'+escape(s['application'])+'</p></section>'
page+='''<section><h2>경험이 다를 때도 유용하게</h2><p>“다르게 느껴져요”를 선택하면 처음 제안한 반복 패턴의 행동 조언을 보류하고, 다른 원인을 살펴볼 기준으로 바꿉니다. 선택은 명시적으로 저장할 때만 메모와 함께 이 기기에 보관되며, 복원과 파일 출력에도 반영됩니다. 내려놓은 행동 조언이 파일에서 다시 권고되지 않는지 확인했습니다.</p><div class="images"><div><p>유료 핵심 첫 화면</p><img src="390-workbench.png" alt="개인 핵심 풀이"></div><div><p>경험과 다르다고 답한 경우</p><img src="390-signature-different.png" alt="기존 해석 보류와 대안 기준"></div></div></section>
<section><h2>발견해 함께 고친 문제</h2><p>정상적인 완료·준비 문장에 포함된 표현이 기존 출력 필터에 걸려 일부 무료 풀이가 대체 문장으로 가려졌습니다. 의미를 유지하는 문장으로 수정하고, 실제 명식 20개 × 고민 11개의 무료·유료 리포트에서 본문이 정상 제공되는지 검증했습니다. 중복 출력되던 근거 문단도 정리했습니다.</p></section>
<section><h2>검증 결과</h2><p>관련 테스트 373개, 타입 검사, 배포 빌드 통과. 운영 서버의 27개 맥락과 26개 리포트 일치, 실제 미결제 접근 차단, 휴식 선택을 확인했습니다. 320·390·1366px에서 가독성·가로 넘침·해석 적합도 선택·판단 분기·저장·복원·삭제·파일 내용·메모 미전송을 검사했습니다. 무료 풀이에서 결제 안내로 이어지는 화면도 확인했습니다.</p><p>과거 테스트 실패 141건은 이전 배포와 동일하며 추가 실패는 없습니다. 전체 저장소의 모든 테스트 통과를 뜻하지는 않습니다. 유료 UI는 QA 브라우저에 합성 유료 응답을 연결해 검사했고, 운영 소스 지문과 미결제 경계는 별도로 검증했습니다. 실제 결제나 고객 주문 변경은 하지 않았습니다.</p><p>개인 해석의 구체성, 무료·유료 차이, 읽기 순서와 경험이 다를 때의 대응을 구현했습니다. 실제 구매자의 만족도와 추천 의향, 전환율 상승까지 검증한 것은 아닙니다.</p></section>'''
page+='<section><h2>배포 식별자</h2><p><code>'+escape(m['web_deployment'])+'</code></p><p><code>'+escape(m['api_image'])+'</code></p><p><code>'+escape(m['fingerprint'])+'</code></p></section></html>'
for name in ('390-workbench.png','390-signature-different.png'):assert (out/name).read_bytes().startswith(b'\x89PNG\r\n\x1a\n')
assert 'const rows=' in (out/'signature-review.html').read_text(encoding='utf-8')
(out/'assessment.html').write_text(page,encoding='utf-8')
print('Saved checked final assessment, 220 selectable examples and validation summary.')
