from pathlib import Path
from datetime import datetime,timezone
from html import escape
import json
root=Path(__file__).resolve().parents[1];out=root/'output/decision-workbench-20261012'
read=lambda name:json.loads((out/name).read_text(encoding='utf-8'))
m=read('release-manifest.json');browser=read('workbench-browser-checks.json');release=read('production-release.json');contexts=read('production-context-check.json');checkout=read('production-browser-checks.json')
assert contexts['fingerprint']==release['fingerprint']==m['fingerprint']
assert release['web_deployment']==m['web_deployment']
assert not browser['errors'] and browser['freeHasNoWorkbench'] and browser['noMemoNetworkTransmission']
assert browser['origin']=='https://saju.megaload.co.kr'
assert {r['width'] for r in browser['checks']}=={320,390,1366}
assert checkout['restNoUpsell'] and checkout['freeCharacterNoUpsell'] and not checkout['errors']
summary=dict(checked_at=datetime.now(timezone.utc).isoformat(),version=contexts['version'],
 fingerprint=m['fingerprint'],api=m['api_image'],web=m['web_deployment'],related_tests=555,
 followup_tests=247,final_targeted_tests=17,test_counts_overlap=True,production_build=True,
 live_contexts=len(contexts['contexts']),live_reports=len(release['reports']),browser=browser,checkout=checkout,
 actual_payment_executed=False,customer_satisfaction_or_conversion_measured=False,
 scope='Paid UI uses synthetic engine data intercepted only in the QA browser. The actual server fingerprint and unpaid access boundaries were verified separately. This is not an assertion that every historical repository test passes.')
(out/'validation-summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
page='''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>유료 판단표 구현·검증</title><style>body{font:17px/1.85 system-ui;background:#faf6ee;color:#263d35;max-width:1000px;margin:auto;padding:30px 20px}h1{line-height:1.4}section{background:#fffdf7;border:1px solid #c8cdbd;border-radius:18px;padding:22px;margin:24px 0}a{color:#2d6547}table{width:100%;border-collapse:collapse}td,th{padding:12px;text-align:left;border-bottom:1px solid #c8cdbd}img{max-width:100%;border-radius:15px}.images{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:20px}code{overflow-wrap:anywhere;font-size:13px}</style>
<p>성신당 · 2026-10-12</p><h1>내가 확인한 사실에 따라<br>다음 판단이 달라지는 유료 풀이</h1>
<p><a href="https://saju.megaload.co.kr">운영 사이트</a> · <a href="validation-summary.json">검증 기록</a> · <a href="review.html">기존 유료 본문 21건 비교</a></p>
<section><h2>결제 후 받는 구체적인 결과</h2><p>유료 본문 첫머리에서 명식의 핵심 조합과 확인 순서를 읽습니다. 이어서 직접 확인한 기준·실행 여건·결과에 답하면 다음 행동, 감수할 비용, 판단을 바꿀 조건, 실제로 바꿔 쓸 문장을 받습니다. 메모와 함께 최근 판단표 한 개를 기기에 저장하거나 텍스트 파일로 보관할 수 있습니다.</p><p>기존 본문의 분량을 늘리기보다 해석을 자신의 상황에 적용하는 기능을 추가했습니다. 급여·일·시험·연애·관계·진로 등 11개 맥락에 서로 다른 확인 질문과 대응 문장을 제공합니다.</p></section>
<section><h2>급여 고민에서 달라지는 판단</h2><table><tr><th>사용자가 확인한 사실</th><th>다음 단계</th></tr><tr><td>평가 기준 미확인</td><td>평가 날짜·결정권자·반영할 성과 확인</td></tr><tr><td>기준은 확인, 업무 여건 부족</td><td>기존 업무의 우선순위와 조정 범위 협의</td></tr><tr><td>기준과 여건 확인, 아직 실행 전</td><td>이미 정한 범위로 한 건 진행하고 결과 비교</td></tr><tr><td>실행 결과 있음</td><td>합의한 기준·실제 반영·추가 부담을 나눠 재판단</td></tr><tr><td>모르는 항목</td><td>미확인으로 남기고 결론을 만들지 않음</td></tr></table><p>명식이 정하는 것은 해석의 순서입니다. 실제 사건이나 상대의 동의를 추측하지 않으며, 사용자가 확인한 사실이 다음 대응을 결정합니다.</p></section>
<section><h2>화면과 보관 기능</h2><div class="images"><div><p>명식과 개인 상황의 핵심 질문</p><img src="390-workbench.png" alt="유료 핵심 판단표"></div><div><p>답을 바꾸면 갱신되는 대응</p><img src="390-decision.png" alt="다음 행동과 재검토 조건"></div></div><p>답과 메모는 서버·공유 카드로 전송하지 않습니다. 기기 저장은 버튼을 눌렀을 때만 수행하며, 저장 실패 안내와 파일 보관, 저장 내용 삭제도 지원합니다.</p></section>
<section><h2>검증 범위</h2><p>관련 테스트 555개 통과. 이후 수정에 대해 247개와 최종 대상 17개를 재검증했습니다(중복 포함). 운영 빌드·타입 검사, 운영 해석 27개 조건·26개 리포트 비교를 통과했습니다.</p><p>320·390·1366px에서 다섯 분기, 미확인 처리, 저장·복원·삭제, 파일에 담기는 내용, 저장 공간 차단 시 안내, 메모의 네트워크 미전송, 무료 화면 경계를 확인했습니다. 운영 결제 안내 흐름과 휴식 선택도 확인했습니다.</p><p>유료 UI는 실제 배포 화면에 합성 유료 응답을 QA 브라우저에서만 연결해 검사했습니다. 운영 서버의 소스 지문과 실제 미결제 접근 차단은 별도로 검증했으며, 고객 주문 변경이나 실제 결제는 하지 않았습니다. 전체 과거 테스트가 모두 통과했다는 의미는 아닙니다.</p></section>
<section><h2>남은 제품 검증</h2><p>이 기능이 제공하는 판단과 보관 흐름은 구현·검증했습니다. 실제 구매자의 만족도, 재방문, 추천 의향, 결제 전환 상승은 아직 측정하지 않았습니다. 결제 가치에 대한 최종 평가는 실제 사용자의 경험으로 확인해야 합니다.</p></section>'''
page+='<section><h2>배포 식별자</h2><p><code>'+escape(m['web_deployment'])+'</code></p><p><code>'+escape(m['api_image'])+'</code></p><p><code>'+escape(m['fingerprint'])+'</code></p></section></html>'
(out/'assessment.html').write_text(page,encoding='utf-8')
for name in ('390-workbench.png','390-decision.png'):assert (out/name).read_bytes().startswith(b'\x89PNG\r\n\x1a\n')
print('Final assessment and checked validation evidence saved.')
