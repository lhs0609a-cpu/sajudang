"""Publish evidence and bounded findings; deliberately no synthetic quality score."""
import json,csv,re,html
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'output/full-audit-20261001'
def read(name):return json.loads((OUT/name).read_text(encoding='utf-8'))
def source(path,needle):
    lines=(ROOT/path).read_text(encoding='utf-8').splitlines()
    n=next((i for i,l in enumerate(lines,1) if needle in l),1)
    return {'file':path,'line':n,'excerpt':'\n'.join(lines[max(0,n-2):n+4])}
def issue(id,priority,title,pages,observed,cause,repair,acceptance,refs):
    return dict(id=id,priority=priority,title=title,pages=pages,observed=observed,cause=cause,repair=repair,acceptance=acceptance,sources=[source(*r) for r in refs],status='확인 · 미수정')

issues=[
issue('F01','P1','고민을 바꿔도 핵심 제목과 오늘 할 일이 그대로', ['/', '/report/[id]','/pay','/library/[id]'],
 '20명 × 4개 출생 조건 × 4개 응답 상태에서 돈·연애·관계·건강·방향 각 320건, 합계 1,600건의 원래 핵심 제목과 행동이 일 고민과 동일했다. 풍운도령 예: “시작할 자신보다, 어디까지 하면 끝인지가 먼저요.” / “새 제안을 고를 때 이번에 끝낼 범위와 다음으로 미룰 범위를 함께 정하시오.” 실제 운영 API의 연애·건강에서도 재현했다. 화면의 부가 문장과 예시는 일부 달라지므로 전체 본문이 같다는 뜻은 아니다.',
 'reading_insight의 제목은 상담자·분기별 CASES 또는 READINGS에서 고르고, 행동도 상담자별 specialist/ACTIONS에서 선택한다. 고민별로 바뀌는 것은 주로 예시다.',
 '고민·세부 질문·답변·명식 근거를 함께 사용해 결론, 질문, 행동을 생성한다. 상담자의 전문과 맞지 않으면 그 범위를 명시한다.',
 '140개 조합에서 고민별 실제 의사결정 질문에 제목·행동이 답하는지 검토한다. 단어만 바꾸거나 문장 해시가 다르다는 조건으로 통과시키지 않는다.',
 [('services/api/engine/reading_insight.py','def insight'),('services/api/engine/reading_context.py',"self.action=self.specialist")]),
issue('F02','P1','답하지 않은 생활 경험을 첫 인물 소개에서 단정', ['/'],
 '연애·건강의 무응답 사례에도 “값을 적어 넣을 견적서 앞에서 힘이 빠지오”, “그 단톡방이 도로 조용해지기까지 오래 걸리오”가 첫 마디에 나온다. 뒤에 “아닌 대목은 빼라”는 안내가 붙어도 실제 경험을 확인한 것은 아니다. 부동산 첫 마디만 별도 교체돼 있다.',
 'hook에서 고민에 상관없이 portrait를 앞에 삽입한다. 명식의 경향과 확인하지 않은 개인 경험이 섞인다.',
 '선택한 고민을 먼저 다루고, 성향은 조건부 예시·질문으로 제시한다. 확인한 사실, 사용자의 답, 추정은 구분한다.',
 '무응답 첫 화면에 확인하지 않은 직장·연락·가족 경험의 단정이 없는지 실제 문장을 검토한다.',
 [('services/api/routers/hook.py','port = portrait_mod.build')]),
issue('F03','P1','두 번째 답만 있으면 기록은 남지만 해석의 기준은 반영되지 않음', ['/','/report/[id]','/pay'],
 '유효한 두 번째 옵션 2,800건을 단독 입력과 첫 답을 추가한 입력으로 비교했다. 명시적으로 두 번째 답의 기준이 정의된 일 고민 240건에서 단독 답이 유지되는데도 그 기준이 반영되지 않았다. 예: “벌이가 느는 것” 단독은 관성, 첫 답을 함께 넣으면 재성. 관계·방향에서도 총 800건의 차이가 관찰됐지만 첫 답 자체가 기준을 바꿀 수 있어 이를 같은 결함 건수로 세지 않았다. 합성 API 입력 비교이며 모든 경우가 현재 UI에서 도달 가능하다는 뜻은 아니다.',
 'topic.focus_group은 choice가 없으면 choice2를 읽기도 전에 반환한다. 부동산만 별도 보정돼 있다. 저장 클라이언트도 첫 답이 없으면 topic 전체를 생략한다.',
 '각 답을 독립적으로 정규화하고 유효한 답은 일부만 있어도 동일하게 반영한다. 미응답은 기본 선택으로 간주하지 않는다.',
 'choice2 단독과 같은 choice2를 포함한 입력에서 그 답이 가리키는 기준이 일관되게 반영되는지 검증한다.',
 [('services/api/engine/topic.py','def focus_group'),('apps/web/lib/member.ts','const topic=s.topicPick')]),
issue('F04','P1','분석지·공유가 현재 풀이를 요약하지 않고 예전 단정 문구를 새로 생성', ['/summary','/s/[token]'],
 '부동산 무료 핵심은 비용과 조건을 다루지만 분석지에는 “불 0.2밖에 없소. 밀고 갈 불기운이 모자라오 — 끝까지 해낼 힘이 없다는 말이오.”가 나온다. three_lines는 concern을 인자로 받으면서 사용하지 않는다. 운영 API의 분석지에서도 확인했고, 정상 공유 화면은 격리 데이터로 열었다.',
 'summary는 ReadingContext와 현재 답변 대신 구형 RESULT/FLOW/NAME2 뱅크로 핵심 세 줄을 만든다. 공유는 그 결과를 복사한다.',
 '분석지와 공유를 현재 읽기 결과의 명시적 요약으로 연결한다. 능력·성격의 단정을 조건과 확인 질문으로 고친다.',
 '무료 핵심 → 분석지 → 공유의 핵심 결론·입력 범위가 일치하고, 별도의 구형 결론이 끼어들지 않아야 한다.',
 [('services/api/engine/summary.py','def three_lines'),('services/api/engine/summary.py','def share_payload')]),
issue('F05','P2','일진의 질문·행동이 고민과 무관한 공통 역할 문구', ['/daily'],
 '같은 날짜·명식에서 일·돈·연애·관계·건강·방향·부동산 모두 “도움과 정보를 얻은 뒤 실제로 써 볼 기회가 있소?” / “도움받을 내용과 그것을 적용할 일을 연결해 보시오.”가 나온다. 설명의 일부는 고민에 따라 달라지지만 마지막 질문과 행동은 동일하다.',
 'daily가 표시하는 reader_lines는 period_row에서 가져오며 question/action은 당일 역할의 ROLE_QUESTION만 사용한다.',
 '날짜 계산과 고민별 해석을 구분하고, 오늘 질문·행동도 선택한 고민의 구체적 조건으로 연결한다.',
 '일진 계산값을 유지하면서 7개 고민 각각에 맞는 오늘 확인 사항을 검토한다.',
 [('services/api/engine/fortune_reading.py','def period_row'),('services/api/engine/daily.py','reader_lines=')]),
issue('F06','P2','시간 미상인데도 여덟 글자로 표시', ['/daily','/summary'],
 '시간 미상 시험 계정의 일진 제목은 “내 여덟 글자와 오늘 두 글자는”, 본문도 “그대 여덟 글자”다. 분석지는 세 기둥을 표시하면서 절 제목을 “여덟 글자”로 쓴다. 실제 계산의 시주 제외 오류가 아니라 표시 범위의 불일치다.',
 '페이지의 고정 문구와 summary 절 제목이 hour_known을 반영하지 않는다.',
 '명식의 실제 기둥 수에 따라 여섯/여덟 글자를 표시하거나 “출생 글자”로 통일한다.',
 '시간 미상 상태의 모든 화면·접힌 근거·공유·출력에서 시주를 포함했다고 오해할 문구가 없어야 한다.',
 [('apps/web/app/daily/page.tsx','내 여덟 글자'),('services/api/engine/summary.py','"pillars", "여덟 글자"')]),
issue('F07','P1','대운 탭이 개선된 본문을 우회하고 구형 HTML 표시', ['/report/[id]'],
 '같은 부동산 읽기의 c3 탭에서 “그 칸이 사는 자리가 크게 오가는 때요”, “부동산을 물으셨으니 그 자리가 켜지는 칸만 짚겠소 — 4살 · 14살요”를 표시한다. 실제 사건의 기록이 아니라고 안내하면서 주거 이동 시기를 암시하는 문장이 남는다.',
 '일반 본문은 reader_html을 우선하지만 대운 탭은 daeunCut.html을 직접 표시한다. 일부 유료 공통 장도 여전히 일반 업무 중심 문구를 사용하므로 앞선 부동산 수정은 전체 화면 수정이 아니었다.',
 '현재 표시용 본문 경로를 통일하고, 시기별 계산과 실제 부동산 사건의 추정을 구분한다.',
 'c2/c3/보관함에서 같은 대운 내용이 일관되며 구형 html로 되돌아가지 않는지 확인한다.',
 [('apps/web/app/report/[id]/page.tsx','__html: daeunCut.html')]),
issue('F08','P1','고민 적합성·개인화 점수가 실제 의미 적합성을 측정하지 않음', ['/admin'],
 '기존 1만 건 도구의 조합 범위는 프로필 전문 고민 28개뿐이며 제공 중인 140개 중 112개가 빠진다. 구체성은 예시 속 사물 단어 존재, 유료 예고는 질문·산출물·본문의 존재를 확인한다. 이번 관련 테스트 529개도 모두 통과했지만 F01~F07이 재현됐다.',
 'test_reading_scenarios/test_reading_context 통과율을 “고민 적합성”, test_editorial_fit 등을 “개인화”로 매핑한다. 구조 검사와 의미 검토가 한 점수로 읽힌다. 편집 검사는 대부분 work를 사용하며 접힌 details/table 내용도 1만 건 텍스트 검사에서 제외한다.',
 '구조 통과율과 의미 검토 결과를 분리한다. 의미 적합성은 미측정으로 표시하고, 실제 140개 조합·응답 상태·표시 경로의 결함을 출시 기준으로 연결한다.',
 '현재 재현 사례를 넣으면 의미 검토가 미측정 또는 실패로 남아야 한다. 사물 한 단어 추가나 문장 길이 축소로 해결되지 않아야 한다.',
 [('tools/audit-experience-10000.py',"concerns=PROFILES[lid]"),('tools/audit-editorial-fit.py',"'work'"),('seed/quality95-rubric.json','고민 적합성')]),
issue('F09','P1','배포 내용이 바뀌어도 이전 품질 점수를 유지', ['/admin'],
 '발행 근거는 2026-10-01 01:39 UTC의 이전 배포 ID(dpl_7QtTV1StThrnhMpBijuceJq6kTiM)를 기록한다. 이후 웹·부동산 API가 배포됐지만 점수 로더는 현재 배포와의 일치를 검사하지 않는다.',
 'quality_dashboard.dashboard는 rubric SHA만 확인한다. 현재 소스/엔진/배포 버전과 검사 산출물의 연결이 강제되지 않는다. 새로고침은 재검사가 아니라 같은 근거의 재계산이다.',
 'API·웹 소스 지문, 배포 ID, 검사 범위·날짜를 묶어 발행하고 불일치하면 오래된 근거로 표시한다.',
 '해석 코드 한 줄이나 배포 버전이 바뀌면 이전 점수가 현재 버전의 통과 증거로 표시되지 않아야 한다.',
 [('services/api/quality_dashboard.py','def dashboard'),('seed/quality95-evidence.json','"revision"')]),
issue('F10','P2','릴레이 제한을 하루 기준으로 설명하지만 서버는 세션 만료 기준', ['/relay'],
 '화면은 “오늘은 2명”, “하루에 다 듣는 자리가 아니오”라고 설명한다. 서버는 session_id 카운터와 SESSION_TTL=6*3600을 사용한다. 날짜가 바뀌는 기준과 일치하지 않는다.',
 '세션 단위 제한과 하루 단위 안내가 섞여 있다.',
 '기존 세션당 2명 제한을 유지하면서 안내를 같은 기준으로 고친다. 정책을 바꾸려면 별도 요구와 검증이 필요하다.',
 'UI·서버·정책 문구에서 같은 제한 단위와 초기화 조건을 설명해야 한다.',
 [('apps/web/app/relay/page.tsx','오늘은 <b>2명'),('services/api/routers/relay.py','SESSION_TTL')]),
issue('F11','P2','관제탑이 실제 보관함 호출을 미연결로 오진', ['/admin/tower'],
 '관제탑은 GET /v1/account/me·library·reading 등을 “열어 뒀는데 화면이 안 부르오”로 표시한다. 동일한 브라우저 검사에서는 로그인 상태 확인·보관함·48개 저장 풀이 절이 실제 API 200 응답으로 표시됐다.',
 '정적 호출 스캐너는 문자열 안의 /v1/ 경로를 찾는다. memberCall의 /api/backend/v1/account 접두사와 /me 등 상대 경로 조합을 해석하지 못한다.',
 '공통 클라이언트의 접두사·상대 경로를 분석하거나 실제 계약 목록을 사용한다. 미검출은 미연결로 단정하지 않는다.',
 'memberCall로 요청되는 경로와 실제 네트워크 기록이 관제탑 결과와 일치해야 한다.',
 [('tools/shipos_scan.py','def _client_calls'),('apps/web/lib/member.ts',"const BASE='/api/backend/v1/account'")]),
]

summary=read('content-summary.json');browser=read('browser/results.json');content=read('content-browser/results.json');admin=read('admin-recheck/results.json')
page_notes={
 '/':'첫 읽기·입력 9개 경로. F01·F02·F03', '/admin':'운영 비로그인 화면 + 격리 관리자 현황판. F08·F09', '/admin/tower':'운영 비로그인 화면 + 격리 관제탑. F11',
 '/daily':'운영 화면 + 실제 운영 4개 고민 API + 격리 본문. F05·F06', '/fortune':'운영 상품 진열 화면. 실제 구매는 실행하지 않음', '/fortune/result':'운영 미구매 상태 + 격리 유료 7종, 두 화면 크기에서 모두 본문 생성',
 '/legal':'운영 기본 탭 + 약관·개인정보·환불 3개 탭을 두 화면 크기로 확인. 법률 적법성 판단은 범위 밖', '/library/[id]':'운영 비로그인/없는 ID 상태 + 격리 정상 저장 풀이 48개 절. F01의 생성 결과 전파', '/lobby':'운영 4개 탭, 고민 유지 함수 검토',
 '/me':'운영 비로그인·로그인/가입 모드 + 격리 정상 회원 보관함·구매내역', '/pay':'운영 d0/d1/d2 요청, d2는 d1로 전환. 결제 실행은 제외. 무료 풀이 F01·F03', '/relay':'운영 추천 화면·서버 제한 검토. F10',
 '/report/[id]':'운영 6개 탭 + 격리 유료 본문·대운. F01·F03·F07', '/s/[token]':'운영 없는 토큰 + 격리 정상 공유. F04', '/summary':'운영 화면/API + 격리 본문. F04·F06'}
pages=[]
for file in summary['pages']:
    route='/'+file.replace('apps/web/app/','').removesuffix('/page.tsx') if file!='apps/web/app/page.tsx' else '/'
    pages.append({'route':route,'source':file,'coverage':page_notes[route],'status':'검사 범위 기록 — 무결함 보증 아님'})
metrics={'page_files':len(pages),'production_route_states':37,'production_viewports':[320,390,1366],'production_observations':len(browser['results'])*2,'production_js_errors':len(browser['errors']),
 'supported_lens_concern_pairs':summary['lens_concern_pairs'],'generated_contexts':summary['completed'],'reports_generated':summary['completed']*2,'hook_responses':summary['completed'],
 'partial_answer_comparisons':summary['partial_answer_cases'],'partial_focus_differences':summary['partial_primary_changes_when_first_added'],'confirmed_explicit_second_answer_focus_ignored':240,'regression_passed':529,'findings':len(issues),'by_priority':dict(Counter(i['priority'] for i in issues)),
 'synthetic_browser_rows':len(content['rows']),'synthetic_initial_transport_errors':content['errors'],'admin_recheck_rows':len(admin['rows']),'actual_charge':False}
limits=['모든 페이지 파일과 지원되는 상담자·고민 조합을 포함했지만 모든 생년월일·답변 순열·네트워크 장애·브라우저 종류를 전수 검사한 것은 아니다.',
 '정상 회원·유료·공유 화면은 운영 웹 코드에 격리된 로컬 API를 연결했다. 운영 계정·PG·쿠키 전달 전체의 종단간 검증은 아니다.',
 '격리 화면 첫 실행에서 전송 오류 1건을 기록했다. 관리자 재검사에서 본문과 화면 캡처는 성공했다. 앞선 관리자 캡처 시간 초과 2건도 별도 원본에 남겼다. 이를 운영 장애 건수로 세지 않았다.',
 '문장 동일성 1,600건은 검사한 결론/행동의 관찰값이다. 동일한 문장은 언제나 틀렸다는 뜻이 아니며 모든 항목을 1,600개의 독립 결함으로 세지 않았다.',
 '건강·부동산 등의 조언 내용에 대한 전문 의료·법률·금융 검토, 이용약관의 법률 적법성 판단, 실제 환불·결제·구독 갱신은 수행하지 않았다.',
 '이번 작업은 조사 도구와 보고서 작성이다. 제품 코드 수정이나 신규 배포는 하지 않았으며, 확인된 제품 결함은 미해결이다.']
result={'date':'2026-10-01','metrics':metrics,'findings':issues,'pages':pages,'limits':limits,'decision':'현재 품질 점수만으로 내용 적합성 통과를 선언할 수 없음'}
(OUT/'audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
for name,rows,fields in [('findings',issues,['id','priority','title','status','observed','cause','repair','acceptance']),('page-coverage',pages,['route','source','coverage','status'])]:
    with (OUT/f'{name}.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(rows)
esc=lambda x:html.escape(str(x))
cards=''
for i in issues:
    refs=''.join(f'<li><code>{esc(s["file"])}:{s["line"]}</code><pre>{esc(s["excerpt"])}</pre></li>' for s in i['sources'])
    cards+=f'<article id="{i["id"]}"><p class="tag">{i["id"]} · {i["priority"]} · 미수정</p><h2>{esc(i["title"])}</h2><p class="muted">{esc(" · ".join(i["pages"]))}</p><p>{esc(i["observed"])}</p><dl><dt>원인</dt><dd>{esc(i["cause"])}</dd><dt>수정 방향</dt><dd>{esc(i["repair"])}</dd><dt>재검사 기준</dt><dd>{esc(i["acceptance"])}</dd></dl><details><summary>코드 근거</summary><ul>{refs}</ul></details></article>'
table=''.join(f'<tr><td><code>{esc(p["route"])}</code></td><td>{esc(p["coverage"])}</td></tr>' for p in pages)
links=[('findings.csv','결함 목록 CSV'),('page-coverage.csv','15개 페이지 범위 CSV'),('audit.json','조사 결과 JSON'),('content-summary.json','2,240개 생성 범위·소스 지문'),('content-rows.json','결론·행동 비교 원문'),('partial-answers.json','부분 응답 2,800건 비교'),('production-content.json','운영 API 재현 결과'),('representative-readings.json','7개 고민 대표 전체 본문'),('browser/results.json','운영 37개 경로 DOM 검사'),('content-browser/results.json','정상 회원·공유·유료 화면 본문'),('admin-recheck/results.json','관리자 재검사'),('regression.txt','529개 회귀 테스트 결과'),('generated-evidence.jsonl.gz','전체 생성 응답 압축 원본 (약 119 MB)')]
link_html=''.join(f'<li><a href="{u}">{esc(t)}</a></li>' for u,t in links)
doc=f'''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>성신당 전체 페이지·풀이 전수조사 · 2026-10-01</title><style>
body{{margin:0;background:#f3f4f1;color:#18231e;font:16px/1.75 system-ui,sans-serif}}main{{max-width:1080px;margin:auto;padding:34px 22px}}header,article,section{{background:white;padding:26px;margin:0 0 20px;border:1px solid #d8ded9;border-radius:12px}}header{{background:#162e26;color:white}}h1{{font-size:32px;line-height:1.4}}h2{{font-size:23px;line-height:1.5}}.tag{{font-weight:750;color:#aa352a}}header .tag{{color:#c7dfbc}}.muted{{color:#68736b}}.metrics{{display:flex;gap:12px;flex-wrap:wrap}}.metrics div{{padding:13px;background:#eef3ed;border-radius:8px;min-width:150px}}.metrics b{{display:block;font-size:27px}}dt{{font-weight:750;margin-top:12px}}dd{{margin:3px 0}}table{{width:100%;border-collapse:collapse}}td,th{{border-bottom:1px solid #dbe1db;padding:12px;text-align:left;vertical-align:top}}pre{{white-space:pre-wrap;overflow-wrap:anywhere;background:#f1f3ef;padding:14px;font-size:13px}}code{{overflow-wrap:anywhere}}a{{color:#235944}}header a{{color:#d5e8cc}}summary{{cursor:pointer;font-weight:650}}li{{margin:8px 0}}@media print{{article,section{{break-inside:avoid}}}}
</style><main><header><p class="tag">2026-10-01 · 재현 근거를 남긴 조사 · 제품 결함 미수정</p><h1>높은 점수는 실제 고민에 맞는 답변을 보장하지 못했습니다.</h1><p>기존 1만 건 검사는 지원 조합 140개 중 28개만 검사했고, 구조 검사 통과율을 고민 적합성·개인화 점수로 표시했습니다. 관련 테스트 529개가 통과한 상태에서도 내용 결함을 재현했습니다.</p><p>이번 조사: 확인된 원인별 결함 <b>11건</b> · P1 7건 / P2 4건. 숫자를 새 품질 점수로 환산하지 않았습니다.</p></header>
<section><h2>검사한 범위</h2><div class="metrics"><div><b>15개</b>전체 페이지 파일</div><div><b>37 × 3</b>운영 경로·화면 크기</div><div><b>140개</b>상담자·고민 조합</div><div><b>2,240건</b>명식·응답 조합</div><div><b>2,800건</b>부분 답변 비교</div><div><b>7종</b>유료 상품 정상 화면</div></div><p>20명 × 7개 고민 × 출생 조건 4개 × 응답 상태 4개. 각 사례에서 실제 hook 처리와 무료/전체 보고서를 생성해 총 hook 2,240개와 보고서 4,480개를 보관했습니다. 생성 오류는 0건입니다.</p><p>운영 37개 경로를 320·390·1366px에서 상단/중간으로 검사했습니다. 실행 오류·가로 넘침·고정 요소의 본문 가림·깨진 이미지가 관찰되지 않았고, 관찰된 조작 요소는 기존 기하 검사 조건을 통과했습니다. 이는 문장의 품질이나 모든 조작의 성공을 뜻하지 않습니다.</p><p>추가로 정상 회원 보관함·공유·유료 본문을 운영 프런트엔드와 격리 API로 열었습니다. 유료 7종은 두 화면 크기에서 결과가 나왔습니다. 실제 결제는 하지 않았습니다.</p></section>
<section><h2>왜 기존 점수가 높았나</h2><ol><li><b>범위 누락:</b> 전문 고민 28개 조합만 표본에 포함했고, 나머지 112개 지원 조합이 빠졌습니다.</li><li><b>검사 기준 불일치:</b> 예시의 사물 단어, 근거 필드 존재, 글 길이를 검사했지만 제목·행동이 선택한 고민에 답하는지는 확인하지 않았습니다.</li><li><b>표시 경로 누락:</b> 무료 읽기, 대운 탭, 분석지, 공유가 서로 다른 본문 경로를 사용합니다. 접힌 내용과 정상 유료·공유 상태도 충분히 검사하지 않았습니다.</li><li><b>점수의 유효 버전 불명확:</b> 이전 배포의 근거로 현재 점수가 계산됩니다. 새로고침만으로 검사가 다시 실행되지 않습니다.</li></ol></section>
{cards}<section><h2>페이지별 범위</h2><p>문제가 명시되지 않은 페이지도 무결함 판정을 내린 것은 아닙니다. 아래는 실제 확인한 범위입니다.</p><table><thead><tr><th>페이지</th><th>확인 범위 및 연결 결함</th></tr></thead><tbody>{table}</tbody></table></section>
<section><h2>수정 순서</h2><ol><li>현재 점수와 내용 적합성 판단을 분리하고 이전 배포 점수에는 유효 범위를 표시합니다.</li><li>고민·답변·근거로 결론과 행동을 만드는 공통 규칙을 정리합니다. 부동산만의 예외 수정으로 끝내지 않습니다.</li><li>첫 읽기·무료·유료·대운·분석지·공유·보관함의 표시 본문을 연결합니다.</li><li>이번 재현 사례를 회귀 검사에 넣고, 실제 문장의 의미 검토를 통과한 뒤 배포합니다.</li></ol></section>
<section><h2>한계와 현재 상태</h2><ul>{''.join('<li>'+esc(x)+'</li>' for x in limits)}</ul></section><section><h2>검사 원본</h2><ul>{link_html}</ul></section></main></html>'''
(OUT/'report.html').write_text(doc,encoding='utf-8')
print(json.dumps(metrics,ensure_ascii=False))
