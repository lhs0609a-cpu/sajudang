"""Evidence inventory; never convert synthetic checks into human dropout rates."""
from pathlib import Path
import json,csv,html,hashlib
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/dropoff-detail-20261019'
OUT.mkdir(parents=True,exist_ok=True)
items=json.loads((ROOT/'output/dropoff-audit-20261019/issues.json').read_text(encoding='utf-8'))['items']
for row in items:
    row['status']='미수정·관찰 필요'
    row['verification']='기존 검사와 이번 로컬 재현: output/dropoff-audit-20261019/browser/findings.json'
    if row['id'] in ('D07','D10'):row['status']='수정·재검증'
    if row['id']=='D06':row['status']='복구 경로 추가·재검증'
    if row['id']=='D11':
        row['status']='운영 준비 상태 정상'
        row['evidence']='2026-10-19 12:23 KST 운영 /api/sales-status: HTTP 200, ready=true, reason=null. 실제 승인·취소·환불 성공을 뜻하지 않음.'
        row['verification']='production-sales-status.json'
    if row['id']=='D17':row['verification']='browser/cases.json exposure-geometry + ReadingExposure.tsx'
    if row['id'] in ('D19','D20'):row['status']='정상 종료/자료 한계'
    if row['id']=='D06':row['action']='재연결 버튼에 더해 기본 상품·가격으로 가는 별도 복구 경로 추가. 실패한 선택 결과를 완료된 것처럼 표시하지 않음.'
    if row['id']=='D17':row['evidence']+=' 이번 4개 폭의 첫풀이 관찰 요소는 높이 절반이 화면 안에 들어갈 수 있었음. 현재 표본에서 높이 때문에 노출이 불가능하다는 증거는 없음.'

def add(priority,stage,title,evidence,action,file,needle,kind='코드 확인·영향 미측정',status='미수정·관찰 필요'):
    lines=(ROOT/file).read_text(encoding='utf-8').splitlines()
    line=next((i for i,s in enumerate(lines,1) if needle in s),None)
    assert line,(file,needle)
    items.append(dict(id=f'D{len(items)+1:02}',priority=priority,stage=stage,kind=kind,title=title,evidence=evidence,action=action,source=f'{file}:{line}',status=status,verification='소스 코드; 화면 재현은 browser/cases.json 참조'))

add('P2','대문 → 시작','첫 화면의 설명·이미지·시작 버튼 위치', '320·390·768·1366px에서 대문과 버튼 좌표를 기록. 시작 버튼이 처음 보이는지는 화면 높이·글자 크기에 따라 달라짐. 문구의 설득력은 아직 사용자 검증 없음.', '유입별 시작 버튼 노출→클릭을 나누고 실제 방문자가 기대한 무료 범위와 비교.', 'apps/web/app/page.tsx','entry-welcome','화면 측정·콘텐츠 가설')
add('P2','고민 선택','누르면 바로 이동하는데 안내는 다음 버튼을 요구', '고민 카드 onClick은 즉시 a5b로 이동. 하단 안내는 “고민 하나를 고르면 시작 버튼이 켜져요”, “다음 버튼”이라고 설명.', '카드의 즉시 이동 동작과 안내를 일치시켜 선택 후 무엇이 일어나는지 알림.', 'apps/web/app/page.tsx','고민 하나를 고르면')
add('P2','세부 질문','모두 선택 사항인데 무응답 계속하기는 긴 질문 아래', '질문 5개 위의 계속 버튼은 답이 하나도 없으면 비활성. 무응답 이동 버튼은 SituationAsk 뒤에 별도로 배치.', '무응답 이동을 첫 질문 앞에도 제공하고 선택 여부와 읽기 자격을 혼동하지 않게 표시.', 'apps/web/app/page.tsx','추가 답변 없이 생년월일')
add('P1','세부 질문 → 새로고침','계속하기 전 답변 초안 유실', '선택은 SituationAsk의 useState에만 있고 제출해야 세션으로 옮김. 브라우저에서 답 1개 선택 후 새로고침하면 선택 0개로 복귀.', '고민·상담자별 초안을 저장하고 건너뛰기/초안 삭제를 명시적으로 처리.', 'apps/web/components/SituationAsk.tsx','const [pick,setPick]','브라우저 재현')
add('P2','세부 질문 불러오기','질문 오류 시 그 자리 재시도가 없음', '질문 실패에는 고민 다시 고르기와 답변 없이 계속하기가 있음. 현재 고민의 질문만 재요청하는 버튼은 없음.', '현재 고민을 유지한 재시도와 건너뛰기를 나란히 제공.', 'apps/web/app/page.tsx','topicError&&')
add('P2','생일 입력','음력 사용자는 외부 변환 후 돌아와야 함', '입력은 양력만 지원하며 양력 변환을 사용자에게 요구. 변환 도구는 이 화면에 없음. 계산 정책을 임의 변경하지 않음.', '지원 범위를 입력 전에 알리고 검증된 변환 절차를 별도 설계.', 'apps/web/app/page.tsx','음력 생일을 알고')
add('P2','생일 입력','출생 지역이 기본 서울·국내 일부 도시로 제한', 'CITY_GROUPS는 국내 18개 도시이며 서울이 기본값. 해외 출생/목록 밖 지역의 처리 방법이 입력 화면에 명확하지 않음.', '지원 지역과 보정 기준을 안내하고 미지원 지역을 임의 대체하지 않게 함.', 'apps/web/app/page.tsx','const CITY_GROUPS')
add('정상 제한','생일 입력','만 14세 미만은 진행 불가', '생일로 연령을 확인해 제출을 막고 이유를 표시함. 기술 실패와 구분해야 하는 서비스 이용 제한.', '제한 안내 도달을 별도 집계. 이탈 개선을 이유로 제한을 제거하지 않음.', 'apps/web/app/page.tsx','const minor =',status='정상 종료/자료 한계')
add('P2','시간 → 성향','선택 사항인 성향 화면을 모두 거침', '시간 입력과 시간 모름 모두 a4b로 이동. 성향은 선택 사항이지만 별도 화면에서 건너뛰기를 다시 눌러야 함.', '성향 비교 선택 여부를 시간 화면에서 정할 수 있게 하고 첫풀이까지 이동 수를 측정.', 'apps/web/app/page.tsx','시간을 모르겠습니다 · 내 성향')
add('P2','계산 → 풀이','계산 완료 후에도 풀이로 넘어가는 추가 클릭', 'a6은 명식 표와 설명을 보여준 뒤 “내 고민의 무료 해석 읽기”를 눌러야 a7로 이동.', '계산 결과를 확인하려는 독자와 즉시 해석을 읽으려는 독자를 구분해 경로 검토.', 'apps/web/app/page.tsx','내 고민의 무료 해석 읽기')
add('P1','브라우저 뒤로가기','입력 단계가 브라우저 방문 기록에 쌓이지 않음', 'go()는 router.replace를 사용. 화면 안 뒤로가기는 trail을 사용하지만 브라우저 Back은 이전 입력 단계가 아닌 이전 방문 URL로 이동 가능.', '브라우저 Back/Forward와 앱 단계 이동을 동일한 기록으로 관리하고 초안을 보존.', 'apps/web/app/page.tsx','router.replace("/?step=" + next','코드 확인·브라우저 재현')
add('P1','저장 차단 환경','세션 저장 오류가 클릭 후 이동을 중단', 'Zustand 기본 저장소 setItem 예외는 s.set() 이후 go() 실행을 중단할 수 있음. 저장소 접근을 예외 처리하고 현재 탭 상태를 계속 사용하도록 수정.', '차단 상태에서도 입력·이동을 검증. 새로고침 후 복원까지 보장하지 않음.', 'apps/web/lib/store.ts','storage: createJSONStorage','코드 수정·브라우저 검증',status='수정·재검증')
add('P1','무료 로딩','같은 답인데 렌더마다 요청 의존 객체가 바뀜', 'topicPick 객체를 매 렌더에 새로 생성하고 무료 요청 effect의 의존값으로 사용. 요청 중 다른 상태가 바뀌면 abort·재요청 가능. useMemo로 답이 바뀔 때만 새 객체를 생성하도록 수정.', '지연된 응답 중 관련 없는 렌더에서도 요청이 유지되는지 회귀 검사.', 'apps/web/app/pay/page.tsx','const topicPick = useMemo','코드 수정',status='수정·재검증')
add('P2','첫풀이 내용','제목 101종·첫풀이 4,429종으로 반복', '최신 합성 사주 1만 건의 제목 101종, 첫풀이 본문 4,429종. 반복 빈도는 측정했으나 사용자 공감도·정확도·이탈률은 아님.', '동일 문구 그룹의 근거와 실제 경험 차이를 사람이 검토하고 콘텐츠 실험 설계.', 'tools/simulate-reading-purchases.py','import','합성 내용 검사')
add('P2','무료 내용','무료 초기풀이 1,098종·선택풀이 1,825종', '1만 사주 검사 결과. 제목만 바꾸는 방식으로 개인화를 평가하지 말고 실제 판단 근거·행동 차이를 검토해야 함.', '고민·사주·선택 조건별 실질적 차이와 읽기 지속을 함께 확인.', 'tools/simulate-reading-purchases.py','import','합성 내용 검사')
add('P1','상품 전환','새 상품을 불러오는 동안 이전 상품의 예시 잔류', 'payPeek 요청 시작 시 오류만 지우고 peek를 비우지 않아 이전 응답이 남았음. 요청 시작에 setPeek(null)을 추가.', '상품 변경·응답 지연·실패에서 예전 상품 예시를 새 상품처럼 보이지 않게 검증.', 'apps/web/app/pay/page.tsx','setPeek(null);','코드 수정',status='수정·재검증')
add('P2','상품 미리보기','정상 응답이 빈 배열이어도 계속 로딩으로 표시', 'CheckoutReveal은 peek.length가 없으면 항상 불러오는 중이라고 표시했음. null(대기)·빈 배열(없음)·오류를 구분하도록 수정.', '빈 미리보기와 실패를 각각 안내하고 포함 항목 확인 경로를 유지.', 'apps/web/components/CheckoutReveal.tsx','previewError?', '코드 수정',status='수정·재검증')
add('P1','로그인·보관함','회원 API에 클라이언트 대기 제한 없음', 'memberCall은 AbortController/timeout 없이 fetch. 초기 로그인 확인·로그인·저장·목록 조회가 이 함수를 공유하며 응답이 끝나지 않으면 대기가 계속됨. 프록시에는 별도 50초 제한이 있지만 브라우저 연결 자체를 보장하지 않음.', '읽기 요청과 변경 요청을 나눠 대기 제한·상태 확인·안전한 재시도 설계.', 'apps/web/lib/member.ts','const response=await fetch')
add('P1','로그인·로그아웃','회원 상태 갱신에도 저장소 예외 처리 누락', 'acceptMember와 clearMember의 localStorage 접근이 직접 실행됨. 저장 제한 환경에서 서버 로그인 성공 후에도 UI 반영이 실패할 수 있음. 이번 세션 저장 수정과 별도 경로.', '계정 전환 시 이전 데이터 혼합을 막으면서 저장 제한에서도 인증 상태를 갱신하는 테스트 필요.', 'apps/web/lib/member.ts',"const previous=localStorage")
add('P2','로그인 → 보관함','인증 성공과 후속 저장 실패가 한 오류 처리로 묶임', 'submit은 acceptMember 이후 saveCurrentReading과 refresh까지 한 try/catch로 처리. 로그인은 됐지만 저장 실패가 발생하면 성공 단계가 불명확해질 수 있음.', '인증 성공·현재 풀이 저장·목록 불러오기 상태를 분리 안내.', 'apps/web/components/MemberLibrary.tsx','await saveCurrentReading();await refresh();')
add('P1','새로고침 → 복원','공통 사주 복원 실패가 조용히 무시됨', 'Shell의 getChart 실패 catch는 아무 UI를 표시하지 않음. 개별 페이지가 오류를 처리하는 곳도 있으나 features 의존 요소의 복원 실패 원인을 공통으로 알 수 없음.', '복원 실패를 화면별 정상 빈 상태와 구분하고 입력을 보존한 재시도 제공.', 'apps/web/components/Shell.tsx','못 찾으면 각 화면이')
add('P1','이탈 측정','drop_guess는 실제 사이트 종료 이벤트가 아님', 'useScreen effect 정리 시 발생하므로 정상 화면 전환도 포함. 이름만 보고 실제 이탈 수로 쓰면 과대 계산. Date.now 차이는 비활성 탭 시간도 포함.', '화면 체류·정상 전환·세션 마지막 관찰을 구분하고 활성 시간만 따로 기록.', 'apps/web/lib/track.ts','track("drop_guess"')
add('P1','이탈 측정','sendBeacon 전송 거절 시 대체 전송 없음', 'sendBeacon 반환값을 확인하지 않고 바로 return. 브라우저가 큐에 못 넣어 false를 반환해도 이미 비운 이벤트를 다시 보내지 않음.', 'false 반환 때 keepalive 전송으로 넘기고 중복 처리 규칙을 정함.', 'apps/web/lib/track.ts','navigator.sendBeacon(url')
add('P2','이탈 측정','읽기 버전 집계는 첫 입력 단계를 포함하지 않음', '전용 reading_open은 a7·d0이며 대문·고민·생일·시간은 일반 screen 이벤트. 최신 읽기 버전으로 입력 초반 미세 이탈을 한 표에서 보기 어려움.', '기존 screen 이벤트를 배포·방문 집단으로 연결하고 첫풀이까지의 분모를 보존.', 'services/api/reading_retention.py',"EVENTS=")
add('P2','이탈 측정','첫풀이 진입과 반환 독자 분류의 범위 차이', 'readingOpen은 호출 시 sd.reading-seen을 즉시 설정. 첫풀이와 무료에서 returning 의미가 다르고, a7은 공통 useScreen, 무료는 풍운도령 조건으로 집계.', '각 지표의 상담자·방문 기준을 일치시키고 같은 방문 안 단계 이동을 재방문으로 해석하지 않음.', 'apps/web/lib/track.ts',"export function readingOpen")
add('운영 확인','결제 → 승인 → 유료 열람','실제 결제·취소·환불·다른 기기 복구 미검증', '운영 준비 상태 GET만 확인했고 결제 주문 생성·실승인·취소·환불은 실행하지 않음. SDK 오류 처리·서버 승인 경로는 소스 검사로만 확인.', '별도 테스트 결제 환경에서 승인 지연·중복 콜백·권한 복원·환불을 end-to-end 검증.', 'apps/web/lib/toss.ts','export function loadToss','미검증 범위',status='정상 종료/자료 한계')

# Ensure findings remain locatable after the small fixes above.
for row in items:
    path=row['source'].rsplit(':',1)[0]
    assert (ROOT/path).is_file(),path
baseline=json.loads((ROOT/'output/dropoff-audit-20261019/browser/findings.json').read_text(encoding='utf-8'))
detail=json.loads((OUT/'browser/cases.json').read_text(encoding='utf-8'))
final=json.loads((OUT/'final-browser/cases.json').read_text(encoding='utf-8'))
fixes=json.loads((OUT/'fixes-browser/findings.json').read_text(encoding='utf-8'))
assert len(final['cases'])==53 and not final['errors']
assert len(final['topics'])==7 and all(t['status']==200 for t in final['topics'])
assert all(c['storage']['questionPreserved'] and not c['storage']['extraProductSelection'] and '기본 상품과 가격 확인하기' in c['failure']['text'] for c in fixes['checks'])
assert not fixes['faultChecks'][-1]['loadingMessageAlongsideFailure']
assert not any(c['overflow'] for c in final['cases'])
for r in items:
    if '재검증' in r['status']:r['verification']='final-browser/cases.json, fixes-browser/findings.json; test-dropoff-recovery.cjs, test-reading-notes.cjs, TypeScript 검사 통과. 상품 전환 잔류·요청 객체 안정화는 코드 검사 포함.'
(OUT/'verification.json').write_text(json.dumps({'browser_cases':53,'viewport_widths':[320,390,768,1366],'runtime_errors':0,'horizontal_overflow':False,'topic_apis':7,'intent_preserved_with_blocked_storage':[320,390,1366],'generic_price_recovery_available':[320,390,1366],'preview_error_no_longer_loading':True,'read_timeout_and_recovery':True,'typescript':'passed','unit_commands':['node tools/test-dropoff-recovery.cjs','node tools/test-reading-notes.cjs'],'production_deployed':False,'actual_payment_executed':False,'human_dropout_measured':False},ensure_ascii=False,indent=2),encoding='utf-8')
scope={'widths':[320,390,768,1366],'browser':'Windows Edge headless','real_dropout_rate':None,'synthetic_population':10000,'payment_executed':False,'production_events_checked':False,'production_sales_status_checked':True,'limitations':['로컬 최신 코드 검사이며 배포하지 않음','실제 사람의 동기·만족·이탈 원인은 운영 로그와 사용자 관찰이 필요','Safari/iOS·인앱 브라우저·실결제·스크린리더 미검증','기본 흐름은 합성 생일 한 개·시간 미상, 7개 고민 질문 API 검사; 모든 사주×캐릭터×결제 조합의 브라우저 검증 아님']}
(OUT/'issues.json').write_text(json.dumps({'scope':scope,'items':items},ensure_ascii=False,indent=2),encoding='utf-8')
with (OUT/'이탈지점.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(items[0]));w.writeheader();w.writerows(items)
esc=lambda x:html.escape(str(x))
cards=''.join(f'<article data-status="{esc(r["status"])}"><div class="tags">{esc(r["id"])} · {esc(r["priority"])} · {esc(r["stage"])} · {esc(r["status"])}</div><h2>{esc(r["title"])}</h2><p><b>확인 수준:</b> {esc(r["kind"])}</p><p><b>근거:</b> {esc(r["evidence"])}</p><p><b>해결·후속 검증:</b> {esc(r["action"])}</p><small>{esc(r["source"])}<br>{esc(r["verification"])}</small></article>' for r in items)
metrics=''.join(f'<tr><td>{c["width"]}px</td><td>{c["first"]["continueTop"]:,}px</td><td>{c["free"]["offerTop"]:,}px</td><td>{c["comparison"]["offerTop"]:,}px</td><td>{c["price"]["termsTop"]:,}px</td></tr>' for c in baseline['checks'])
counts=Counter(r['status'] for r in items)
document=f'''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>세밀한 이탈 지점 점검</title><style>body{{max-width:1080px;margin:40px auto;padding:0 20px;font:16px/1.7 system-ui;color:#22302d;background:#f5f5ef}}h1{{font-size:32px}}article,.intro{{background:white;border:1px solid #d6dfd8;border-radius:12px;padding:24px;margin:16px 0}}h2{{font-size:21px;margin:8px 0}}.tags,small{{color:#526a60}}small{{overflow-wrap:anywhere}}input{{width:95%;padding:14px;font:inherit}}table{{width:100%;border-collapse:collapse;font-size:14px}}td,th{{padding:9px;text-align:left;border-bottom:1px solid #ddd}}.table{{overflow-x:auto}}.sticky{{position:sticky;top:0;background:#f5f5ef;padding:12px 0}}a{{color:#17694d}}</style><main><h1>세밀한 이탈 지점 {len(items)}개 점검</h1><p>2026-10-19 · 진입 → 입력 → 첫풀이 → 무료 → 상품 → 결제 → 다시 읽기</p><section class="intro"><b>확인된 결함·화면 마찰·측정 사각지대·정상 종료를 구분했습니다.</b><p>실제 이탈률은 미측정입니다. 1만 명 시뮬레이션의 가정 이탈률로 각 문제의 피해 인원을 계산하지 않았습니다. 모든 사람의 이탈 원인을 전부 확인했다고 주장하지 않습니다.</p><p>수정 후 4개 화면 폭·53개 브라우저 검사 기록, 실행 오류 0건, 가로 넘침 0건. 7개 고민 질문 API 정상. 저장 차단 상태의 질문 전달과 오류 복구는 320·390·1366px에서 재검증했습니다. 운영 결제 준비 상태는 정상 응답이며 실제 결제 성공까지 검증한 것은 아닙니다.</p><p>{esc(dict(counts))}</p><p><a href="이탈지점.csv">전체 CSV</a> · <a href="issues.json">근거 JSON</a> · <a href="final-browser/cases.json">수정 후 브라우저 검사</a> · <a href="verification.json">검증 요약</a> · <a href="production-sales-status.json">운영 준비 상태</a></p></section><h2>버튼까지의 문서상 거리</h2><p>높이 800px 기준. 스크롤 거리이며 실제 이탈이나 읽기 시간은 아닙니다.</p><div class="table"><table><tr><th>화면 폭</th><th>첫풀이 다음</th><th>무료 심화 안내</th><th>사례 펼친 뒤 안내</th><th>결제 조건</th></tr>{metrics}</table></div><h2>확인 범위와 남은 범위</h2><ul>{''.join('<li>'+esc(s)+'</li>' for s in scope['limitations'])}</ul><div class="sticky"><label for="q">단계·문제·상태 검색</label><input id="q" type="search" placeholder="예: 저장, 입력, P1, 수정"><span id="count">{len(items)}개</span></div>{cards}<p>가장 먼저 볼 것: 입력/질문 유실 → 요청 실패 복구 → 상품 미리보기 일관성 → 버튼 도달 → 측정 사각지대. 무료로 충분한 독자·거절·휴식은 정상 종료로 남깁니다.</p></main><script>const all=[...document.querySelectorAll('article')];document.querySelector('#q').addEventListener('input',e=>{{let n=0;for(const a of all){{a.hidden=!a.textContent.toLowerCase().includes(e.target.value.toLowerCase());if(!a.hidden)n++}}document.querySelector('#count').textContent=n+'개'}});</script></html>'''
(OUT/'report.html').write_text(document,encoding='utf-8')
sources={r['source'].rsplit(':',1)[0] for r in items}
(OUT/'source-manifest.json').write_text(json.dumps({p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in sorted(sources)},indent=2),encoding='utf-8')
print(json.dumps({'findings':len(items),'statuses':dict(counts),'browser_cases':len(detail['cases'])},ensure_ascii=False))
