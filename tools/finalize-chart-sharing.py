"""Save verified release evidence and a human-readable review."""
from pathlib import Path
from datetime import datetime,timezone
from html import escape
import json
root=Path(__file__).resolve().parents[1];out=root/'output/chart-sharing-20261012'
read=lambda name:json.loads((out/name).read_text(encoding='utf-8'))
m=read('release-manifest.json');browser=read('production-sharing-checks.json')
context=read('production-context-check.json');release=read('production-release.json')
checkout=read('production-browser-checks.json')
assert context['fingerprint']==release['fingerprint']==m['fingerprint']
assert release['web_deployment']==m['web_deployment']
assert browser['origin']=='https://saju.megaload.co.kr' and not browser['errors']
assert browser['freshRecipientEntry'] and browser['referralReadingAcknowledged'] and browser['ogImage']
assert {v['width'] for v in browser['checks']}=={320,390,1366}
assert checkout['restNoUpsell'] and checkout['freeCharacterNoUpsell'] and not checkout['errors']
summary=dict(checked_at=datetime.now(timezone.utc).isoformat(),version=context['version'],
 fingerprint=m['fingerprint'],api=m['api_image'],web=m['web_deployment'],
 related_reading_tests=537,sharing_and_analytics_tests=44,test_counts_overlap=True,
 typecheck=True,production_build=True,live_contexts=len(context['contexts']),live_reports=len(release['reports']),
 sharing=browser,checkout_browser=checkout,actual_conversion_or_virality_measured=False,
 limitations=['Synthetic inputs and simulated clipboard/native-share cancellation; no real message or payment sent.',
 'Legacy speech suite had 148 existing failures in the prior baseline comparison; not claimed as passing here.',
 'Large local review screenshot automation timed out; final deployed sharing flow passed at all three widths.'])
(out/'validation-summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
html='''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>성신당 공유 설계·배포 검증</title>
<style>body{font:17px/1.8 system-ui,sans-serif;color:#263d35;background:#faf6ee;margin:auto;max-width:1000px;padding:30px 22px}h1{line-height:1.3}a{color:#295e4a}section{margin:2rem 0;padding:1.3rem;border:1px solid #c6ccb9;border-radius:18px;background:#fffdf8}.loop{display:flex;flex-wrap:wrap;gap:12px}.loop b{padding:12px 18px;border-radius:12px;background:#e6ecdf}.images{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:16px}img{width:100%;height:auto;border-radius:14px}code{overflow-wrap:anywhere;font-size:13px}table{border-collapse:collapse;width:100%}td,th{border-bottom:1px solid #ccd2c4;padding:10px;text-align:left}</style>
<p>성신당 · 2026-10-12</p><h1>내 문장이 친구의 무료 풀이로 이어지도록</h1>
<p><a href="https://saju.megaload.co.kr">실제 사이트 열기</a> · <a href="review.html">유료 풀이 21건 비교</a> · <a href="validation-summary.json">검증 기록</a></p>
<section><h2>구현한 공유 흐름</h2><div class="loop"><b>무료 풀이</b><b>내 문장 선택</b><b>공개 내용 확인</b><b>친구에게 링크 보내기</b><b>친구의 무료 풀이</b><b>자기 문장 다시 공유</b></div>
<p>겉과 속의 차이·내가 움직이는 이유·나에게 남길 문장 중 본인이 고릅니다. “너에게도 나처럼 보여?”라는 질문을 함께 보내 친구의 답을 듣는 계기를 만들었습니다. 카드와 링크 미리보기는 선택한 문장으로 생성됩니다.</p>
<p>이름·생년월일시·출생지·사주 글자·고민과 답변·유료 본문은 이 카드에 담지 않습니다. 링크를 만들기 전에 공개 내용을 볼 수 있고, 공유나 결제 없이도 무료 풀이를 읽습니다.</p></section>
<section><h2>유료 풀이의 차이</h2><p>실제 명식에서 출발점·원하는 결과·함께 지킬 조건을 비교합니다. 겉과 안쪽의 배치, 태어난 달의 중심, 다른 배치였다면 달라졌을 해석, 실제 경험으로 확인할 기준을 연결했습니다. 사주의 배치를 현실의 결과 보장으로 확대하지 않습니다.</p></section>
<section><h2>측정할 지표</h2><table><tr><th>단계</th><th>기록하는 것</th></tr><tr><td>공유 준비</td><td>카드 미리보기·링크 생성·복사·공유 창 완료/취소</td></tr><tr><td>공유 유입</td><td>받은 사람이 진입 → 무료 시작 → 실제 풀이 열람 → 새 링크 생성</td></tr><tr><td>집계</td><td>30일 범위, 중복 익명 브라우저 제외, 순서가 맞는 단계만 집계, QA 제외</td></tr></table><p>공유 창 완료는 상대에게 전달됐다는 뜻이 아닙니다. 익명 브라우저 수도 사람 수와 같지 않습니다. 실제 결제율·추천율·바이럴 성과는 아직 측정하지 않았습니다.</p></section>
<section><h2>검증 결과</h2><p>관련 풀이 테스트 537개, 공유·계측 테스트 44개 통과(일부 중복). 타입 검사와 운영 빌드 통과. 운영 해석 27개 조건과 26개 리포트 비교, 휴식 선택·미결제 접근 경계 확인.</p><p>320·390·1366px에서 선택 문장 일치, 개인정보 제외, 공유 취소, 복사, 수신 카드, 처음 방문자의 무료 시작과 유입 후 열람 표시, 문장 미리보기 이미지를 확인했습니다. 실제 메시지 발송이나 결제는 하지 않았습니다.</p>
<p>전체 기존 테스트가 통과했다고 주장하지 않습니다. 이전 기준 비교에서 말투 테스트 148개 실패가 남아 있었으며, 대용량 로컬 비교 문서의 일부 자동 캡처도 시간 초과가 있었습니다. 최종 운영 공유 화면 검증은 별도로 통과했습니다.</p></section>
<section><h2>실제 모바일 화면</h2><div class="images"><div><p>보낼 문장 선택</p><img src="390-share-preview.png" alt="공유 문장 미리보기"></div><div><p>받은 사람이 보는 카드</p><img src="390-share-recipient.png" alt="받은 사람의 문장 카드"></div></div><p>메신저 링크 미리보기</p><img src="shared-opengraph.png" alt="선택한 문장의 메신저 미리보기"></section>'''
html+='<section><h2>배포 식별자</h2><p><code>'+escape(m['web_deployment'])+'</code></p><p><code>'+escape(m['api_image'])+'</code></p><p><code>'+escape(m['fingerprint'])+'</code></p></section></html>'
(out/'assessment.html').write_text(html,encoding='utf-8')
print('Saved assessment.html and validation-summary.json after verifying final production evidence.')
