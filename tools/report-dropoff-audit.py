"""Evidence-labeled drop-off audit, without inventing user exit rates."""
import csv,json
from pathlib import Path
from html import escape
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/dropoff-audit-20261019'

def main():
    browser=json.loads((OUT/'browser/findings.json').read_text(encoding='utf-8'))
    checks=browser['checks'];mobile=next(c for c in checks if c['width']==390)
    assert len(checks)==3 and not browser['errors']
    assert all(c['failure']['offerTop'] is None and c['failure']['answerVisible'] for c in checks)
    assert all(not c['storage']['questionPreserved'] and c['storage']['extraProductSelection'] for c in checks)
    assert browser['faultChecks'][-1]['loadingMessageAlongsideFailure']
    delta=mobile['comparison']['offerTop']-mobile['free']['offerTop']
    items=[]
    def add(id,priority,stage,kind,title,evidence,action,file,needle):
        lines=(ROOT/file).read_text(encoding='utf-8').splitlines()
        line=next((i for i,s in enumerate(lines,1) if needle in s),None)
        assert line,(file,needle)
        items.append(dict(id=id,priority=priority,stage=stage,kind=kind,title=title,evidence=evidence,action=action,source=f'{file}:{line}'))
    add('D01','P2','첫풀이 → 무료','화면 확인·영향 미측정','계속 읽기 버튼이 세 카드와 선택 질문 뒤에 있음',f'390px 화면에서 버튼의 문서상 Y 좌표 {mobile["first"]["continueTop"]}px. 첫 화면에는 이어 읽기 버튼이 없음. 질문 응답은 필수가 아님.','읽기 진행과 무료 다음 단계 위치를 작은 안내로 보여주고 CTA 도달·클릭을 분리 측정.','apps/web/components/HookSegments.tsx','teaser-free-promise')
    add('D02','P2','첫풀이·무료 불러오기','오류 주입·복구 확인','초기 요청 실패 시 내용 대신 오류 화면', '첫풀이와 무료 요청에 각각 503을 주입. 오류와 재시도 버튼 표시, 재시도 성공을 확인. 실제 운영 장애 빈도는 미측정.','초기 요청 대기·실패·재시도 성공을 구분 집계하고 복구 중 중복 요청을 줄임.','apps/web/lib/api.ts','20000')
    add('D03','P2','무료 시작','코드·화면 확인','답하지 않고 읽는 핵심 비교가 접혀 있음','초기 화면은 상황 선택이 먼저 보이고, 읽기 전용 비교는 details를 펼쳐야 함. 답변을 해야 읽는다고 오해할 가능성은 사용자 검증 필요.','첫 비교 한 쌍을 본문에서 보여주거나 읽기·답변 경로를 같은 수준으로 제시.','apps/web/components/CurrentProblemReading.tsx','free-reading-comparison')
    add('D04','P1','무료 비교 → 심화 안내','화면 확인·영향 미측정','전체 사례를 펼치면 다음 결정이 멀어짐',f'390×800 화면에서 심화 안내의 문서 Y 좌표 {mobile["free"]["offerTop"]} → {mobile["comparison"]["offerTop"]}px, {delta}px 증가. 세 상황의 여섯 이유를 한꺼번에 읽는 경로.','상황별로 나눠 읽기와 현재 읽기 위치 표시를 제공. 읽기를 방해하지 않는 심화 안내 이동 수단 검토.','apps/web/components/CurrentProblemReading.tsx','spec.options).map')
    add('D05','P2','상황·이유 선택','콘텐츠 가설','제시된 상황에 맞지 않는 독자의 경로','11개 주제·23개 상황·46개 이유는 실제 경험 전체를 대표하지 않음. 모름·미응답에는 비교와 일반 심화 경로가 유지됨. 선택률이 낮아도 바로 이탈로 계산하면 안 됨.','상황 불일치와 읽기 지속 여부를 따로 보고 실제 사용자 사례로 선택지 보완.','apps/web/components/CurrentProblemReading.tsx',"situation:'unknown'")
    add('D06','P1','답 변경 → 심화 안내','오류 재현','재풀이 실패 시 가격 안내 전체가 사라짐','세 화면 폭에서 503 주입 시 무료 선택 답은 유지되지만 reading-paid-next가 없어짐. 다시 연결하기로 복구됨.','선택 답의 결과는 보류하되, 검증된 일반 심화 안내와 가격 확인 경로를 별도로 유지. 오래된 선택 결과를 새 답의 결과처럼 표시하지 않음.','apps/web/components/FreeReadingJourney.tsx','!pending && !rejected')
    add('D07','P1','심화 안내 → 가격','오류 재현','저장 실패 시 질문 유실·상품 재선택','sd.reading-intent 저장을 차단하자 320·390·1366px 모두 이전 질문이 사라지고 상품 선택 목록으로 돌아감. 페이지 이동은 가능하지만 추가 선택 필요.','현재 탭의 메모리 상태로 질문과 상품 선택을 전달하고 저장 실패에만 의존하지 않도록 복구.','apps/web/lib/reading-intent.ts','sessionStorage.setItem')
    add('D08','P2','가격 → 결제 조건','화면 확인·영향 미측정','질문·미리보기·상품 설명을 반복해서 읽게 됨',f'선택 질문은 정상 경로에서 유지됨. 다만 소개, 선택 질문 미리보기, CheckoutReveal, 다른 예시와 분량 설명 뒤 결제 조건이 있음. 390px의 조건 위치 Y={mobile["price"]["termsTop"]}px. 조건 바로가기 링크는 존재.','선택 질문의 새 정보·총액·결제 조건을 우선하고 중복 예시는 선택 펼침으로 정리.','apps/web/app/pay/page.tsx','<CheckoutReveal')
    add('D09','P2','가격 내용 확인','콘텐츠 가설','개인 질문 아래 상담자 공통 설명이 반복됨','CheckoutReveal의 hook·after는 상담자별 고정 문구. 현재 문제의 비용·실행 방법을 기대한 독자가 일반 시기·성향 설명으로 느낄 가능성. 포함 상품 자체가 틀렸다는 증거는 아님.','현재 선택한 심화 본문에서 전달 항목을 가져오고 공통 상품 소개와 구분.','apps/web/components/CheckoutReveal.tsx','const reveal=')
    add('D10','P1','가격 미리보기','오류 재현','미리보기 실패와 로딩 안내가 동시에 남음','pay/peek 503 주입 시 오류·재시도와 함께 CheckoutReveal에 불러오고 있어요가 남음. 사용자가 기다려야 하는지 재시도해야 하는지 불명확.','loading/error/ready 상태를 하위 미리보기에도 전달해 오류 시 로딩 문구 제거.','apps/web/components/CheckoutReveal.tsx','이 사주로 만든 해석 예시를 불러오고')
    add('D11','운영 확인','결제 가능 상태','로컬 확인·운영 미확인','PG 연결 불가 시 구매 자체가 막힘','로컬 검증 환경에서 결제 서비스 준비 안내 확인. 운영 사이트도 같은 상태인지는 확인하지 않았으므로 운영 장애라고 단정하지 않음.','운영 sales-status·PG 키 설정·콜백 설정을 실제 배포 환경에서 확인.','apps/web/app/pay/page.tsx','sales?.reason === "gateway_setup"')
    add('D12','P2','주문·결제창·승인','코드 확인·실결제 미실행','결제 단계별 실패를 읽기 버전과 함께 봐야 함','주문 준비·SDK·취소·실패·서버 승인 이벤트와 사이트 전체 진단은 이미 있음. reading_retention 전용 집계는 pay_start/checkout_blocked/payment_approved 중심이므로 단계별 원인을 같은 새 버전 표에서 보기 어려움.','기존 checkout_stage·checkout_request·pay_cancel·pay_fail을 같은 읽기 진입 집단과 시간순으로 연결. 이벤트를 새로 만들기 전에 기존 이벤트 재사용.','services/api/reading_retention.py',"after_price={k:set()")
    add('D13','P2','첫풀이 노출 측정','코드 확인','옛 hook_shown은 세 카드가 마운트되면 모두 기록','maskedPreview 분기에서 세 카드 hook_shown을 한 번에 기록. 실제 읽기 노출과 달라 옛 hook 지표만 보면 중간에 떠난 사람을 찾기 어려움. 새 reading_value와 구분 필요.','옛 지표를 마운트 의미로 명시하거나 카드별 실제 노출로 변경.','apps/web/components/HookSegments.tsx','segments.forEach')
    add('D14','P1','첫풀이 중간 이탈 측정','코드 확인','두 번째 카드의 독립 노출 지점 없음','첫 번째와 마지막 카드는 ReadingExposure로 감싸지만 index===1은 일반 div. 첫 장에서 멈춤과 둘째 장에서 멈춤을 분리할 수 없음.','세 카드의 시작·끝 노출을 각각 다른 단계로 기록. 독해 완료로 부르지 않음.','apps/web/components/HookSegments.tsx','index===1?')
    add('D15','P1','무료 끝 → 심화 안내 측정','코드 확인','핵심 노출 이후의 중간 미도달 집계 부족','무료 마지막 구간과 제안 노출 이벤트는 있으나 전용 transitions는 첫→무료, 무료→핵심, 제안→가격 세 개. 무료 끝→제안→가격 버튼을 나눠 보는 집계가 없음.','기존 stage 6·stage 4·reading_price stage 0을 순서대로 연결해 구간별 분모와 도달 수 표시.','services/api/reading_retention.py','transitions=[')
    add('D16','P1','가격 노출 측정','코드 확인','가격 보기 이벤트가 실제 가격 노출과 다름','tiers 응답이 오면 reading_price d1이 기록됨. 가격이 뷰포트에 들어왔는지 확인하지 않음. 상품 정보 도착과 가격 노출을 구분하지 못함.','상품 응답 완료와 금액·결제 버튼 실제 노출을 별도로 기록.','apps/web/app/pay/page.tsx','track("price_view"')
    add('D17','P2','노출 신호 해석','코드 확인','3초·50% 노출을 못 채운 독자는 미노출로 남음','빠르게 읽거나 큰 글씨로 읽는 경우 3초/절반 노출 조건을 충족하지 않을 수 있음. 긴 요소는 작은 뷰포트에서 절반 노출이 어려울 수 있음. 이는 이해도나 만족도의 증거가 아님.','시작·끝의 작은 관찰 지점과 활성 읽기 시간을 함께 보고 노출 정의 표시.','apps/web/components/ReadingExposure.tsx','intersectionRatio>=.5')
    add('D18','P2','저장·추적 제한 환경','코드 확인','저장 제한 독자의 경로가 집계에서 빠짐','sid 저장 실패 시 빈 문자열 반환 후 track이 중단됨. 추적 차단, 브라우저·기기 변경도 이어지는 집계에 한계.','추적 불가 비중을 식별 가능한 범위에서 별도 표시하고 사람 수로 부르지 않음. 개인정보를 더 모아 무리하게 이어붙이지 않음.','apps/web/lib/track.ts','if (!s) return;')
    add('D19','정상 종료 구분','무료 완료·거절·휴식','코드 확인','무료로 충분·모름·다름을 결함 이탈로 세면 안 됨','무료로 충분해요와 거절·휴식 경로가 있음. 자발적 설문은 선택한 독자 일부의 신호이며 전체 만족도는 아님.','만족 종료·판단 보류·대안 이동·기술 실패·관찰 불가를 구분. 결제하지 않았다는 이유만으로 실패 판정하지 않음.','apps/web/components/ReadingRetentionFeedback.tsx','무료 내용으로 충분해요')
    add('D20','운영 확인','실제 이탈률 확정','자료 한계','새 버전 실사용 이탈률을 확정할 자료 없음','검사한 작업 폴더·로컬 QA 폴더의 이벤트 파일 모두 읽기 버전 26101901 이벤트 0건. 운영 DB 전체를 조회한 결과는 아님. 합성 1만 건과 로컬 오류 주입은 사람의 이탈률을 측정하지 못함.','운영 익명 이벤트에서 새 버전·QA 제외·7일 관찰 완료 집단으로 구간별 이탈을 계산.','services/api/reading_retention.py','VERSION=26101901')
    scope=dict(browser_widths=[320,390,1366],height=800,synthetic_birth='1993-11-25, F, hour unknown',topic='saving',actual_payment_executed=False,production_events_checked=False,app_modified=False)
    (OUT/'issues.json').write_text(json.dumps(dict(scope=scope,items=items),ensure_ascii=False,indent=2),encoding='utf-8')
    with (OUT/'issues.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(items[0]));w.writeheader();w.writerows(items)
    html='''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>첫풀이·무료풀이 이탈 지점 감사</title><style>body{max-width:1100px;margin:24px auto;padding:18px;font:16px/1.8 system-ui;color:#232a27}.note{padding:18px;background:#fff0c6}article{border-top:1px solid #ccc;padding:15px 0}.tag{font-weight:700;color:#875416}table{width:100%;border-collapse:collapse}td,th{border:1px solid #ddd;padding:8px}.table{overflow:auto}small{overflow-wrap:anywhere}a{color:#155f3b}img{max-width:100%}</style><h1>이탈 지점 점검</h1><p>2026-10-19 · 개선본 로컬 화면·코드·오류 주입 검사</p>'''
    html+='<p class="note">실제 사람이 어디서 몇 % 떠났는지는 확인하지 못했습니다. 이 보고서는 재현된 오류 3개, 화면상 마찰과 계측 공백, 운영 확인 항목을 포함한 20개 점검 지점입니다. 코드 수정이나 실제 결제는 실행하지 않았습니다.</p>'
    html+='<h2>우선 처리할 세 가지 오류</h2><ol><li>재풀이 실패 시 가격 안내가 통째로 사라짐 — 무료 답은 유지, 재시도는 가능.</li><li>질문 전달용 저장 실패 시 가격 화면에서 질문이 유실되고 상품을 다시 골라야 함.</li><li>본문 미리보기 실패 후에도 로딩 문구가 남아 오류·대기 안내가 충돌.</li></ol>'
    html+='<h2>전 구간 점검표</h2><div class="table"><table><tr><th>구간</th><th>확인한 것</th><th>남은 확인</th></tr>'
    stages=[('첫풀이 요청','503 오류·재시도 복구','실사용 대기·장애 빈도'),('첫풀이 1·2·3장','CTA 위치·두 번째 카드 계측 누락','장별 실제 미도달률'),('무료 진입','미응답 안내·초기 실패 복구','읽기 경로 발견률'),('상황별 읽기','펼침 후 안내 위치 이동','길이 때문에 나가는지'),('답변·모름·다름','선택 유지·기존 비교 경로','실제 상황 적합도'),('재풀이 연결','503 시 안내 소실·재시도 복구','네트워크별 발생률'),('가격 이동','정상 질문 유지·저장 실패 시 유실','추적·저장 제한 환경 비중'),('미리보기','실패·로딩 충돌','운영 응답 시간'),('상품·조건','반복 설명·조건 링크 존재','가격·가치·분량별 거절 이유'),('결제 가능 상태','로컬 PG 미연결','운영 PG 설정'),('주문·SDK·취소·승인','기존 이벤트·재확인 경로 코드 점검','실제 PG 흐름·승인 후 복원'),('유료 열람','report 오류·재시도 코드 존재','실제 구매 권한으로 열람·다른 기기 복원')]
    html+=''.join('<tr>'+''.join('<td>'+escape(s)+'</td>' for s in row)+'</tr>' for row in stages)+'</table></div>'
    html+='<h2>화면 측정</h2><p>동일 합성 사주·저축 고민·뷰포트 높이 800px. 아래는 문서의 Y 좌표이며, 사용자가 실제로 스크롤한 거리나 이탈률은 아닙니다.</p><div class="table"><table><tr><th>폭</th><th>첫풀이 계속 버튼</th><th>무료 심화 안내</th><th>비교를 펼친 뒤</th><th>증가</th><th>결제 조건</th></tr>'
    for c in checks:html+='<tr>'+''.join(f'<td>{v:,}</td>' for v in [c['width'],c['first']['continueTop'],c['free']['offerTop'],c['comparison']['offerTop'],c['comparison']['offerTop']-c['free']['offerTop'],c['price']['termsTop']])+'</tr>'
    html+='</table></div><h2>20개 점검 지점</h2>'
    for i in items:html+=f'<article><span class="tag">{i["id"]} · {i["priority"]} · {i["kind"]}</span><h3>{escape(i["stage"])} — {escape(i["title"])}</h3><p>{escape(i["evidence"])}</p><p><strong>조치·측정:</strong> {escape(i["action"])}</p><small>{escape(i["source"])}</small></article>'
    html+='<h2>실제 이탈을 판별할 기준</h2><p>첫 카드 → 둘째 → 셋째 → 무료 본문 → 읽기 전용 비교 또는 선택 답 → 무료 끝 → 심화 안내 → 가격 버튼 → 실제 금액 노출 → 결제 조건 → 결제 클릭 → SDK 요청 → 서버 승인 → 유료 본문 노출을 순서대로 연결해야 합니다. 가격이 싫어서 떠났는지와 가격을 보기 전에 기술 문제로 막혔는지는 분리해야 합니다.</p><p>재방문을 포함한 7일 관찰이 끝난 익명 브라우저를 분모로 쓰고, 아직 관찰 중인 집단·QA·추적 불가·다른 상품은 구분합니다. 정상 종료와 기술 실패를 합쳐 단일 이탈률로 부르지 않습니다.</p>'
    html+='<h2>재현 증거</h2><p><a href="issues.csv">점검 목록 CSV</a> · <a href="issues.json">근거·우선순위 JSON</a> · <a href="browser/findings.json">브라우저 원본</a> · <a href="local-log-coverage.json">로컬 로그 범위</a></p><p><a href="browser/390-refresh-failure.png">재풀이 실패</a> · <a href="browser/390-intent-storage-failure.png">질문 전달 실패</a> · <a href="browser/preview-failure.png">미리보기 오류·대기 충돌</a></p><img src="browser/390-refresh-failure.png" alt="무료 답 이후 재연결 오류로 가격 안내가 보이지 않는 화면"><h2>범위</h2><p>첫풀이 이후 현재 기본 풍운·저축 경로를 세 폭에서 검사했습니다. 모든 주제·브라우저·실사용 장애를 재현한 것은 아닙니다. 유입 광고·출생정보 입력 이전 구간, 운영 DB, 실 PG 결제, 유료 권한 복원은 이 브라우저 검사 범위 밖입니다. 운영 데이터와 별도 실환경 검증 없이 모든 이탈 원인을 확정했다고 말할 수 없습니다.</p></html>'
    (OUT/'report.html').write_text(html,encoding='utf-8')
    print(json.dumps(dict(points=len(items),reproduced_defects=3,mobile_comparison_push_px=delta,browser_exceptions=len(browser['errors']),actual_payment_executed=False)))

if __name__=='__main__':main()
