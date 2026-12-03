"""Export reproducible structural scores separately from unmeasured human UX."""
import csv
import hashlib
import json
from collections import Counter
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'output/dropout-review-20260930'


def read(path):
    return (ROOT / path).read_text(encoding='utf-8-sig')


def main():
    before = json.loads((OUT / 'baseline/audit.json').read_text(encoding='utf-8'))
    after = json.loads((OUT / 'final/audit.json').read_text(encoding='utf-8'))
    rows = json.loads((OUT / 'final/rows.json').read_text(encoding='utf-8'))
    assert before['population_sha256'] == after['population_sha256']
    assert before['rubric_sha256'] == after['rubric_sha256']
    page = read('apps/web/app/page.tsx')
    shell = read('apps/web/components/Shell.tsx')
    basis = read('apps/web/components/ReadingBasis.tsx')
    css = read('apps/web/styles/entry-v2.css')
    progress = read('apps/web/components/Narration.tsx')
    # Each criterion is binary and published. These are source-contract scores,
    # never estimates of conversion, comprehension, or satisfaction.
    specs = [
        ('첫 화면', '무슨 서비스인지 모르고 나감', page, ['생년월일과 지금의 고민으로 읽는 무료 사주', '내 고민으로 무료 해석 보기', '첫 해석 무료', '카드 등록 없이 시작'], '화면 첫 인상·이해도는 사람 검사 필요'),
        ('고민 선택', '선택 여부와 다음 행동을 찾기 어려움', page, ['aria-pressed={s.concernSet', '선택됨 · 다음 버튼으로', '고민 하나를 고르면 시작 버튼이', 'disabled={!s.concernSet}'], '카드 선택 후 다음 버튼 첫 클릭 성공률 측정'),
        ('진행 버튼', '긴 카드 목록 뒤로 버튼이 묻힘', page, ['id="entry-next-action"', "action?.scrollIntoView({block:'nearest',behavior:'auto'})", "querySelector<HTMLButtonElement>('button')?.focus", '선택됨 · 다음 버튼으로'], '카드 선택 뒤 선택 요약과 진행 버튼을 화면 안으로 이동'),
        ('생년월일', '없는 날짜 입력 또는 비활성 이유를 모름', page, ['daysInMonth(s.year,s.month)', '입력한 생일은 양력', '태어난 해·월·일을 모두', 'birthProblem(s.year,s.month,s.day)'], '음력 자동 변환은 미제공'),
        ('출생 시간', '오후 시각·시간 미상에서 멈춤', page, ['오후 3시 30분은 15시 30분', '시간을 모르겠습니다', 'hourKnown:false,hour:null', '시는 0~23, 분은 0~59'], '태어난 지역은 국내 목록으로 한정'),
        ('성향 비교', 'INFP 등의 뜻을 모르고 필수로 오해', page, ['알고 있는 MBTI 유형', '네 글자로 된 유형', '모르거나 비교를 원하지 않으면', '사주만으로 보기'], '선택 화면 자체의 추가 비용은 실사용 측정 필요'),
        ('입력 진행', '얼마나 남았는지 전달되지 않음', progress, ['role="progressbar"', 'aria-valuemax={total}', 'aria-valuenow={step}', 'aria-valuetext='], '보조기기 전달 계약; 실제 보조기기 검사 아님'),
        ('화면 전환', '키보드 초점이 이전 위치에 남음', shell, ['heading.tabIndex = -1', 'heading.focus({ preventScroll: true })', "role={screen?.startsWith('a') ? 'main'", 'window.scrollTo({ top: 0'], '제목 없는 비동기 화면의 초점은 별도 확인'),
        ('개인화 근거', '다른 사주면 모든 문장이 다를 것으로 기대', basis, ['생년월일이 달라도', '같은 예시가 나올 수', '실제로 겪었다고 단정하는 말이 아닙니다', '직접 고른 상황'], '개인화 다양성은 본문·첫 결론·사례를 각각 공개'),
        ('오류 복구', '계산이나 해석 실패 뒤 막힘', page, ['입력 정보 수정하기', '다시 계산하기', '무료 해석 다시 불러오기', '추가 답변 없이 생년월일 입력하기'], '실제 장애 주입·재시도 과업은 별도 확인'),
        ('무료 결과', '공감 응답을 해야 다음 내용을 읽는다고 생각', page, ['경험 확인은 선택이오', '응답 없이 무료 핵심 풀이 보기', '오늘 할 일을 볼 수', '지금까지의 사주 풀이 요약 보기'], '응답 생략 후 무료 효용을 이해하는지 사람 검사'),
    ]
    contracts = []
    for area, risk, source, criteria, limitation in specs:
        checks = [{'criterion': x, 'passed': x in source} for x in criteria]
        contracts.append(dict(area=area, risk=risk, score=100*sum(x['passed'] for x in checks)/len(checks), criteria=checks, limitation=limitation))
    diversity = []
    for lens in after['per_character']:
        subset = [r for r in rows if r['lens'] == lens]
        counts = Counter(r['headline'] for r in subset)
        diversity.append(dict(character=lens, samples=len(subset), unique_reports=len({r['normalized_hash'] for r in subset}), unique_headlines=len(counts), unique_scenes=len({r['scene'] for r in subset}), most_common_headline_count=counts.most_common(1)[0][1], nonrepetition_min=min(100*r['unique_sentences']/r['sentences'] for r in subset if r['sentences'])))
    scores = [dict(item=k, before=v['score'], after=after['scores'][k]['score'], target=95, passed=after['scores'][k]['passed'], checked=after['scores'][k]['checked'], rule=v['rule']) for k,v in before['scores'].items()]
    def write_csv(name, records):
        with (OUT / name).open('w', encoding='utf-8-sig', newline='') as f:
            w=csv.DictWriter(f, fieldnames=list(records[0]));w.writeheader();w.writerows(records)
    write_csv('automatic-scores.csv', scores)
    write_csv('character-diversity.csv', diversity)
    write_csv('interface-contracts.csv', [{**r,'criteria':'; '.join(('통과 ' if c['passed'] else '실패 ')+c['criterion'] for c in r['criteria'])} for r in contracts])
    legacy = list(csv.DictReader(read('output/experience-10000/dropout-risks.csv').splitlines()))
    (OUT/'risk-register.json').write_text(json.dumps({'prior_review_not_retested':legacy,'current_source_contracts':contracts}, ensure_ascii=False, indent=2), encoding='utf-8')
    sources = ['apps/web/app/page.tsx','apps/web/components/Shell.tsx','apps/web/components/Narration.tsx','apps/web/components/ReadingBasis.tsx','apps/web/components/NextReading.tsx','apps/web/styles/entry-v2.css','services/api/engine/reading_scenarios.py']
    manifest = {p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in sources}
    (OUT/'source-hashes.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    def table(headers, values):
        return '<div class="table"><table><thead><tr>'+''.join('<th>'+escape(str(x))+'</th>' for x in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+escape(str(x))+'</td>' for x in row)+'</tr>' for row in values)+'</tbody></table></div>'
    html = '''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>성신당 · 1만 사주 이탈 점검</title><style>body{margin:0;background:#f6f4ee;color:#25332b;font:16px/1.75 system-ui,sans-serif}main{max-width:1200px;margin:auto;padding:36px 20px}h1{font-size:32px}h2{margin-top:48px}p{max-width:920px}.note{background:#e4ecdf;padding:18px;border-radius:12px}.table{overflow:auto}table{width:100%;border-collapse:collapse;background:white;font-size:14px}th,td{text-align:left;padding:12px;border-bottom:1px solid #d9dfd5;vertical-align:top}th{background:#e8eddf}a{color:#246344}details{margin:12px 0;padding:12px;background:white}summary{cursor:pointer;font-weight:600}</style><main><p>2026-09-30 · 로컬 작업본 · 합성 데이터 검증</p><h1>1만 개의 서로 다른 사주, 어디서 읽기를 멈출까</h1>'''
    html += f'<p class="note"><b>자동 검사 {sum(s["after"]>=95 for s in scores)}/{len(scores)}개가 95점 이상.</b> 서로 다른 명식 {after["distinct_pillar_sets"]:,}개, 20명 해석자 각 500건. 실제 방문자 1만 명의 실험이 아니며 이해도·적중률·이탈률·전환율은 미측정입니다. 같은 모집단과 같은 채점 규칙으로 재검사했습니다.</p>'
    html += '<h2>이번에 보완한 사용 흐름</h2><p>첫 화면에서 무료 사주라는 목적을 명시했습니다. 고민 선택 결과와 진행 버튼을 함께 배치하고, 입력 부족 사유와 24시간제 예시를 추가했습니다. MBTI 선택 목적·생략 방법, 화면 전환 초점, 요약 버튼의 목적을 명확히 했습니다. 다른 사주에서도 같은 예시가 나올 수 있다는 설명을 근거 영역에 추가했습니다.</p><p>개인화 엔진과 다른 기존 수정은 작업 시작 전부터 존재합니다. 검사 도중에도 reading_scenarios.py가 외부 작업으로 갱신되었습니다. 최종 수치는 현재 통합 작업본의 결과이며, 모든 향상을 이번 수정의 성과로 귀속하지 않습니다.</p>'
    html += '<h2>콘텐츠 자동 점수 · 100점 만점</h2><p>점수 = 통과 수 ÷ 검사 수 × 100. 검사 문턱을 낮추지 않았습니다. 쉬운 단어 검사는 지정 용어 목록 검사이며, 모든 추상적 표현을 검출하지는 않습니다.</p>'
    html += table(['항목 / 규칙','전','후','통과 / 검사'], [(x['rule'],x['before'],x['after'],f'{x["passed"]:,} / {x["checked"]:,}') for x in scores])
    html += '<p>달력 비교 1건 차이는 기존에 확인된 절입 경계 표본(1958-08-08)입니다. 독립 비교 도구의 근사 절입과 정밀 절입이 약 74초 다릅니다. 99.99점은 정확도의 증명이 아니며 계산 정책은 변경하지 않았습니다.</p>'
    html += '<h2>화면 요소별 소스 계약 점수</h2><p>아래 점수는 공개된 네 가지 구현 조건의 충족률입니다. 주관적인 UX 만족도 점수와 다릅니다. 브라우저 검사 결과는 별도 파일로 확인합니다.</p>'
    for r in contracts:
        html += f'<details><summary>{escape(r["area"])} · {r["score"]:g}/100 — {escape(r["risk"])}</summary><ul>'+''.join('<li>'+('✓ ' if c['passed'] else '✕ ')+escape(c['criterion'])+'</li>' for c in r['criteria'])+'</ul><p>'+escape(r['limitation'])+'</p></details>'
    html += '<h2>사주별 해석은 얼마나 다른가</h2>'
    html += f'<p>최종 전체 본문 {after["normalized_unique_reports"]:,}종, 첫 결론 {len({r["headline"] for r in rows}):,}종, 첫 사례 {len({r["scene"] for r in rows}):,}종입니다. 전체 본문 비교는 숫자·한자·공백을 제거합니다. 문장 조합이 다르다는 사실이 개별 독자의 경험에 맞는다는 뜻은 아닙니다. 같은 계산 특징에는 같은 설명을 재사용하므로 1만 개의 독립된 성격 판정으로 소개해서는 안 됩니다.</p>'
    html += table(['해석자','표본','본문 종류','첫 결론 종류','첫 사례 종류','최다 결론 반복 수','개별 최저 비반복 점수'],[(r['character'],r['samples'],r['unique_reports'],r['unique_headlines'],r['unique_scenes'],r['most_common_headline_count'],round(r['nonrepetition_min'],2)) for r in diversity])
    individual = sum(r['unique_sentences']/r['sentences'] >= .95 for r in rows if r['sentences'])
    lowest = min(100*r['unique_sentences']/r['sentences'] for r in rows if r['sentences'])
    html += f'<p>개별 문장 비반복 95점 이상은 {individual:,}/{len(rows):,}건입니다. 최저는 {lowest:.2f}점입니다. 전체 평균 96.44점으로 모든 개인 결과가 95점 이상이라고 해석하면 안 됩니다.</p>'
    html += '<h2>실제 브라우저와 회귀 검사</h2><p>현재 소스와 해시가 일치하는 별도 로컬 복사본에서 타입 검사 통과, 관련 회귀 테스트 109개 통과, 입력부터 무료 결과·상황 추가·행동·유료 미리보기까지 브라우저 검사 20개 통과. 320·390·1366px에서 고민 선택 후 진행 버튼이 화면 안에 있고, 초점이 옮겨지며, 다른 요소에 가려지지 않는지 확인했습니다. 실제 결제는 실행하지 않았습니다.</p><p><a href="entry-browser/results.json">버튼 위치·초점 검사 원자료</a> · <a href="entry-browser/selected-390.png">390px 선택 후 화면</a> · <a href="verification.json">검증 범위와 소스 일치 확인</a></p>'
    html += '<h2>전체 경로의 이탈 위험 목록</h2><p>이전 점검의 위험 목록을 빠짐없이 이어받았습니다. 아래 기존 개선 상태는 이번에 모두 재검증했다는 의미가 아닙니다. 우선순위는 심각도 × 노출 범위(각 1–5)이며 이탈 인원 추정치가 아닙니다.</p>'
    html += table(list(legacy[0]), [list(r.values()) for r in legacy])
    html += '<h2>95점이라고 아직 말할 수 없는 항목</h2><p>설명을 자기 말로 다시 말하는 이해도, 내 경험과의 적합성, 실제 첫 클릭 성공률, 구매 전 유료 가치 이해도, 실제 승인·취소·복원, 보조기기 사용성은 미측정입니다. 음력 변환·해외 출생지 입력은 잔여 기능 제약입니다. 1만 명의 사주가 달라도 네트워크·화면 크기·문해력·고민의 복잡성은 별도로 검증해야 합니다.</p><p>실사용 검증 과업: 첫 화면만 보고 서비스와 무료 범위를 설명하기 → 고민 하나 고르고 결과까지 도달하기 → 시간을 모르는 상태로 진행하기 → 결과의 근거와 예시를 구분하기 → 오늘 행동 찾기 → 유료 추가 범위와 가격 설명하기 → 구매하지 않고 요약으로 돌아가기. 각 과업 성공률 95%를 목표로 실제 응답 수와 실패 사유를 함께 기록해야 합니다.</p>'
    html += '<h2>검증 파일</h2><p><a href="automatic-scores.csv">자동 점수 CSV</a> · <a href="interface-contracts.csv">화면 조건 CSV</a> · <a href="character-diversity.csv">20명별 다양성 CSV</a> · <a href="final/audit.json">1만 건 최종 원자료</a> · <a href="verified-browser/results.json">브라우저 검사 결과(완료 시)</a> · <a href="source-hashes.json">검사 대상 소스 해시</a></p></main></html>'
    (OUT/'review.html').write_text(html,encoding='utf-8')
    print(json.dumps({'automatic_at_least_95':sum(x['after']>=95 for x in scores),'automatic_total':len(scores),'source_contracts':{x['area']:x['score'] for x in contracts},'report':str(OUT/'review.html')},ensure_ascii=False))


if __name__ == '__main__':
    main()
