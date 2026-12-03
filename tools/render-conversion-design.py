"""Observed funnel and a clearly labelled planning calculator; no invented forecast."""
from pathlib import Path
from html import escape
from statistics import NormalDist
import json
import math

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/conversion-design-20260929'
d=json.loads((OUT/'observed.json').read_text('utf-8'))
allc=d['all_cohort']; mature=d['mature_cohort']
z=NormalDist().inv_cdf(.975); power=NormalDist().inv_cdf(.8)
def sample(p0,p1):
    mean=(p0+p1)/2
    return math.ceil((z*math.sqrt(2*mean*(1-mean))+power*math.sqrt(p0*(1-p0)+p1*(1-p1)))**2/(p1-p0)**2)

table=['| 단계 | 최근 30일 진입 집단 | 7일 관찰 완료 집단 | 관찰 완료 집단의 다음 단계 미관측 |','|---|---:|---:|---:|']
for a,b in zip(allc['steps'],mature['steps']):
    lost=b['not_observed_at_next']
    table.append(f"| {b['label']} | {a['reached']} | {b['reached']} | {lost if lost is not None else '—'} |")
plans=[
 {'priority':'P0','stage':'측정 신뢰성','fact':'a5b가 서버 허용 화면 목록에 없고, QA 브라우저가 일반 계측을 통과한다.','change':'누락 이벤트 복구, QA 구분, 방문·릴리스·경로 식별, 서버 승인 대조','metric':'계약 테스트 전체 통과·승인/주문 대조 차이 0·미분류율 공개'},
 {'priority':'P0','stage':'결제 가능 여부','fact':'현재 ready/live는 true. 과거 차단·실패 기록의 상세 원인은 부족하다.','change':'가격 준비·SDK 호출·사용자 취소·승인 실패·권한 부여를 분리','metric':'각 실패에 원인 코드·재시도 결과·서버 승인 연결'},
 {'priority':'P1','stage':'첫 유입 → 개인화된 첫 답','fact':'관찰 완료 20 중 고민 화면 12. 5개 상황 질문은 첫 답 전에 필수다.','change':'결과 예시와 가격 범위를 먼저 안내하고, 상황 질문은 첫 답 뒤 선택적으로 확장','metric':'개인화 첫 답 도달률·도달 시간·7일 서버 승인율'},
 {'priority':'P1','stage':'첫 해석 → 무료 상세','fact':'8 중 6이 무료 상세 도달. 연속 응답 흐름과 여러 버전의 기록이 섞여 있다.','change':'핵심 결론·사주 근거·실제 확인점 먼저 제공, 맞음/아님 피드백은 선택','metric':'무료 상세 도달률·불일치 비율·피드백 건너뛰기'},
 {'priority':'P1','stage':'무료 상세 → 상품','fact':'6 중 3이 상품 화면 도달. 노출과 클릭 집계도 일부 불일치한다.','change':'무료/유료 차이를 세 질문으로 설명하고 해당 사주의 실제 추가 본문과 총액을 함께 표시','metric':'유료 가치 노출→상품 열람→서버 승인, 환불·불일치'},
 {'priority':'P1','stage':'상품 → 승인','fact':'상품 3, 결제 시작 이벤트 1, 서버 승인 0. 연속 결제 경로의 원인은 더 쪼개야 한다.','change':'고른 질문·캐릭터·총액·결제 종류를 유지하고, 긴 설명을 접으며 비회원 결제와 복구 경로 강조','metric':'클릭→주문 준비→SDK 연결→승인→유료 열람'},
 {'priority':'P2','stage':'구매 후 가치','fact':'검증된 구매 표본이 없다.','change':'결제 직후 구매한 답으로 바로 이동, 보관·재열람·실천 기록과 환불 경로 제공','metric':'첫 유료 열람률·7일 재열람·실제 환불액/순매출'},
]
events=[
 ('landing_view','첫 화면이 실제 표시됨','진입 경로·릴리스별 1회'),
 ('flow_started','사용자가 분석 시작을 누름','기존 자동 a1 표시와 정의를 버전으로 분리'),
 ('situation_view','a5b 질문이 렌더됨','출생·질문 내용은 보내지 않음'),
 ('situation_progress','질문 1~5 중 응답한 위치','응답값 대신 단계 번호만'),
 ('situation_complete','상황 질문을 완료함','건너뛰기는 별도 이벤트'),
 ('birth_form_started','입력 시작','입력값 전송 금지'),
 ('birth_validation_failed','입력 유효성 검사를 통과하지 못함','잘못된 날짜·누락 등 열거 코드만'),
 ('chart_requested','계산 요청 시작','실패 코드와 시간 측정의 시작'),
 ('chart_completed','계산 응답이 확인됨','요청 ID로 재시도 구분'),
 ('first_reading_visible','첫 개인화 결론이 표시됨','데이터 수신과 실제 표시 구분'),
 ('paid_value_visible','유료 차이 설명이 화면에 보임','50%·1초를 qualified_view로 별도 측정'),
 ('paid_value_clicked','가격/추가 내용 버튼 클릭','qualified_view가 없어도 클릭을 유효 행동으로 보존'),
 ('product_view','선택 상품·실제 가격이 표시됨','이동 의도인 price_view와 구분'),
 ('checkout_clicked','결제 버튼 클릭','SDK가 열렸다는 의미로 쓰지 않음'),
 ('order_prepared','서버가 주문·금액을 생성함','서버 이벤트, 내부 주문 참조'),
 ('checkout_sdk_requested','SDK 호출함','실제 창 표시를 관측 못 하면 opened로 부르지 않음'),
 ('checkout_result','취소·네트워크·설정·승인 실패 등','고정된 원인 코드, 원문 오류 전송 금지'),
 ('payment_approved','서버에서 PG 승인과 금액 확인','주문별 멱등 기록; 클라이언트에서 생성 불가'),
 ('entitlement_ready','구매 권한 부여 완료','승인과 권한 오류를 분리'),
 ('paid_reading_opened','유료 본문 열림','부여된 상품과 연결하되 생년월일은 계측하지 않음'),
 ('payment_refunded','서버에서 실제 환불 확인','부분 환불·전액 환불 금액과 재시도 중복 방지'),
]
contract={'status':'design_only_not_deployed','schema_version':3,
          'identity':['random_browser_id','random_visit_id','event_id','sequence'],
          'context':['release_id','flow_version','route_type','traffic_class','device_class','channel_code','experiment_id','variant','server_received_at'],
          'forbidden':['birth_data','name','email','question_text','selected_answer','chart_id','raw_error','card_data','IP'],
          'events':[{'name':a,'trigger':b,'rule':c} for a,b,c in events]}
(OUT/'event-contract.json').write_text(json.dumps(contract,ensure_ascii=False,indent=2),encoding='utf-8')

report=f'''# 실제 결제 전환 진단과 개선 설계 · 2026-09-29

## 먼저 확정할 수 있는 답

**현재 자료로 실제 방문자 1만 명 중 몇 명이 결제할지 신뢰할 수 있게 예측할 수 없다.** 앞선 가상 사주 1만 건은 풀이 생성 검사이며 구매 행동 실험이 아니다. 지금 측정된 0건을 “1만 명도 0명”으로 확대하지 않는다.

운영 집계를 {d['collected_at']}에 읽기 전용으로 가져왔다. 계측 2,826건, 최근 30일 전체 기록의 익명 브라우저 52개, 정해진 신규 진입 집단 31개다. 이 중 7일 관찰을 마친 집단은 20개이고 11개는 아직 관찰 중이다. 동일 사람이 기기·브라우저를 바꾸면 다른 단위가 된다.

이전 운영 화면 자동검사는 `admin:false`로 일반 흐름을 통과하며 이벤트를 차단하지 않았다. QA와 실제 고객을 완전히 분리할 정보가 없으므로, 현재 집계를 순수 고객 31명이라고 부를 수 없다. 새 개인화 배포는 오늘 이루어져 7일 관찰 집단으로 효과를 판단할 수도 없다.

## 지금 관찰된 경로

{chr(10).join(table)}

단위는 사람 수가 아닌 익명 브라우저다. 표는 정해진 순서로 관찰된 도달 수다. 마지막 열은 다음 단계가 관찰되지 않은 수이며, 정확한 이탈 이유나 영구적인 포기를 뜻하지 않는다. 직행·재방문·누락 이벤트가 있으면 순차 표에서 빠질 수 있다. 현재 집단에는 서로 다른 화면 버전도 섞여 있다.

관찰 완료 집단의 이벤트별 도달은 결제 시작 1, 결제 실패 1, 서버 승인 0이다. 결제 시작은 현재 코드상 버튼 클릭 때 기록되며, PG 창 표시를 확인한 수가 아니다. 실패 1건이 그 시작 1건과 동일 방문에서 이어졌는지까지 이 집계만으로 단정하지 않는다.

최근 30일 전체에는 클라이언트 `pay_done` 1건과 d3 화면 도달이 있지만 서버 `payment_approved`는 0이다. 따라서 클라이언트 완료 화면을 매출로 세지 않는다. 보관 중인 최근 주문은 pending 5·canceled 10이며 승인시각을 가진 승인 주문은 0이다. canceled 10건을 환불 10건으로 해석하지 않는다. pending은 하루 뒤 만료되므로 남아 있는 주문 수를 누적 시도 수로 쓰지 않는다. 이 조회는 PG 정산 장부의 대사가 아니다.

현재 공개 판매 상태는 ready=true이고 서버 결제 설정은 enabled=true·live=true다. 설정이 준비됐다는 뜻이며 실제 카드 승인 성공을 증명하지는 않는다. 과거 차단 기록을 현재도 결제가 불가능하다는 증거로 쓰지 않는다.

## 확인된 측정 문제와 먼저 할 일

| 확인된 문제 | 근거 | 영향 | 설계 |
|---|---|---|---|
| a5b 기록 누락 | `page.tsx`는 useScreen(a5b), `analytics.SCREENS`에는 a5b 없음 | 고민 선택 뒤 5문항 중 어디서 멈췄는지 모름 | 화면 허용 목록·질문 단계 완료/건너뛰기 이벤트·계약 테스트 추가 |
| 운영 QA 혼입 | `check-plain-reading.cjs`는 일반 방문으로 실행 | 현재 비율을 고객 전환율로 쓸 수 없음 | 별도 인증된 QA 계측 표시/테스트 수집처. 관리자 권한으로 결제 권한을 열어 우회하지 않음 |
| 노출보다 클릭이 많은 항목 | 첫 안내 위치: 노출 2, 클릭 4, 겹친 클릭 1 브라우저 | 무효 클릭인지 빠른 클릭인지 구분 안 됨 | 실제 표시와 1초 이상 표시를 분리. 클릭이 1초보다 빠르면 유효 클릭으로 따로 집계 |
| 가격 화면 도달 정의 혼합 | price_view가 이동 버튼 클릭 시에도 발생 | 실제 표시 전에 실패한 사용자를 가격을 본 사람으로 셈 | 상품 렌더 완료 product_view와 이동 클릭을 분리 |
| 단계 순서·경로 의존 | 화면별 순차 진행, 직행 경로 별도 존재 | 중간 사건 누락 시 뒤 단계도 미도달 처리 | 경로별 진단 표와 전체 진입 집단의 승인율을 분리 |
| 유입 분류 누락 | 31개 중 11개 분류 없음, 분류된 검색·소셜 0 | 유입 1만 명의 품질을 가정할 근거 부족 | 채널 코드를 허용 목록으로 저장하고 미분류율 공개 |
| 배포별 비교 불가 | flow version 2는 있으나 개별 릴리스 식별 없음 | 오늘 풀이 개선 효과를 과거와 분리하기 어려움 | release_id·flow_version·experiment_id 별도 저장 |
| 종료 시점 오해 | drop_guess는 화면 전환 effect cleanup에도 발생 | 읽고 다음으로 이동한 행동을 이탈로 오인 가능 | 체류 이벤트로만 사용. 종료는 관찰창 내 후속 사건 유무로 계산 |
| 결제 실패 원인 부족 | pay_fail은 대개 이유 없는 사건, catch의 일부 준비 실패는 계측 없음 | 가격 거부·취소·오류를 구분 못 함 | SDK 요청, 취소, 준비 실패, 서버 거절, 승인 후 권한 오류를 나누기 |

첫 화면의 flow_started 31개와 같은 시간창 안의 a1 screen 16개처럼 사건 간 정합성이 맞지 않는 부분도 있다. 첫 진입 timestamp·동시 사건 정렬·누락·과거 수집 변경을 감사하고, 어떤 값이 정답인지 임의로 골라 채우지 않는다.

## 화면별 개선 설계

1. **첫 화면: 무엇을 얻는지 먼저 알게 한다.** 선택한 고민에서 실제로 받을 결론·근거·확인할 조건을 짧게 보여준다. 무료 범위와 추가 구매의 실제 가격 범위를 함께 알린다. CTA는 “내 사주로 먼저 확인하기”. 전체 캐릭터 탐색은 선택 경로로 유지하고 시작 버튼과 경쟁시키지 않는다. 가짜 후기·인원·기한은 쓰지 않는다.
2. **입력: 첫 가치를 보기 전의 요구를 줄인다.** 현재의 고민 선택 → 상황 5개 → 출생 정보 순서를 실험군에서 고민 선택 → 필수 출생 정보 → 첫 해석 → 상황 보완으로 바꾼다. 대조군은 현행 유지. 출생시간 모름과 성향 비교 건너뛰기는 유지한다. 일부만 답할 수 있게 바꿀 경우 먼저 부분 답변 계약을 구현해야 한다. 현재 선택 로직은 4·5번 답을 함께 요구하므로 프런트에서 한 문항만 지우면 안 된다.
3. **첫 해석: 결론을 읽기 위해 동의할 필요가 없게 한다.** 결론 한 가지, 이 사주에서 나온 이유, 실제 경험으로 확인할 질문을 먼저 보여준다. 맞음/아님/모르겠음은 선택 피드백으로 둔다. 틀렸다고 답한 사용자에게 불안이나 추가 결제로 해소할 수 있다는 표현을 쓰지 않는다. 개인화 근거는 언제든 펼쳐 볼 수 있게 한다.
4. **무료에서 유료로: 글자 수보다 추가로 해결할 문제를 보여준다.** “무료에서 확인한 것 / 추가로 비교할 것”을 나란히 제시한다. 예: 무료는 태어난 구조와 올해 주제, 추가는 잘 통하는 조건과 막히는 조건·긴 운과 올해가 함께 닿는 자리·실제 선택 전에 확인할 항목. 해당 사주로 생성한 실제 미리보기, 선택한 캐릭터, 총액, 한 번 결제 여부를 한 카드에 배치한다. 제공하지 않는 월별 사건 예측을 판매 문구로 약속하지 않는다.
5. **상품에서 결제로: 고른 질문이 끝까지 유지되게 한다.** 캐릭터·질문·정확한 가격·포함 범위·결제 종류·환불 조건을 결제 버튼 가까이에 둔다. 긴 목차는 접고 비회원 결제 경로를 분명히 한다. 기존 한 번/정기 결제 구분과 실제 금액을 유지한다. 주문 준비 실패는 원인에 맞는 재시도와 입력 보존으로 복구하며, 취소를 실패와 구분한다.
6. **구매 후: 결제한 질문의 답으로 바로 이동한다.** 승인 후 구매 권한과 실제 유료 열람을 별도로 확인한다. 승인됐는데 결과를 못 받은 경우를 0으로 만드는 것이 선행 조건이다. 나중에 다시 읽기·내역 복구·환불 문의를 쉽게 찾게 한다. 재구매나 재열람을 첫 구매율과 섞지 않는다.

위 변경은 검증할 가설이다. 현재 미진행 인원이 “질문이 많아서”, “가격이 비싸서” 떠났다고 확인한 것은 아니다.

## 우선순위와 완료 조건

| 우선순위 | 대상 | 핵심 변경 | 판단 지표 |
|---|---|---|---|
'''+ '\n'.join(f"| {p['priority']} | {p['stage']} | {p['change']} | {p['metric']} |" for p in plans)+f'''

1~2일차 예상 작업은 계측 복구와 QA 분리, 3~4일차는 입력·첫 해석의 실험안, 5~6일차는 유료 가치 카드와 결제 오류 분류, 7일차는 과업 테스트와 계측 검수다. 이는 작업 순서의 예상치이며 7일 만에 전환 효과를 증명한다는 일정이 아니다. 효과 판정은 필요한 유입과 마지막 참여자의 7일 관찰이 끝난 뒤 한다.

## 1만 명에 대한 숫자는 이렇게 다룬다

현재 결제 인원 예측값은 **산정 불가**다. 다음은 오직 비율을 인원으로 환산한 표다.

| 실제로 달성한 전환율이 이렇다면 | 1만 유입당 결제 인원 환산 |
|---|---:|
| 0.5% | 50 |
| 1% | 100 |
| 2% | 200 |
| 3% | 300 |
| 5% | 500 |

계획용 목표 예시는 10,000 → 시작 65% → 정보 완료 70% → 첫 답 도달 92% → 상품 열람 40% → 결제 클릭 15% → 서버 승인 80%다. 곱하면 약 201건(2.01%)이다. **모든 단계 비율은 임의의 목표 입력값이며 현재 추정치·약속·신뢰구간이 아니다.** 실제 수치가 쌓이면 같은 채널·기기·경로 집단의 측정값으로 바꾼다. 직행 경로는 별도 모델을 둔다.

이탈 인원이 큰 단계만 고치지 않는다. 단계 i에서 예상되는 승인 증가 = 해당 단계 도달 수 × 통과율 개선폭 × 이후 단계 승인 확률이다. 현재는 개선폭과 후속 승인 확률을 측정하지 못했으므로, 장애와 측정 누락을 먼저 고친 다음 실험으로 값을 채운다.

## 실제 1만 유입을 검증하는 실험 계약

- 분모: 분석에 포함되는 실제 외부 방문의 첫 노출 익명 브라우저. 봇·명시된 QA·관리자 방문을 별도 기록한다. 확인 불가능한 트래픽은 미분류로 남기며 사람 수라고 단정하지 않는다.
- 분자: 첫 노출 후 7일 이내 첫 결제가 서버에서 승인된 브라우저 수. 새로고침·중복 콜백은 한 주문/한 구매자로 중복 제거한다. 구독 갱신은 별도다.
- 첫 화면 유입, 분석 시작, 상품 화면, 결제 클릭, 서버 승인율을 각각 정의한다. 7일 미완료 집단은 결제하지 않은 사람으로 확정하지 않고 미성숙으로 표시한다.
- 외부 유입을 50:50으로 무작위 배정하고 같은 브라우저의 배정을 유지한다. 가격과 해석 내용을 동시에 바꾸지 않는다. 한 실험에서 변경한 단계 하나의 효과를 읽는다.
- 현재 기존 첫 화면 실험은 성숙 표본 5 대 8, 승인 0 대 0이다. 승자를 고를 수 없다. 새 실험에는 별도 ID를 사용하고, 기존 노출과 섞지 않는다.
- 가정 예시: 기준 2%에서 3%로 오르는 차이를 검출하려면 양측 5% 유의수준·80% 검정력의 두 비율 정규근사에서 군당 약 **{sample(.02,.03):,}명**이 필요하다. 2%→2.5%라면 군당 약 **{sample(.02,.025):,}명**이다. 기준 전환율 자체가 아직 알려지지 않았으므로 이 숫자로 지금 승리 조건을 확정하지 않는다. 1만 유입을 여러 채널·실험으로 나누면 각 비교의 표본은 더 작다.
- 표본 수와 분석 시점을 사전에 정하고 매일 유리할 때 멈추지 않는다. 운영 중 명백한 결제 장애·중복 청구·승인 후 권한 미부여가 발생하면 효과 판정과 무관하게 실험을 중단한다.
- 주 지표는 7일 서버 승인율, 함께 볼 지표는 승인 후 열람·환불 실제 금액·브라우저당 순매출·불일치 답변·지원 요청·첫 답 도달 시간이다. 비율과 차이의 구간 추정을 함께 내며 단순히 어느 쪽 숫자가 더 크다고 승자를 선언하지 않는다.

유입 경로는 아직 확정되지 않았다는 가정으로 검색·유료 광고·추천·직접 방문을 나눈다. 광고 집단의 구매율을 기존 고객에게, 또는 기존 고객 구매율을 광고 신규 1만 명에게 적용하지 않는다. 광고비와 실제 평균 결제액이 없으므로 이 문서에서 수익성이나 허용 CAC는 산정하지 않는다.

## 이탈 이유를 확인할 조사

모바일 중심 12명으로 입력·첫 답·유료 차이 이해·가격 확인 과업을 관찰한다. 4명은 신규, 4명은 무료 상세까지 읽은 뒤 미구매, 4명은 가격까지 본 뒤 미구매 집단을 목표로 모집하되 지금 로그만으로 대상자를 식별하거나 연락하지 않는다. 실제 고객이 모집되지 않으면 모집 표본임을 표시한다.

“왜 결제하지 않았나요?” 하나로 끝내지 않는다. 어떤 답을 기대했는지, 무료에서 해결된 것, 추가 구매로 무엇을 얻는다고 이해했는지, 멈춘 마지막 행동과 오류를 확인한다. 선택형 사유는 가격·추가 가치 불명확·해석 불일치·정보 입력 부담·결제 오류·나중에 보기·무료로 충분함·기타로 제공하고 응답은 선택이다. 이유 조사도 실제 행동과 대조하며, 답변이 모든 이탈자의 이유를 대표한다고 가정하지 않는다.

## 성능 신호

현재 저장된 브라우저별 최댓값의 p75는 LCP 2,172ms(30개), INP 1,936ms(6개), CLS 0.542(32개)다. 혼합 버전·QA·적은 표본이고 표준 페이지 방문 단위 집계와 달라 최신 화면의 확정 점수로 쓰지 않는다. 클릭 반응과 화면 밀림을 먼저 재측정할 신호다. 이미지 크기 예약, 글꼴 전환, 해석 확장, 고정 버튼 충돌을 화면별로 확인한다. 표준 p75 목표는 LCP≤2.5초·INP≤200ms·CLS≤0.1이다. [Google의 Core Web Vitals 기준](https://web.dev/articles/vitals).

## 계측 구현 사양과 검수

`event-contract.json`은 제안 사양이며 아직 배포하지 않았다. 생년월일·이름·질문 원문·선택 답·사주 해시·원문 오류·카드 정보는 계측에 넣지 않는다. 공개 이벤트 수집기로 주문번호나 결제용 토큰을 받지 않는다. 서버 내부에서 결제와 익명 분석 단위의 연결을 검증하고, 외부로 내보내는 것은 집계값뿐이다.

event_id 중복 제거, 방문별 sequence, 서버 수신 시간과 클라이언트 순서 구분, 재시도·뒤로 가기·직행·새로고침·휴대폰 탭 전환·광고 차단·동의 미제공·저장소 사용 불가를 각각 시험한다. 수집되지 않은 행동을 임의로 채우지 않으며 미수집 비중을 공개한다. 민감한 URL·referrer 원문 대신 채널 코드만 저장한다. 전체 미분류 방문을 데이터에서 조용히 빼서 전환율을 높이지 않는다.

승인 이벤트와 보관 주문의 연결 검사는 기존 TTL 때문에 역사 전체를 복원하지 못할 수 있다. 앞으로는 익명 주문 준비·승인·환불 사실의 보존 기간을 명시하고, PG 승인/환불 장부와 기간을 맞춰 대사한다. 카드 승인·환불을 이번 설계 작업에서 실제로 실행하지 않았다.

수집 원본은 `observed.json`, 재현 도구는 `tools/export-conversion-evidence.py`, 대시보드는 `전환설계.html`이다. 운영 집계와 계획용 가정은 화면에서 별도 영역으로 표시한다.

## 참고한 설계 근거

시험·내부 트래픽을 제외하고 시작과 완료를 명확히 정하는 원칙은 [GOV.UK 완료율 측정](https://www.gov.uk/service-manual/measuring-success/measuring-completion-rate)을 참고했다. 숫자로 멈춘 구간을 찾은 뒤 사용자 조사로 이유를 확인하는 방식은 [GOV.UK 데이터 활용 지침](https://www.gov.uk/service-manual/measuring-success/using-data-to-improve-your-service-an-introduction)을 참고했다.

총액·비회원 경로·입력 부담을 점검하는 가설에는 [Baymard의 결제 UX 연구](https://baymard.com/research-articles/current-state-of-checkout-ux)를 참고했다. 일반 전자상거래 이탈률이나 개선율을 이 사주 서비스의 예상 결제율로 가져오지 않았다.
'''
(OUT/'실측진단과개선설계.md').write_text(report,encoding='utf-8')

payload=json.dumps({'all':allc,'mature':mature,'plans':plans,'goals':[65,70,92,40,15,80],
                    'goal_names':['분석 시작','필수 정보 완료','첫 답 도달','추가 상품 열람','결제 버튼 클릭','서버 승인']},ensure_ascii=False)
html='''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>사주당 · 실제 전환 진단과 개선 설계</title>
<style>body{margin:0;background:#f3f1eb;color:#20312a;font:16px/1.75 system-ui,"Malgun Gothic",sans-serif}main{max-width:1200px;margin:auto;padding:32px 24px}h1{font-size:34px;line-height:1.35}h2{margin-top:40px}.note{background:#e7eede;border-left:5px solid #516b42;padding:20px}.warn{background:#fff4db;border-left-color:#c58c24}.stats{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin:24px 0}.stat,article{background:white;padding:20px;border-radius:12px}.num{font-size:38px;font-weight:750}label{font-weight:650}select,input{font:inherit;padding:8px;border:1px solid #adb6a6;border-radius:6px}input{width:90px}.scroll{overflow:auto}table{border-collapse:collapse;width:100%;background:white}td,th{padding:12px;text-align:left;border-bottom:1px solid #dce1d5;white-space:nowrap}.bar{height:6px;background:#48654a;margin-top:5px}.cards{display:grid;grid-template-columns:1fr 1fr;gap:16px}h3{margin:0 0 12px}.tag{font-size:13px;color:#86611d}a{color:#235c78}small{color:#55645a}button{font:inherit;padding:9px 16px;margin-left:10px;cursor:pointer}@media(max-width:700px){.stats,.cards{grid-template-columns:1fr}main{padding:20px}h1{font-size:27px}}</style>
<main><h1>1만 명의 결제 인원을 지금 예측할 수 있을까?</h1><p class="note warn"><strong>현재는 산정할 수 없습니다.</strong> 실제 운영의 익명 브라우저 표본은 적고 QA가 섞여 있습니다. 아래 실측과 목표 계산을 구분하세요. 가상 사주 1만 건의 생성 검사는 구매 행동 검증이 아닙니다.</p>
<div class="stats"><div class="stat"><div>최근 30일 진입 집단</div><div class="num">31</div><small>실제 사람 수가 아닌 익명 브라우저</small></div><div class="stat"><div>7일 관찰 완료</div><div class="num">20</div><small>11개는 아직 관찰 중</small></div><div class="stat"><div>서버 승인 결제</div><div class="num">0</div><small>1만 명도 0명이라는 예측은 아님</small></div></div>
<h2>관찰된 도달과 미진행</h2><label for="cohort">관찰 집단 </label><select id="cohort"><option value="mature">7일 관찰 완료 · 20개</option><option value="all">최근 30일 진입 · 31개</option></select><p>다음 단계 미관측에는 실제 이탈·직행·누락 가능성이 함께 있습니다. 원인을 확정한 수가 아닙니다.</p><div class="scroll"><table><thead><tr><th>단계</th><th>도달</th><th>다음 단계 미관측</th><th>진입 대비</th></tr></thead><tbody id="observed"></tbody></table></div>
<h2>개선 순서</h2><div class="cards" id="plans"></div>
<h2>목표 역산 · 실측이나 예측이 아닙니다</h2><p class="note warn">아래 비율은 전부 계획용 가정입니다. 자유롭게 바꾸어 어떤 조건이 필요할지 보세요. 표시되는 결제 인원은 목표 입력값의 곱이며 개선 효과나 약속이 아닙니다.</p><label for="visitors">가정 유입 </label><input id="visitors" type="number" min="1" max="1000000" value="10000"><button id="reset">예시 초기화</button><p>가정상 승인 인원 <strong class="num" id="total"></strong> <span id="rate"></span></p><div class="scroll"><table><thead><tr><th>가정 단계</th><th>통과율 %</th><th>남는 기대 인원</th><th>이 단계 +5%p일 때 승인 증가</th></tr></thead><tbody id="goals"></tbody></table></div><p><small>각 단계 개선의 영향은 다른 조건이 그대로라는 가정입니다. 실제 이탈 이유나 개선 가능성을 측정한 값이 아닙니다.</small></p>
<h2>실제 효과를 판단할 때</h2><p>QA를 구분하고 누락 이벤트를 복구한 뒤, 같은 유입에서 50:50으로 한 가지 변경만 비교합니다. 마지막 방문자의 7일 관찰까지 기다리고 서버 승인·유료 열람·환불을 함께 봅니다. 첫 화면 실험의 기존 5 대 8 표본으로는 승자를 고를 수 없습니다.</p><p><a href="실측진단과개선설계.md">상세 개선 설계와 실험 계약</a> · <a href="observed.json">운영 집계 원본</a> · <a href="event-contract.json">제안 계측 사양</a></p><p><small>2026-09-29 19:00 KST 수집. 실제 카드 결제·환불·메시지 발송은 실행하지 않았습니다.</small></p></main>
<script>const data=PAYLOAD;const $=s=>document.querySelector(s);function observed(){const c=data[$('#cohort').value];$('#observed').innerHTML=c.steps.map(s=>`<tr><td>${s.label}</td><td>${s.reached}<div class="bar" style="width:${s.reached/c.browsers*100}%"></div></td><td>${s.not_observed_at_next??'—'}</td><td>${(s.reached/c.browsers*100).toFixed(1)}%</td></tr>`).join('')}$('#cohort').onchange=observed;observed();$('#plans').innerHTML=data.plans.map(p=>`<article><span class="tag">${p.priority} · 확인된 사실과 검증할 변경</span><h3>${p.stage}</h3><p>${p.fact}</p><p><b>설계</b> ${p.change}</p><small>판정: ${p.metric}</small></article>`).join('');function calculate(){const n=Math.max(1,Math.min(1000000,Number($('#visitors').value)||1));const rs=[...document.querySelectorAll('.r')].map(x=>Math.max(0,Math.min(100,Number(x.value)||0))/100);const total=n*rs.reduce((a,b)=>a*b,1);let current=n;document.querySelectorAll('#goals tr').forEach((row,i)=>{current*=rs[i];row.querySelector('.remain').textContent=current.toFixed(1);const alternative=n*rs.reduce((a,b,j)=>a*(j===i?Math.min(1,b+.05):b),1);row.querySelector('.gain').textContent='+'+(alternative-total).toFixed(1)});$('#total').textContent=total.toFixed(1);$('#rate').textContent='건 · '+(100*total/n).toFixed(2)+'%'}function reset(){ $('#visitors').value=10000;$('#goals').innerHTML=data.goal_names.map((n,i)=>`<tr><td>${n}</td><td><input class="r" aria-label="${n} 가정 통과율" type="number" min="0" max="100" value="${data.goals[i]}"></td><td class="remain"></td><td class="gain"></td></tr>`).join('');document.querySelectorAll('.r').forEach(x=>x.oninput=calculate);calculate()}$('#visitors').oninput=calculate;$('#reset').onclick=reset;reset();</script></html>'''.replace('PAYLOAD',payload)
(OUT/'전환설계.html').write_text(html,encoding='utf-8')
print(json.dumps({'files':['실측진단과개선설계.md','전환설계.html','event-contract.json'],'sample_per_arm_2_to_3':sample(.02,.03),'sample_per_arm_2_to_2_5':sample(.02,.025)},ensure_ascii=False))
