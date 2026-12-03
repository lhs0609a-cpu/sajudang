from pathlib import Path
from datetime import datetime,timezone
from html import escape
import json,xml.etree.ElementTree as ET
root=Path(__file__).resolve().parents[1];out=root/'output/natal-depth-20261012'
read=lambda name:json.loads((out/name).read_text(encoding='utf-8'))
m=read('release-manifest.json');browser=read('workbench-browser-checks.json');release=read('production-release.json');contexts=read('production-context-check.json');legacy=read('legacy-comparison.json')
assert contexts['fingerprint']==release['fingerprint']==m['fingerprint']
assert release['web_deployment']==m['web_deployment']
assert not browser['errors'] and browser['freeHasNoWorkbench'] and browser['noMemoNetworkTransmission']
assert browser['origin']=='https://saju.megaload.co.kr'
assert {r['width'] for r in browser['checks']}=={320,390,1366}
assert release['unpaid_access_blocked'] and release['rest_respected']
assert not legacy['new_failures']
tests=list(ET.parse(out/'targeted-tests.xml').iter('testcase'))
assert len(tests)==357 and all(t.find('failure') is None and t.find('error') is None for t in tests)
summary=dict(checked_at=datetime.now(timezone.utc).isoformat(),version=release['version'],fingerprint=m['fingerprint'],targeted_tests_passed=len(tests),legacy=legacy,
 contexts=len(contexts['contexts']),reports=len(release['reports']),browser=browser,
 actual_payment_executed=False,conversion_or_satisfaction_measured=False)
(out/'validation-summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
fixture=read('paid-fixture.json')['report']['decision_workbench']
sections=''.join('<article><h3>'+escape(s['title'])+'</h3><p>'+escape(s['text'])+'</p></article>' for s in fixture['reading']['sections'])
page='''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>유료 풀이 본문 개선 · 검증 결과</title><style>body{font:17px/1.9 system-ui;background:#faf6ee;color:#263d35;max-width:1000px;margin:auto;padding:28px 20px}h1{line-height:1.4}section{background:#fffdf7;border:1px solid #c8cdbd;border-radius:18px;padding:24px;margin:24px 0}a{color:#2d6547}article{margin:24px 0}img{max-width:100%;border-radius:15px}.images{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:20px}code{overflow-wrap:anywhere;font-size:13px}summary{cursor:pointer;min-height:44px}</style>
<p>성신당 · 2026-10-12</p><h1>해석의 결론에서<br>내 사주의 근거까지 이어지는 유료 풀이</h1>
<p><a href="https://saju.megaload.co.kr">운영 사이트</a> · <a href="validation-summary.json">검증 기록</a> · <a href="review.html">21개 사례의 본문 전후 비교</a></p>
<section><h2>이번에 바뀐 핵심</h2><p>11개 고민마다 다른 질문을 제시하고, 결과 역할의 네 가지 실제 배치에 따라 해석의 초점을 나눴습니다. 천간·지장간의 글자와 십신, 지장간의 중심·보조를 구분해 결론의 근거를 보여 줍니다. 출발점 역할까지 없는 경우에는 출발점의 힘이 충분하다고 가정하지 않습니다.</p><p>월지와 일지의 중심 십신이 같거나 다른 경우를 나누어 사회적 역할과 가까운 생활의 기준을 비교합니다. 올해 운과 현재 대운은 타고난 배치와 별도로 설명합니다. 연도가 바뀌어도 타고난 구조의 해석은 유지되는지 검증했습니다.</p><p>유료 첫 화면에서 해석을 읽고, 상세 글자와 올해 운을 펼쳐 볼 수 있습니다. 이어서 직접 확인한 사실로 판단표를 작성하고 풀이와 함께 파일로 보관할 수 있습니다.</p></section>
<section><h2>실제 출력 예시 · 급여 고민</h2><p>합성 출생일 1993-11-25, 출생 시간 미상, 2026년 기준. 실제 고객의 경험이나 구매 후기가 아닙니다.</p>'''
page+='<h3>'+escape(fixture['headline'])+'</h3><p>'+escape(fixture['interpretation'])+'</p><details><summary>근거부터 적용 기준까지 읽기</summary>'+sections+'</details></section>'
page+='''<section><h2>모바일 화면</h2><div class="images"><div><p>핵심 해석</p><img src="390-workbench.png" alt="유료 첫 화면"></div><div><p>사주 연결과 위치의 차이</p><img src="390-natal-depth.png" alt="개인별 사주 근거"></div></div></section>
<section><h2>확인한 품질과 한계</h2><p>관련 테스트 357개, 타입 검사, 운영 빌드 통과. 320·390·1366px에서 핵심 해석, 상세 펼침, 화면 넘침, 다섯 판단 분기, 저장·복원·삭제, 파일 내용, 메모 미전송을 확인했습니다. 운영 서버 27개 맥락·26개 리포트의 일치, 미결제 접근 차단, 휴식 선택도 검증했습니다.</p><p>과거 테스트의 실패 141건은 이전 배포본과 동일하며 새 실패는 없습니다. 전체 저장소의 모든 테스트가 통과했다는 뜻은 아닙니다.</p><p>유료 화면은 QA 브라우저에만 합성 유료 응답을 연결해 검사했습니다. 운영 서버의 실제 소스 지문과 미결제 접근 차단은 별도로 확인했습니다. 실제 결제나 고객 주문 변경은 수행하지 않았습니다.</p><p>구체적인 해석·근거·적용 흐름은 구현했습니다. 실제 구매 만족도와 추천 의향, 결제 전환 상승은 아직 측정하지 않았으므로 압도적인 구매 성과를 입증한 단계는 아닙니다.</p></section>'''
page+='<section><h2>배포 식별자</h2><p><code>'+escape(m['web_deployment'])+'</code></p><p><code>'+escape(m['api_image'])+'</code></p><p><code>'+escape(m['fingerprint'])+'</code></p></section></html>'
for name in ('390-workbench.png','390-natal-depth.png'):assert (out/name).read_bytes().startswith(b'\x89PNG\r\n\x1a\n')
(out/'assessment.html').write_text(page,encoding='utf-8')
assert '성과를 알아주는 것' in page
print('Final assessment, samples and verified evidence saved.')
