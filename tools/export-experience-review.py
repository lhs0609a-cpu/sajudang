"""Export reproducible QA evidence and an explicitly unscored human review kit."""
import csv
import html
import json
import re
import random
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'output/experience-10000'
DRAFT='--draft' in sys.argv
PARTIAL='--partial' in sys.argv
NAMES=dict(re.findall(r'id:\s*"([a-z]+)".*?name:\s*"([^"]+)"',(ROOT/'apps/web/lib/lenses.ts').read_text(encoding='utf-8'),re.S))
UI_NAMES={'named':'조작 이름 있음','reachable':'중앙 클릭 가능','minimum':'최소 24px','comfortable':'편안한 44px','no_cover':'공통 메뉴의 본문 가림 없음','no_overflow':'가로 넘침 없음','images':'깨진 이미지 없음'}
def read(path):
    return json.loads((OUT / path).read_text(encoding='utf-8'))
def esc(x):
    return html.escape(str(x))
def table(headers, rows):
    return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+esc(x)+'</th>' for x in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+esc(x)+'</td>' for x in r)+'</tr>' for r in rows)+'</tbody></table></div>'
def write_csv(name, headers, rows):
    with (OUT / name).open('w', encoding='utf-8-sig', newline='') as f:
        w=csv.writer(f);w.writerow(headers);w.writerows(rows)

before, after = read('before/audit.json'), read('final/audit.json')
assert before['population_sha256']==after['population_sha256']
assert before['rubric_sha256']==after['rubric_sha256']
labels=['생성 성공','독립 달력 비교','모르는 시간 처리','고른 답 출처','설명 구성 요소','짧은 문장','짧은 문단','리포트 내부 비반복','지정 어려운 말 회피','구체적인 첫 장면','무료 범위 준수','미리보기와 본문 연결','안전 대체로 소실 없음']
score_rows=[]
for label,(key,value) in zip(labels,after['scores'].items()):
    score_rows.append([label,before['scores'][key]['score'],value['score'],95,f"{value['passed']:,} / {value['checked']:,}",value['rule']])
write_csv('structural-scores.csv',['항목','이전','개선','목표','통과/검사','계산식'],score_rows)

groups=defaultdict(list)
final_rows=read('final/rows.json')
individual_pass=sum(100*r['unique_sentences']/max(1,r['sentences'])>=95 for r in final_rows)
for row in final_rows:
    groups[row['lens']].append(row)
char_rows=[]
for lens,rows in groups.items():
    rates=sorted(100*r['unique_sentences']/max(1,r['sentences']) for r in rows)
    char_rows.append([NAMES.get(lens,lens),len(rows),len({r['normalized_hash'] for r in rows}),round(sum(rates)/len(rates),2),round(sum(rates[:50])/50,2),round(rates[0],2),len({r['headline'] for r in rows})])
write_csv('character-scores.csv',['캐릭터','명식수','고유본문','비반복 평균','하위10% 평균','최저','첫 결론 종류'],char_rows)
gates={'structural_rules_95':all(v['score']>=95 for v in after['scores'].values()),'all_character_mean_repetition_95':all(r[3]>=95 for r in char_rows),'individual_repetition_95':{'passed':individual_pass,'checked':len(final_rows)},'character_bottom_decile_below_95':[r[0] for r in char_rows if r[4]<95],'human_quality':None,'real_life_accuracy':None,'conversion':None,'overall_claim':'자동 검사만으로 종합 품질·적중률 95점 달성을 선언할 수 없음'}
(OUT/'quality-gates.json').write_text(json.dumps(gates,ensure_ascii=False,indent=2),encoding='utf-8')

page_rows=[]; ui_totals={}; coverage={}; observed_routes={}; ui_data={}
for side in ['before','after']:
    data=read('pages-'+side+'/results.json')
    assert data['complete'] or DRAFT or PARTIAL, side+' page audit is incomplete'
    extra=read('pages-extra-'+side+'/results.json')
    assert extra['complete'] or DRAFT or PARTIAL, side+' supplemental audit is incomplete'
    data['results']+=extra['results']
    ui_data[side]=data['results']
    coverage[side]={'observed_states':len(data['results']),'planned_states':70,'complete':bool(data['complete'] and extra['complete'])}
    observed_routes[side]={(r['route'],r['width']) for r in data['results']}
    totals=defaultdict(list)
    for r in data['results']:
        snapshots=[r['top'],r['middle']]
        controls=[c for s in snapshots for c in s['controls']]
        scores=[]
        for field in ['named','reachable','minimum','comfortable']:
            vals=[c[field] for c in controls];totals[field]+=vals
            scores.append(round(100*sum(vals)/len(vals),2) if vals else '미측정')
        for field,vals in [('no_cover',[not s['covered_text'] for s in snapshots]),('no_overflow',[not s['overflow'] for s in snapshots]),('images',[not s['broken_images'] for s in snapshots])]:
            totals[field]+=vals;scores.append(round(100*sum(vals)/len(vals),2))
        page_rows.append([side,r['route'],r['width'],r['expected'],r.get('actual','화면 식별자 없음'),*scores])
    ui_totals[side]={k:round(100*sum(v)/len(v),2) for k,v in totals.items()}
paired=observed_routes['before'] & observed_routes['after']
for side in ['before','after']:
    totals=defaultdict(list)
    for r in ui_data[side]:
        if (r['route'],r['width']) not in paired:continue
        for position in ['top','middle']:
            view=r[position]
            for field in ['named','reachable','minimum','comfortable']:
                totals[field]+=[c[field] for c in view['controls']]
            totals['no_cover'].append(not view['covered_text'])
            totals['no_overflow'].append(not view['overflow'])
            totals['images'].append(not view['broken_images'])
    ui_totals[side]={k:round(100*sum(v)/len(v),2) for k,v in totals.items()}
missing=observed_routes['before']-observed_routes['after']
for route,width in sorted(missing):
    page_rows.append(['after',route,width,'검사 예정','미검증',*(['미검증']*7)])
gates['ui_coverage']=coverage
gates['invalidated_metrics']={'no_cover':'Old Range-based text overlap could include closed details; excluded from scores until rerun with corrected visibility filtering.'}
gates['unverified_ui_states']=[{'route':r,'width':w} for r,w in sorted(missing)]
gates['ui_measured_geometry_95']=not missing and coverage['after']['complete'] and all(value>=95 for key,value in ui_totals['after'].items() if key!='no_cover')
gates['all_ui_quality_95_claim_allowed']=False
gates['inspection_server_restart']='automatic approval review rejected build/start command: blocked by policy' if PARTIAL else 'completed'
(OUT/'quality-gates.json').write_text(json.dumps(gates,ensure_ascii=False,indent=2),encoding='utf-8')
page_headers=['버전','요청 경로','너비','요청 화면','실제 화면','이름','중앙 클릭','24px','44px','본문 안 가림','가로 넘침 없음','이미지 정상']
invalid_column=page_headers.index('본문 안 가림')
page_headers.pop(invalid_column)
for row in page_rows:row.pop(invalid_column)
for side in ui_totals:ui_totals[side].pop('no_cover',None)
write_csv('page-scores.csv',page_headers,page_rows)

# Risk points are anchored in code/observed states, not invented participant exits.
# Priority = severity(1..5) × exposure(1..5); it is NOT a measured dropout rate.
issues=[
['공통','고정 계정·음악 메뉴가 뒤로 버튼을 덮음',5,5,'기하 검사에서 중앙 클릭 실패','개선','고정 위치 제거, 헤더가 공간을 차지','조작 가능한 대상 95% 이상'],
['공통','하단 다른 풀이 버튼이 읽는 글을 덮을 가능성',4,5,'고정 배치 코드 확인; 본문 가림 수치는 측정 오류로 철회','개선·재검증 필요','다른 풀이 메뉴를 본문 뒤로 이동','실제 펼친 본문 가림 없는 관측 95% 이상'],
['공통','음악 버튼이 두 곳이라 같은 기능인지 혼동',2,5,'전역 메뉴와 Shell 중복 렌더링','개선','전역 메뉴 하나로 통합','각 화면 음악 조작 하나'],
['무료 결과','처음부터 긴 글을 펼쳐 핵심을 찾기 어려움',5,5,'기존 전체 풀이 중앙값 20,922자','개선','질문→예시→오늘 행동 우선, 세부는 제목별 펼치기','사람이 30초 안에 핵심 질문을 찾아 설명'],
['전체 풀이','같은 문장을 여러 장에서 다시 읽음',4,5,'비반복 문장 75.12%','개선','완전히 같은 문단만 다시 읽기 안에 보존','전체 및 캐릭터 하위 집단 별도 공개'],
['전체 풀이','요약에서 가격까지 어디를 눌러야 할지 모름',5,5,'이전 단계 표시는 이동 버튼이 아님','개선','실제 목적지로 이동하는 네 버튼','과업 첫 클릭 성공 95% 목표; 사람 검사 필요'],
['설명','근거가 본문보다 먼저 길게 나와 읽기를 방해',3,5,'풀이 근거와 전문 설명이 전면 노출','개선','왜 이 질문인가를 펼쳐보기로 분리','핵심을 읽고 원할 때 근거를 찾음'],
['20명','추상적인 힘·미래 설명이 내 상황으로 안 느껴짐',5,5,'구체적 첫 장면 검사 87.3%','개선','회의·견적서·연락·예약 등 조건부 비교 장면','구체성 구조 검사 95%; 적합성은 사람 평가'],
['20명','같은 캐릭터라도 첫 결론이 반복될 수 있음',4,5,'명식 1만 종류라도 첫 결론 가짓수는 제한적','잔여 검증','캐릭터별 첫 결론 종류와 고유 전체 본문 수 공개','조합 다양성과 의미 있는 차이를 별도로 평가'],
['설명','짧다고 쉬운 말은 아님',4,5,'문장 길이는 이해도 대리 지표','검증 설계','핵심을 자기 말로 다시 설명하는 평가','이해 평가 95점 목표; 현재 미측정'],
['설명','자기 경험과 다른데도 성격 단정으로 느낄 수 있음',5,5,'기존 서사 일부는 단정형 문장을 포함','잔여 검증','예시와 경험 비교 안내; 본문 단정형 블라인드 편집 검수','틀린 사례를 강제로 맞게 해석하지 않음'],
['입력·공유','모르는 출생시간을 임의로 입력하거나 8글자라 단정함',5,3,'1,932개 시간 미상 표본','개선·검증','세 기둥만 계산; 공유 화면의 8글자 단정 제거','1,932 / 1,932; 시주 없는 상태 보존'],
['계산','절입 직전 사람의 월주가 다르게 나올 수 있음',5,1,'1958-08-08 경계 표본 1건','검증','정밀 절입과 근사 계산의 74초 차이 원인 확인','정밀 정책 보존; 경계 1분 전후 회귀 검사'],
['피드백','이전 문장의 공감 답을 새 문장에 붙임',5,4,'은행 문장 식별자와 실제 표시 문장 차이','개선','실제 표시문 SHA256을 식별자에 포함; 같은 문장 집합만 답 복원','내용 바뀌면 새 응답 집단'],
['피드백','공감률을 예언 적중률로 오해함',5,3,'공감 버튼은 주관적 자기 보고','유지·검증','공감/실제 일치/예측 검증을 구분','검증 없는 적중률 숫자 표시 금지'],
['입력','긴 추가 질문을 필수로 느껴 무료 풀이 전에 나감',4,5,'운영 v6와 현재 작업본의 입력 흐름 차이','기존 작업 포함','현재 작업본 선택 질문 건너뛰기; 이번 변경 성과로 귀속하지 않음','새/재방문 입력 완료율 실제 계측 필요'],
['가격','돈을 내면 무엇이 달라지는지 모름',5,4,'제목·범위·분량·미리보기와 실제 잠금 본문 검사','유지·검증','추가 질문과 가격으로 직접 이동','가격 직전 추가 제공 3가지를 설명할 수 있음'],
['가격','호기심을 위해 답을 일부러 안 주는 느낌',4,4,'무료 답과 유료 항목 분리','설계·유지','무료에서 원인과 행동 제공, 유료는 추가 질문 범위 공개','무료 독립 효용과 유료 차이를 모두 설명'],
['결제','실제 승인·복원 실패는 화면 검사로 확인 안 됨',5,3,'비결제 QA는 성공 d2로 진입 불가','미검증','실제 상태와 요청 화면을 점수표에 구분','결제 테스트 환경에서 승인·취소·복원 과업 95%'],
['결제','불안·기회 상실을 자극해 급하게 구매함',5,3,'결제 전 판단 품질을 별도 검수해야 함','유지·검증','구매 한도·취소 가능성·정확한 상품 범위 유지','압박 없이 결제 여부를 판단'],
['재방문','기존 답을 복원하면서 새 설명을 건너뜀',4,3,'이전에는 식별자 첫 접두사만 비교','개선','전체 표시문 식별자 묶음 일치 때만 답 복원','풀이 버전 변경시 다시 확인'],
['보관함','저장된 풀이가 긴 원문 한 덩어리로 나옴',4,3,'기존 보관함은 cut.html만 전체 펼침','개선·잔여 검증','쉬운 풀이 필드 우선 표시·제목별 펼치기·보관 시점 고지','로그인한 보관함 본문 과업은 별도 검증 필요'],
['일일운세','숫자를 사건 발생 확률로 오해함',4,3,'숫자 표현의 사용자 해석은 자동 검사 불가','잔여 검증','전통 해석 점수와 실제 확률 구분 문구 검수','확률이 아니라는 것을 자기 말로 설명'],
['관계·합맞춤','상대 정보와 동의 없이 판단함',5,2,'동의와 제공정보 범위 검증 필요','유지·검증','동의 조건·재회 한도 유지','동의 없는 요청 차단 및 설명 확인'],
['모바일','320px에서 긴 제목·버튼이 넘침',4,5,'320/390px 두 크기 관측','검증','실제 너비별 본문·버튼 검사','가로 넘침 없는 관측 95%'],
['접근성','버튼이 너무 작거나 이름이 없음',4,4,'이름/24px/44px 별도 점수','개선·잔여','공통 버튼 최소 44px; 개별 실패 원자료 공개','최소 조작·이름 각각 95%'],
['오류','잘못된 주소·만료 상태에서 다음 행동이 없음',4,2,'404·권한 없는 운세·공유 오류 주소 포함','개선·검증','공유 오류 화면 구분과 무료 시작 버튼 명확화','오류 원인과 복귀 행동을 30초 안에 찾음'],
['성능','느린 통신에서 결과가 안 나오는지 불안함',4,5,'로컬 개발 서버는 실제 성능 측정 대상 아님','미측정','운영 RUM에서 로딩·오류·재시도·이탈 연계','실사용 p75 LCP/INP 및 오류 과업 별도 통과'],
['전체','자동 점수가 높으면 만족도도 높다고 착각',5,5,'자동 구조·주관 평가·실제 이탈은 서로 다름','설계','각 지표 분모와 미측정 항목을 공개','근거 없는 종합 95점 발표 금지'],
]
issue_rows=[[i+1,*r[:4],r[2]*r[3],*r[4:]] for i,r in enumerate(issues)]
issue_headers=['번호','위치','이탈 가설','심각도/5','노출/5','우선순위/25','근거','상태','개선·검증 방법','95점 수용 기준']
write_csv('dropout-risks.csv',issue_headers,issue_rows)

human=[
['이해','첫 결론 설명 / 어려운 단어 풀이 / 근거 이해 / 예시 이해 / 오늘 행동 재진술','읽은 내용을 자기 말로 설명하지 못함','도움을 받으면 절반 정도 설명','도움 없이 모두 정확히 설명'],
['날카로움','관찰 가능한 행동 / 양면 차이 / 원인 연결 / 예외 조건 / 구체 행동','누구에게나 적용하는 말뿐','구체 예시는 있으나 원인·예외 부족','본인의 실제 반례까지 비교 가능한 설명'],
['글 품질','중복 / 논리 / 호흡 / 캐릭터 일관성 / 설명 순서','중복·모순으로 읽기 중단','읽히지만 반복 또는 연결 누락','새 정보가 쌓이고 불필요한 반복 없음'],
['호기심','남는 질문 명료 / 유료 차이 / 미리보기 정합 / 무료 효용 / 자율 선택','궁금함 대신 불안·압박','추가 답은 궁금하지만 범위 불명확','무엇이 더 궁금한지 말하고 스스로 선택'],
['탐색','현재 위치 / 다음 버튼 / 돌아가기 / 핵심 찾기 / 가격 찾기','과업 완료 불가','도움을 받아 완료','도움 없이 정해진 과업 모두 완료'],
]
human_rows=[[r[0],r[1],r[2],r[3],r[4],'미측정',95] for r in human]

css='''body{margin:0;background:#f5f3ed;color:#1d2929;font:16px/1.8 system-ui,sans-serif}main{max-width:1200px;margin:auto;padding:32px 24px}h1{font-size:38px;line-height:1.35}h2{margin-top:52px}p{max-width:930px}.notice{padding:22px;background:#e3ebe5;border-left:5px solid #466950}.scroll{overflow:auto}table{border-collapse:collapse;width:100%;font-size:14px}th,td{padding:13px;border:1px solid #c5cbc3;text-align:left;vertical-align:top}th{background:#dde5dc}tr:nth-child(even){background:#fff}a{color:#175e64}summary{cursor:pointer;padding:14px;background:#e2e7dd}details{margin:18px 0}button,select,input{font:inherit;padding:10px;margin:5px;min-height:44px}button{background:#244e40;color:white;border:0;border-radius:7px}.case{background:white;padding:24px;margin:20px 0}.muted{color:#505e58}nav{display:flex;flex-wrap:wrap;gap:18px}.score{font-weight:bold}label{display:block}textarea{width:95%;min-height:80px;font:inherit}'''
body=f'''{'<div class="notice">검사 진행 중인 초안입니다. 화면 표는 중간 관측이며 최종 점수가 아닙니다.</div>' if DRAFT else ''}<h1>1만 개 사주 · 전 화면 품질 진단</h1><p>2026-09-30 · 운영 v6 비교 / 개선 작업본 v7 · 목표 95점</p>
{'<div class="notice"><b>구조 검사·구현은 완료, 화면 검증은 일부 미완료입니다.</b> 검사 서버를 다시 빌드·실행하는 명령이 자동 승인 검토에서 blocked by policy로 거절됐습니다. 관측하지 못한 화면은 미검증으로 표시했습니다. 운영 배포는 하지 않았습니다.</div>' if PARTIAL else ''}
<div class="notice"><b>자동으로 확인한 구조와 사람의 평가를 구분합니다.</b><br>1만 명이 방문한 결과가 아니라 서로 다른 명식 1만 개의 합성 검사입니다. 실제 적중률·이탈률·결제율은 아직 측정하지 않았습니다. 여기의 100점은 표시된 규칙의 통과율이며, 사주 정확도나 글의 완성도 100점이 아닙니다.</div>
<nav><a href="#scores">13개 구조 점수</a><a href="#characters">20명 세부</a><a href="#pages">화면 점수</a><a href="#risks">{len(issues)}개 이탈 가설</a><a href="#human">사람 평가 설계</a><a href="human-review.html">블라인드 글 평가 도구 열기</a></nav>
<h2>가장 큰 문제와 바뀐 행동</h2><p>같은 말을 여러 장에서 다시 읽고, 긴 설명 속에서 다음 행동을 찾아야 했습니다. 모바일 고정 메뉴는 본문과 뒤로 버튼을 덮었습니다. 완전히 같은 문단은 원문을 보존한 채 펼쳐보기로 묶고, 핵심 질문·자세한 이유·오늘 할 일·추가 질문과 가격으로 이동하는 버튼을 넣었습니다. 추상적인 첫 장면 11종은 회의·문서·연락·예약 등 비교 가능한 예로 바꿨습니다.</p>
<p>길이는 중앙값 {before['chars_p50']:,} → {after['chars_p50']:,}자로 줄었습니다. 이는 접힌 상세를 제외한 전체 풀이 길이이며, 실제 화면에서 사람이 읽은 글자 수는 아닙니다. 새로운 사실·조건·부정문이 다른 문단은 중복으로 지우지 않았습니다.</p>
<h2 id="scores">고정 기준으로 채점한 13개 항목</h2>{table(['항목','이전','개선','목표','통과 / 검사','계산식'],score_rows)}
<p>분모가 다르므로 점수 평균을 종합 품질로 계산하지 않습니다. ‘근거’는 필드 존재, ‘쉬운 말’은 지정 용어 검사, ‘구체적 장면’은 물건·행동 키워드 검사입니다. 논리적 타당성·자연스러움·개인 적합성은 아래 사람 평가 대상입니다. 1만 개 전체 본문이 다르다는 사실도 각 문장이 개인에게 정확하다는 증거가 아닙니다.</p>
<p>달력 비교 1건의 차이는 1958년 입추 직전의 근사식 오차입니다. 출생 시각은 정밀 절입보다 16.23초 앞이고, 비교용 근사식은 절입을 74.23초 빠르게 잡았습니다. 정밀 계산 정책을 유지하고 경계 회귀 검사를 추가했습니다. <a href="calendar-boundary-review.json">경계 근거</a></p>
<h2 id="characters">20명 × 서로 다른 명식 500개</h2>{table(['캐릭터','명식 수','고유 전체 본문','비반복 평균','하위 10% 평균','최저','첫 결론 종류'],char_rows)}
<p>개별 풀이의 비반복 점수가 95점 이상인 것은 <b>{individual_pass:,} / 10,000개</b>입니다. 나머지 {10000-individual_pass:,}개는 아직 95점 미만입니다. 평균이 95를 넘더라도 모든 풀이가 95라는 뜻은 아닙니다. 최저와 하위 10%를 함께 공개합니다. 첫 결론은 규칙 기반 조합이므로 일부 사람끼리 같습니다. 고유 본문 수에 생일 숫자만으로 차이를 내지 않도록 정규화한 해시를 사용했습니다. <a href="quality-gates.json">통과·미달·미측정 구분</a></p>
<h2 id="pages">35개 주소 × 2개 너비 × 위·중간 위치</h2><p>완료 시 각 버전 140개 화면 관측입니다. 같은 컨트롤이 위치별로 다시 집계될 수 있습니다. 화면 요청과 실제 도착이 다르면 실제 상태만 검증했습니다. 보관함의 로그인 안내, 유효하지 않은 공유 링크, 로그인·가입 화면도 포함합니다. 관리자 전용 2개 경로는 고객 이탈 점수에서 제외합니다. 결제 완료·로그인한 보관함 본문·유료 전체·정상 공유 토큰은 검증한 것으로 세지 않습니다. 본문 가림은 계정·음악·다른 풀이·여정 안내 메뉴를 대상으로 합니다. 링크 전체·스크린리더·키보드 전체 동선·색 대비 인증도 포함하지 않습니다.</p>
<p><b>검증 범위: 운영 {coverage['before']['observed_states']} / 70개 상태, 개선본 {coverage['after']['observed_states']} / 70개 상태.</b> 아래 점수는 관측한 구간의 점수입니다. 미검증 구간까지 100점이라는 뜻이 아닙니다.</p>
<p>수치 비교는 양쪽에서 모두 관측한 <b>{len(paired)}개 동일 주소·너비</b>로 한정했습니다. 전체 운영 화면과 일부 개선 화면의 평균을 서로 비교하지 않습니다.</p>
<p><b>본문 가림 수치는 제외했습니다.</b> 기존 텍스트 범위 검사가 접힌 본문까지 포함할 가능성을 발견했습니다. 보이는 조작 대상의 클릭 검사와는 별개입니다. 공통 메뉴를 본문 밖으로 옮긴 수정은 유지했으며, 가림 점수는 수정된 검사기로 다시 확인하기 전까지 발표하지 않습니다.</p>
{table(['기하 검사','운영 v6','작업본'],[[UI_NAMES[k],ui_totals['before'][k],ui_totals['after'][k]] for k in ui_totals['before']])}
<details><summary>페이지별 전체 점수 펼치기</summary>{table(page_headers,page_rows)}</details>
<p>운영 비교본과 작업본에는 기존에 진행 중이던 선택 질문·전환 흐름 변경도 있습니다. 입력 완료율 개선을 이번 수정의 성과로 주장하지 않습니다. 로컬 개발 환경과 운영 환경 속도는 비교하지 않습니다. <a href="pages-before/results.json">운영 원자료</a> · <a href="pages-after/results.json">개선 원자료</a></p>
<h2 id="risks">모든 단계의 이탈 가설과 수용 기준</h2><p>심각도: 1=가벼운 불편, 3=과업 지연, 5=과업 차단·신뢰 손상. 노출: 1=드문 경계, 3=특정 흐름, 5=거의 모든 방문. 우선순위는 두 수의 곱이며 실제 이탈 확률이 아닙니다. ‘미검증’과 ‘잔여 검증’은 완료 점수로 바꾸지 않습니다.</p>{table(issue_headers,issue_rows)}
<h2 id="human">글·날카로움·호기심·이해도 95점 설계</h2><p>각 축은 다섯 세부 기준을 0~4점으로 평가하고 합계 × 5로 환산합니다. 1·3점은 두 기준 사이입니다. 95점은 20점 중 19점입니다. 평가자 2명이 서로의 점수를 보지 않고 채점하며, 2점 이상 차이는 제3자가 조정합니다. 캐릭터별·시간 미상·답 있음/없음·고민별 결과를 따로 봅니다. 실제로 읽고 평가하기 전에는 점수를 채우지 않습니다.</p>{table(['축','다섯 기준','0점 기준','2점 기준','4점 기준','현재','목표'],human_rows)}
<p><a href="human-review.html">블라인드 평가 도구</a>는 같은 명식의 이전/개선 글 40쌍을 순서를 가려 보여줍니다. 입력한 평가만 JSON으로 내려받습니다. 외부 전송은 없습니다. 합성 사주를 읽는 편집자는 당사자의 실제 적합성을 평가할 수 없습니다.</p>
<h2>‘내 사주에 잘 맞는가’를 확인하는 방법</h2><p>실제 참여자가 먼저 자신의 상황을 기록합니다. 자기 풀이와 다른 명식 풀이 3개를 순서를 섞고 출생 숫자·이름을 가려 읽게 합니다. 어떤 글이 자기 상황에 맞는지, 맞지 않는 문장이 무엇인지 먼저 응답하게 하고 정답을 나중에 공개합니다. 인구·질문 응답이 같은 비교군을 사용해야 답변을 되풀이한 효과를 사주 효과로 오해하지 않습니다. 무작위 선택 기준은 25%이며, 자기 풀이 선택률·문장별 자기보고·반례 비율·95% 신뢰구간을 함께 보고합니다. 이것도 미래 예측 정확도를 증명하지 않습니다.</p>
<p>전체 1만 명에게 점수를 강제로 채우지 않습니다. 캐릭터별 500명에 배정하되 실제 응답자 수와 중도 포기를 각각 공개하고, 낮은 점수를 빠뜨리지 않습니다. 시간 미상과 답을 하지 않은 사람도 따로 분석합니다. 목표 95점은 이해·조작성·편집 품질의 목표이지 적중률을 보장하는 약속이 아닙니다.</p>
<h2>실제 1만 명의 이탈을 재는 정의</h2><p>첫 방문 → 고민 선택 → 생년 입력 → 첫 풀이 도착 → 핵심 확인 → 무료 해석 → 가격 확인 → 결제 시도 → 결제 성공 → 재방문을 연결합니다. 각 단계는 ‘직전 단계에 도착한 고유 세션’이 분모입니다. 새로고침·QA·봇·중복 주문을 제외하고 시간창을 고정합니다. 결제는 서버 승인 기준으로 대조합니다. 이탈은 미도착이지 불만과 같은 말이 아니므로, 무작위로 일부 사람에게 이유도 물어야 합니다. 기존 계측의 실제 운영 데이터는 이번 보고서에 추출하지 않았습니다.</p>
<h2>구현·검증 상태</h2><p>이번 변경은 로컬 작업본이며 아직 운영 배포하지 않았습니다. API·해석 회귀 검사 128개와 문단 접기 검사 6개가 통과했고 TypeScript 검사를 수행했습니다. 검사 집합이 겹치므로 합산하지 않습니다. 점수와 화면 검증은 고정한 QA 소스 사본 기준입니다. 검사 중 작업 폴더에 들어온 별도 수정은 통과 범위에 포함하지 않았으며, 파일 차이와 사본 해시를 기록했습니다. <a href="verification.json">변경 파일·검증 기록</a></p>
<h2>재현과 범위</h2><p>seed 20260930, 기준일 2026-09-30, 명식 중복 제거 후 10,000개, 캐릭터별 500개, 시간 미상 1,932개, 답 있음 6,666개. 무료 잠금은 층화 표본 1,000개. 출생연도는 1920~2008년 범위이며 모든 지원 연도·지역의 전수 검사는 아닙니다. 각 명식에 한 캐릭터를 배정했으며 1만 × 20 전조합 검사는 아닙니다. 동일 표본과 같은 계산식으로 비교했습니다.</p><p>표본 SHA256: <code>{after['population_sha256']}</code><br>루브릭 SHA256: <code>{after['rubric_sha256']}</code></p>
<p><a href="before/audit.json">이전 점수 원본</a> · <a href="final/audit.json">최종 점수 원본</a> · <a href="structural-scores.csv">구조 CSV</a> · <a href="character-scores.csv">캐릭터 CSV</a> · <a href="page-scores.csv">화면 CSV</a> · <a href="dropout-risks.csv">이탈 가설 CSV</a></p>
<p>기준 참고: <a href="https://www.w3.org/TR/WCAG22/">W3C WCAG 2.2</a>의 조작 대상·가림·대비 기준, <a href="https://www.nist.gov/publications/standard-reporting-format-summative-usability-evaluations">NIST 사용성 평가 보고 형식</a>. 부분적인 DOM 검사로 WCAG 인증이나 실사용 성공률을 선언하지 않습니다.</p>'''
(OUT/'review.html').write_text('<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>1만 사주 품질 진단</title><style>'+css+'</style><main>'+body+'</main></html>',encoding='utf-8')

old={x['sample']:x for x in read('before/examples.json')}
cases=[]
def review_excerpt(core):
    return '<h3>'+esc(core.get('reader_summary',''))+'</h3><p>'+esc(core.get('reader_scene',''))+'</p><details><summary>질문이 나온 근거</summary><p>'+esc(core.get('reader_mechanism',''))+'</p><p>'+esc(core.get('reader_evidence',''))+'</p></details>'+core.get('reader_html',core['html'])

for new in read('final/examples.json'):
    other=old[new['sample']]
    versions=[{'version':'before','html':review_excerpt(other['core'])},{'version':'final','html':review_excerpt(new['core'])}]
    if (new['sample']%20 + new['sample']//20)%2: versions.reverse()
    cases.append({'id':new['sample'],'lens':NAMES.get(new['lens'],new['lens']),'versions':versions})
random.Random(20260930).shuffle(cases)
kit='''<h1>실제 사람이 채우는 글 평가</h1><p>같은 합성 명식의 두 버전입니다. A/B 순서는 섞었습니다. 다섯 기준을 각각 0~4점으로 채우세요. 개인 적중률은 이 도구로 채점하지 않습니다. 글 발췌만으로 평가할 수 없는 탐색·가격 과업은 미평가로 두고 실제 페이지에서 확인하세요. 파일에는 입력한 값만 저장됩니다.</p><p><a href="review.html#human">다섯 축의 채점 기준 보기</a></p><label>평가자 식별명 <input id="reviewer" placeholder="실명 대신 별칭"></label><label>평가할 사례 <select id="case"></select></label><div id="versions"></div><label>반례·모순·어려운 문장 <textarea id="notes"></textarea></label><button id="save">이 사례 저장</button><button id="export">내 평가 JSON 내려받기</button><button id="reveal">저장 후 버전 확인</button><p id="status" role="status"></p>'''
script='''const cases=DATA;const axes=AXES;const saved={};const picker=document.querySelector('#case');cases.forEach((c,i)=>{const o=document.createElement('option');o.value=i;o.textContent=`사례 ${c.id} · ${c.lens}`;picker.append(o)});function render(){const c=cases[+picker.value];document.querySelector('#notes').value='';document.querySelector('#status').textContent='';document.querySelector('#versions').innerHTML=c.versions.map((v,i)=>`<section class="case"><h2>버전 ${i?'B':'A'}</h2>${v.html}<hr>${axes.map((a,j)=>`<fieldset><legend>${a[0]}</legend>${a[1].split(' / ').map((criterion,k)=>`<label>${criterion}<select data-v="${i}" data-axis="${j}" data-criterion="${k}"><option value="">미평가</option>${[0,1,2,3,4].map(n=>`<option value="${n}">${n}점</option>`).join('')}</select></label>`).join('')}</fieldset>`).join('')}</section>`).join('')}picker.onchange=render;render();document.querySelector('#save').onclick=()=>{const c=cases[+picker.value];const ratings=[...document.querySelectorAll('[data-v]')].filter(s=>s.value!=='').map(s=>({version:c.versions[+s.dataset.v].version,axis:axes[+s.dataset.axis][0],criterion:axes[+s.dataset.axis][1].split(' / ')[+s.dataset.criterion],rating:+s.value}));if(!ratings.length){document.querySelector('#status').textContent='평가한 항목이 없습니다.';return}const axis_scores=c.versions.map(v=>({version:v.version,scores:Object.fromEntries(axes.map(a=>{const values=ratings.filter(r=>r.version===v.version&&r.axis===a[0]);return [a[0],values.length===5?values.reduce((sum,r)=>sum+r.rating,0)*5:null]}))}));saved[c.id]={sample:c.id,lens:c.lens,ratings,axis_scores,notes:document.querySelector('#notes').value};document.querySelector('#status').textContent='이 탭에 저장했습니다. 닫기 전에 JSON을 내려받으세요.'};document.querySelector('#reveal').onclick=()=>{const c=cases[+picker.value];if(saved[c.id])saved[c.id].unblindedAt=new Date().toISOString();document.querySelector('#status').textContent=saved[c.id]?c.versions.map((v,i)=>`${i?'B':'A'}: ${v.version}`).join(' / '):'블라인드 평가를 먼저 저장하세요.'};document.querySelector('#export').onclick=()=>{if(!Object.keys(saved).length){document.querySelector('#status').textContent='저장된 평가가 없습니다.';return}const blob=new Blob([JSON.stringify({reviewer:document.querySelector('#reviewer').value,kind:'human editorial review; not life accuracy',at:new Date().toISOString(),results:Object.values(saved)},null,2)],{type:'application/json'});const u=URL.createObjectURL(blob),a=document.createElement('a');a.href=u;a.download='reading-human-review.json';a.click();setTimeout(()=>URL.revokeObjectURL(u),1000)};'''
script=script.replace('DATA',json.dumps(cases,ensure_ascii=False).replace('</','<\\/')).replace('AXES',json.dumps(human,ensure_ascii=False))
(OUT/'human-review.html').write_text('<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>블라인드 글 평가</title><style>'+css+'</style><main>'+kit+'</main><script>'+script+'</script></html>',encoding='utf-8')
print(json.dumps({'structural_metrics':len(score_rows),'characters':len(char_rows),'route_rows':len(page_rows),'risks':len(issues),'blind_cases':len(cases),'ui_scores':ui_totals},ensure_ascii=False))
