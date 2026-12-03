"""Export measured checks, inherited risks, and explicitly unmeasured outcomes."""
import csv
from collections import Counter
from html import escape as esc
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'artifacts/experience-review'


def main():
    audit=json.loads((OUT/'release-check/audit.json').read_text('utf-8'))
    rows=json.loads((OUT/'release-check/rows.json').read_text('utf-8'))
    examples=json.loads((OUT/'release-check/examples.json').read_text('utf-8'))
    profiles=json.loads((ROOT/'apps/web/lib/character-profiles.json').read_text('utf-8'))
    names={r['id']:r['name'] for r in json.loads((ROOT/'seed/lenses.json').read_text('utf-8'))}
    old=ROOT/'output/experience-10000'
    with (old/'dropout-risks.csv').open(encoding='utf-8-sig',newline='') as f:
        risks=list(csv.DictReader(f))
    for r in risks:
        r['상태']='기존 검토 기록: '+r['상태']
    for n,place,risk,fix,criteria in [
        (30,'첫 해석','다섯 번 응답해야 무료 풀이로 이동할 수 있음','응답 없이 무료 핵심 풀이 보기 추가; 무응답을 공감으로 기록하지 않음','응답 0건으로 무료 행동까지 접근'),
        (31,'입력·복귀','새로고침 뒤 이전 단계가 없어 뒤로가기가 사이트 밖으로 향함','단계별 이전 화면 지정; 복귀를 새 방문 기록으로 쌓지 않음','새로고침 후 고민→대문까지 역방향 이동'),
        (32,'직접 진입','명식 없이 a7에 들어가면 준비 중에서 멈춤','입력 필요 이유와 생년월일 입력 버튼 표시','명식 없는 진입에서 입력으로 복구'),
        (33,'입력 문구','날짜 안내의 HTML 태그 노출·단일 선택 안내 모호함','태그 제거; 하나 선택 후 시작 버튼 안내; 건너뛰기 목적지 명시','태그 미노출·실제 다음 목적지와 문구 일치'),
        (34,'개인화','다른 고민에도 같은 직장 예시가 나올 수 있음','7개 고민 × 5개 역할 × 4개 배치의 조건부 예시; 재회·휴식·시간미상 전문 예시 유지','같은 출생 정보에서 고민을 바꾸면 예시 변경; 반박 시 철회'),
        (35,'품질 검사','95점 미달이어도 감사 도구가 성공 코드로 종료함','--require-targets 추가; 13개 구조 지표 모두 95점 이상일 때 통과','미달 지표를 숨기지 않고 실행 실패로 처리'),
    ]:
        risks.append(dict(zip(risks[0],map(str,[n,place,risk,4,5,20,'이번 코드 검토','이번 수정',fix,criteria]))))
    with (OUT/'이탈지점.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(risks[0]));w.writeheader();w.writerows(risks)
    labels=['생성 성공','독립 달력 계산 비교','시간 미상 처리','답변 출처 표시','결론·근거·장면 구성','문장 길이','문단 길이','리포트 내부 비반복','지정 전문용어 회피','구체적 장면','무료 범위','미리보기·본문 연결','안전 대체로 본문 소실 없음']
    scores=[]
    for label,(key,m) in zip(labels,audit['scores'].items()):
        scores.append({'항목':label,'점수':m['score'],'목표':95,'통과':m['passed'],'분모':m['checked'],'정의':m['rule']})
    with (OUT/'구조점수.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(scores[0]));w.writeheader();w.writerows(scores)
    by_character=[]
    for lid in audit['per_character']:
        group=[r for r in rows if r['lens']==lid]
        values=sorted(100*r['unique_sentences']/r['sentences'] for r in group)
        by_character.append({'캐릭터':names[lid],'표본':len(group),'고유본문':len({r['normalized_hash'] for r in group}),
            '비반복평균':round(sum(values)/len(values),2),'하위10%평균':round(sum(values[:50])/50,2),
            '95미만건수':sum(x<95 for x in values),'첫결론종류':len({r['headline'] for r in group}),
            '생활예시종류':len({r['scene'] for r in group})})
    with (OUT/'캐릭터점수.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(by_character[0]));w.writeheader();w.writerows(by_character)
    def table(items):
        keys=list(items[0])
        return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+esc(k)+'</th>' for k in keys)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+esc(str(row[k]))+'</td>' for k in keys)+'</tr>' for row in items)+'</tbody></table></div>'
    browser_file=OUT/'browser/results.json'
    browser=json.loads(browser_file.read_text('utf-8')) if browser_file.exists() else None
    browser_note=(f'이번 브라우저 검사: {len(browser["results"])}개 관측, 런타임 오류 {len(browser["errors"])}건. 320·390·1366px에서 진입·무료 읽기·가격 미리보기를 검사했습니다. 실제 결제는 실행하지 않았습니다.' if browser else
                  '서비스 화면 브라우저 검사는 완료되지 않았습니다. 원본 저장소와 임시 복사본 모두 Next 개발 서버가 첫 화면 컴파일에서 응답하지 않아 중단했습니다. 아래 기존 화면 점수는 이번 수정본의 재검증 결과가 아닙니다. 보고서 HTML 자체는 브라우저에서 35개 위험·20개 예시·한글 이름·가로 넘침 없음을 확인했습니다.')
    browser_link='browser/results.json' if browser else 'browser/status.json'
    cards=''
    for e in examples[:20]:
        c=e['core']
        cards+=f'<details><summary>{esc(names[e["lens"]])} · 가상 표본 {e["sample"]+1}</summary><h3>{esc(c["reader_summary"])}</h3><p>{esc(c.get("reader_scene",""))}</p><p>{esc(c.get("reader_mechanism",""))}</p><div>{c["reader_html"]}</div></details>'
    human=[
        {'항목':'이해도','현재':'미측정','95점 기준':'처음 보는 사람이 30초 안에 핵심을 자기 말로 설명하는 과업 성공률 ≥95%','실행':'캐릭터·고민·연령·시간 미상별로 분리해 검사'},
        {'항목':'클릭 명확성','현재':'기하 검사와 실제 사용자 검사를 구분','95점 기준':'설명 없이 원하는 다음 화면을 찾는 첫 클릭 성공률 ≥95%','실행':'무료 시작·건너뛰기·근거·가격·복원 과업'},
        {'항목':'글의 날카로움','현재':'블라인드 편집 평가 미실시','95점 기준':'상황 구체성 25+조건 구분 25+근거 연결 20+반례 15+행동 15 ≥95','실행':'이름·생일 숨긴 자기 풀이와 타인 풀이를 무작위 순서로 비교'},
        {'항목':'호기심','현재':'미측정','95점 기준':'다음에 무엇을 더 알게 되는지 정확히 설명하는 비율 ≥95%','실행':'다음 질문 클릭률은 별도 관찰; 답을 숨겨 숫자를 올리지 않음'},
        {'항목':'개인화 적합성','현재':'명식·근거 연결 검사만 완료','95점 기준':'선택 답변과 모순 없고 판단 이유를 추적할 수 있는 사례 ≥95%','실행':'만족도와 구분하여 자기·타인 풀이 식별, 반례와 거절 반영 검사'},
        {'항목':'실제 적중률','현재':'미측정; 점수 없음','95점 기준':'사후 공감만으로 95% 적중이라고 부르지 않음','실행':'사전 정의된 관찰 가능한 주장·기간·전체 분모·오답을 포함한 별도 검증'},
        {'항목':'실제 이탈·결제','현재':'미측정; 가상 1만 명을 실방문자로 세지 않음','95점 기준':'승인·취소·복원 과업 성공 ≥95%; 전환율 목표는 실기준선 확보 후 설정','실행':'기존 hook_skip·hook_answer·free_shown·price_view·pay_start·pay_done 비교; 민감정보 제외'},
    ]
    low=sum(r['95미만건수'] for r in by_character)
    body=f'''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>사주당 1만 명 경험 품질 검토</title>
<style>body{{font:16px/1.8 system-ui,sans-serif;background:#f6f4ef;color:#202c28;max-width:1280px;margin:auto;padding:28px}}h1,h2{{line-height:1.4}}h2{{margin-top:48px}}p{{max-width:90ch}}a{{color:#155d56}}.scroll{{overflow:auto}}table{{border-collapse:collapse;width:100%;font-size:14px;background:white}}th,td{{padding:12px;border:1px solid #d5ddd8;text-align:left;min-width:90px}}th{{background:#e6eee8}}details{{padding:18px;margin:12px 0;background:white;border:1px solid #d5ddd8}}summary{{cursor:pointer;font-weight:bold;min-height:32px}}.note{{padding:18px;background:#fff0cf}}button,input{{font:inherit;padding:10px}}@media(max-width:600px){{body{{padding:16px}}h1{{font-size:25px}}}}</style>
<h1>서로 다른 사주 1만 건 · 이탈 지점과 품질 점수</h1>
<p>2026-09-30 작업본 검증. 실제 고객 데이터 없이 명식이 서로 다른 {audit['distinct_pillar_sets']:,}건, 캐릭터 20명에 500건씩 배분했습니다. 캐릭터별 전문 고민을 순환한 표본으로, 1만 명 × 20명 × 7개 고민 전체 조합 검사는 아닙니다.</p>
<p class="note">자동 구조 점수와 사람의 만족도는 다릅니다. 실제 이해도·날카로움·호기심·적중률·이탈률은 미측정입니다. 종합 95점이나 적중률 95% 달성으로 발표할 수 없습니다. 개인별 비반복 95점 미만은 {low:,}건으로 남아 있습니다.</p>
<p><a href="이탈지점.csv">이탈 지점 35개 CSV</a> · <a href="구조점수.csv">구조 점수 CSV</a> · <a href="캐릭터점수.csv">캐릭터별 점수 CSV</a> · <a href="release-check/audit.json">최종 검사 원자료</a></p>
<h2>이번에 추가로 고친 부분</h2>
<ul><li>응답 5회를 마치지 않아도 무료 핵심 풀이로 이동할 수 있습니다. 건너뛰기를 공감 응답으로 기록하지 않습니다.</li><li>새로고침 뒤 단계별 뒤로가기를 복구하고, 명식 없는 첫 해석 진입에 입력 복귀 버튼을 제공합니다.</li><li>HTML 태그가 보이던 날짜 안내, 단일 선택 안내, 추가 질문 건너뛰기의 목적지를 수정했습니다.</li><li>고민 7종·역할 5종·배치 4종에 연결한 비교 예시를 추가했습니다. 다른 고민에 같은 직장 장면을 일괄 적용하지 않습니다. 조합 수를 정확도라고 부르지 않습니다.</li><li>재회 거절·휴식·시간 미상 전문 예시를 유지하고, 경험이 다르다는 답에는 처음 장면을 철회합니다. 캐시 판을 갱신했습니다.</li><li>검사 기준은 유지했습니다. 95점 미달이면 실패하도록 --require-targets를 추가했습니다.</li></ul>
<h2>1만 건에서 측정한 점수</h2>{table(scores)}
<p>달력 비교 1건 차이는 기존 검토에서 정밀 절입과 독립 근사식의 74초 차이로 확인했습니다. 계산 정책을 점수에 맞춰 바꾸지 않았습니다. <a href="../../output/experience-10000/calendar-boundary-review.json">경계 원자료</a></p>
<h2>캐릭터별 편차</h2>{table(by_character)}
<p>숫자·한자·공백을 제외해도 전체 본문 {audit['normalized_unique_reports']:,}종이 구분됩니다. 다만 첫 결론과 예시는 유한합니다. 고유 본문 수는 의미 있는 개인화나 실제 적중의 증명이 아닙니다.</p>
<h2>이탈 위험 35개</h2><p>1~29는 작업 폴더의 기존 검토를 이어받은 기록입니다. 30~35는 이번 수정입니다. 심각도×노출 점수는 우선순위이며 실제 이탈 확률이 아닙니다.</p><label>검색 <input id="filter" placeholder="입력, 가격, 개인화 등"></label><div id="risks">{table(risks)}</div>
<h2>화면과 동작 확인</h2><p>{browser_note}</p><p>수정 관련 회귀검사 469개와 저장소 TypeScript 검사를 통과했습니다. 서버 입력·풀이 검사가 실제 사용자의 클릭 성공률을 대신하지는 않습니다.</p><p><a href="{browser_link}">이번 브라우저 검사 상태</a> · <a href="validation.json">코드 검사 기록</a> · <a href="../../output/experience-10000/page-scores.csv">기존 화면별 7개 기하 점수</a></p>
<h2>사람에게 95점인지 판단할 기준</h2>{table(human)}
<p>실사용 비교에서는 유입 경로·기기·신규/재방문·고민별로 나눕니다. 주관적 일치·불일치·모르겠음·무응답을 모두 보존합니다. 가상 표본의 통과율을 1만 명의 반응으로 환산하지 않습니다. 운영 계측이나 실제 결제·배포는 이번 작업에서 실행하지 않았습니다.</p>
<h2>20명 실제 생성 예시</h2><p>다음은 가상 표본에서 생성한 첫 핵심 풀이입니다. 설명이 납득되는지, 내 고민과 연결되는지 직접 비교할 수 있습니다.</p>{cards}
<script>document.getElementById('filter').addEventListener('input',e=>document.querySelectorAll('#risks tbody tr').forEach(r=>r.hidden=!r.textContent.includes(e.target.value)));</script></html>'''
    (OUT/'검토결과.html').write_text(body,'utf-8')
    print(json.dumps({'reports':audit['completed'],'risks':len(risks),'below_95_individual':low,'browser':bool(browser)},ensure_ascii=False))


if __name__=='__main__':main()
