"""Save verified page and interaction evidence without quality-score claims."""
from pathlib import Path
import html,json,shutil,re
ROOT=Path(__file__).resolve().parents[1]
WORK=Path(r'C:\Users\leegu\AppData\Local\sajudang-easy-20261001')
OUT=ROOT/'output/page-clarity-20261002'
QA=WORK/'output/page-clarity-20261002'
browser=json.loads((QA/'final-browser/results.json').read_text('utf8'))
recapture=QA/'capture-recheck/results.json'
if recapture.exists():
    for fixed in json.loads(recapture.read_text('utf8'))['rows']:
        if not fixed.get('screenshot'):continue
        for row in browser['rows']:
            if not row.get('screenshot') and (row['route'],row['width'])==(fixed['route'],fixed['width']):
                name='recapture-'+fixed['screenshot']
                shutil.copy2(QA/'capture-recheck'/fixed['screenshot'],QA/'final-browser'/name)
                row['screenshot']=name
                row['screenshot_rechecked']=True
    (QA/'final-browser/results.json').write_text(json.dumps(browser,ensure_ascii=False,indent=2),'utf8')
journey=json.loads((QA/'journey-fixture/interactive/results.json').read_text('utf8'))
prod=json.loads((QA/'production-smoke.json').read_text('utf8'))
assert browser['complete'] and len(browser['rows'])==86
assert not any(r.get('error') or r['geometry']['overflow'] or r['geometry']['broken_images'] for r in browser['rows'])
assert journey['complete'] and len(journey['rows'])==23 and not journey['errors']
assert prod['passed']
for folder in ('final-browser','journey-fixture/interactive'):
    shutil.copytree(QA/folder,OUT/folder,dirs_exist_ok=True)
shutil.copy2(QA/'production-smoke.json',OUT/'production-smoke.json')
for f in ('seed/screen_text.json','seed/shipos_facts.json','apps/web/public/asset-prompts.json'):
    shutil.copy2(WORK/f,ROOT/f)
for f in ('clarity-full-tests.log','clarity-contract-recheck.log','clarity-regression-final.log','clarity-final-checks.log','clarity-snapshot-check.log','clarity-period-check.log','clarity-typecheck.log'):
    shutil.copy2(WORK/f,OUT/f)
changes=json.loads((OUT/'changed-files.json').read_text('utf8'))
changes=sorted(set(changes+['tools/check-clear-production.py','tools/serve-audit-fixtures.py','tools/build-page-clarity-review.py']))
(OUT/'changed-files.json').write_text(json.dumps(changes,ensure_ascii=False,indent=2),'utf8')
rows=''.join(f'<tr><td>{html.escape(r["route"])}</td><td>{r["width"]}px</td><td><a href="final-browser/{r.get("screenshot","results.json")}">{"화면 보기" if r.get("screenshot") else "본문 기록 (캡처 시간 초과)"}</a></td></tr>' for r in browser['rows'])
body='''<!doctype html><html lang="ko"><meta charset="utf-8"><title>전체 페이지 수정 검토 · 성신당</title>
<style>body{max-width:1000px;margin:40px auto;padding:0 20px;background:#f6f4ed;color:#202a22;font:16px/1.75 system-ui}table{border-collapse:collapse;width:100%;background:white}td,th{text-align:left;padding:12px;border-bottom:1px solid #ddd}a{color:#245939}.card{background:white;padding:22px;border-radius:12px;margin:20px 0}img{max-width:100%}</style>
<h1>전체 페이지 수정 검토</h1><p>2026-10-02 · <a href="https://saju.megaload.co.kr">운영 사이트</a>에 배포 완료</p>
<div class="card"><h2>수정 내용</h2><ul>
<li>입력·첫 풀이: 상황을 고르지 않았는데 새 직장이나 집 계약을 가정하던 설명을 수정했습니다.</li>
<li>첫 읽기: 안내 → 생활 예시 하나 → 해볼 일 하나로 정리했습니다. 안내문에는 맞다/아니다를 묻지 않습니다.</li>
<li>상담자·본문: 35가지 선택 상황에 맞춰 질문·예시·행동을 연결하고, 20명 캐릭터 말투를 유지했습니다.</li>
<li>오늘의 풀이·요약: 본문부터 읽고 계산 근거는 펼쳐 보도록 정리했습니다.</li>
<li>무료 풀이·구매: 계산 설명을 행동 순서처럼 나열하던 부분, 부동산 뒤에 업무 질문이 나오던 안내, 같은 문구의 추가 질문을 수정했습니다.</li>
<li>상품·결제: 쉬운 상품 이름과 실제 금액을 버튼에 표시했습니다.</li>
<li>보관함·공유·추천·오류·관리: 비유와 반복 안내를 줄이고, 화면 목적과 다음 행동을 직접 표시했습니다.</li>
<li>답변 저장: 다르다고 답한 뒤 다음 설명이 바뀌어도, 이미 답한 문장이 그대로라면 그 답을 유지합니다.</li>
</ul></div>
<div class="card"><h2>확인한 범위</h2><p>43개 화면 상태 × 모바일 390px·PC 1366px = 86개 화면. 20명 캐릭터의 다음·다름·건너뛰기 흐름 23개. 선택 상황 35가지 × 20명 = 700가지 조합.</p>
<p>운영 API 122건: 출생 시간 있음·없음, 20명 캐릭터의 첫 풀이·본문·요약. 실제 결제는 하지 않았습니다. 유료·보관·관리 화면은 별도 시험 계정과 자료로 확인했습니다.</p>
<p>86개 화면에서 페이지별 오류·가로 넘침·깨진 이미지 없음. 검사 도구의 요청 처리 오류 1건은 원본에 남겼습니다. 별도 환경의 클릭 검사 23개는 오류 없이 통과했습니다. 마지막 화면 캡처가 한 차례 시간 초과되어 해당 사례만 다시 검사했습니다.</p>
<p>전체 회귀 검사 최초 3,814개 통과, 27개 실패, 2개 건너뜀. 바뀐 화면 구조에 맞춘 검사 수정과 에셋·화면 자료 갱신 후 관련 검사를 다시 실행했습니다: 핵심 635개, 관련 회귀 430개, 상황·결제 958개 및 화면 자료 2개, 기간별 풀이 280개 통과. 서로 겹치는 검사이므로 합산하지 않습니다. 타입 검사와 배포 빌드 통과.</p>
<p>이 기록은 문장 품질 점수가 아닙니다. 실제 문장 검토와 기능 검사 결과입니다.</p>
<p><a href="production-smoke.json">운영 확인</a> · <a href="journey-fixture/interactive/results.json">클릭 검사</a> · <a href="final-browser/results.json">화면 본문</a> · <a href="changed-files.json">수정 파일</a></p></div>
<div class="card"><h2>시험 준비를 고른 예</h2><p>근로계약서 대신 ‘최근 틀린 문제 하나를 다시 보고, 왜 틀렸는지 적으시오’로 이어집니다.</p><img src="journey-fixture/interactive/journey-20.png" alt="시험 준비에 맞춘 풍운도령의 설명"></div>
<h2>페이지별 화면</h2><table><thead><tr><th>화면</th><th>너비</th><th>캡처</th></tr></thead><tbody>'''+rows+'''</tbody></table><p>웹 dpl_BA2B5A2osBx8C79zRQFsUa41xi3t · API deployment-01M3X0HYD5GXPMYHKVRSS7A1CZ</p></html>'''
(OUT/'review.html').write_text(body,'utf8')
for target in re.findall(r'(?:href|src)="([^"]+)"',body):
    if not target.startswith('https:'):assert (OUT/target).exists(),target
print(OUT/'review.html')
