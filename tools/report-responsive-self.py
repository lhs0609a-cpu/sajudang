"""Save the release evidence and all authored interpretation branches for review."""
from pathlib import Path
from html import escape as e
import json,sys
root=Path(__file__).resolve().parents[1]
out=root/'output/responsive-self-20261013'
m=json.loads((out/'release-manifest.json').read_text())
sys.path.insert(0,str(Path(m['release'])/'services/api'))
from engine.self_knowledge import PAIRS
from engine.self_knowledge_depth import build
browser=json.loads((out/'responsive-self-browser.json').read_text())
contexts=json.loads((out/'production-context-check.json').read_text())
first=json.loads((out/'production-first-checks.json').read_text())
release=json.loads((out/'production-release.json').read_text())
navigation=json.loads((out/'final-anchor-and-migration.json').read_text())
assert len(browser['checks'])==3 and not browser['errors']
assert all(c['bodyChanges'] and c['deepAnswerRestored'] and c['unmatchedReasonsNotSold'] for c in browser['checks'])
assert contexts['server_fingerprint_verified']
assert contexts['fingerprint']==release['fingerprint']==m['fingerprint']
assert release['web_updated'] and navigation['thirdCardTargetsReasonChoice'] and navigation['oldNotePreserved']
assert all(c['exact_match'] for c in first['checks'])
data=[dict(pair=list(pair),headline=row[0],inner=row[1],loop=row[2],depth=build(pair)) for pair,row in PAIRS.items()]
(out/'all-interpretations.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
cards=''
for row in data:
    d=row['depth']
    choices=''.join('<section><h4>'+e(o['label'])+'</h4><p>'+e(o['text'])+'</p></section>' for o in d['options'])
    cards+='<details><summary>'+e(row['headline'])+'</summary><p>'+e(row['inner'])+'</p><h3>'+e(d['title'])+'</h3><p>'+e(d['insight'])+'</p><h3>'+e(d['question'])+'</h3><div class="grid">'+choices+'</div></details>'
validation=dict(version=contexts['version'],fingerprint=contexts['fingerprint'],related_tests_passed=346,guard_tests_passed=26,typecheck=True,production_build=True,live_first_cases=len(first['checks']),live_context_cases=len(contexts['contexts']),browser_widths=[c['width'] for c in browser['checks']],baseline_failures=json.loads((out/'baseline-failures.json').read_text()),conversion_measured=False)
(out/'validation.json').write_text(json.dumps(validation,ensure_ascii=False,indent=2),encoding='utf-8')
html='''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>풍운도령 첫풀이·무료풀이 개선 확인</title><style>
body{margin:0;background:#f4f1e9;color:#183c30;font:17px/1.9 system-ui,sans-serif}main{max-width:1100px;margin:auto;padding:44px 24px}h1{font-size:34px;line-height:1.4}h2{margin-top:52px}h3,h4{line-height:1.6}a{color:#245f4a}p{max-width:900px}.grid{display:grid;grid-template-columns:1fr 1fr;gap:22px}.grid section,details{padding:22px;background:white;border:1px solid #d3dccc;border-radius:12px;margin:16px 0}summary{font-weight:700;cursor:pointer}img{width:100%;max-width:390px;border-radius:12px}table{border-collapse:collapse;width:100%;background:white}td,th{border:1px solid #ccd5c8;padding:14px;text-align:left}code{overflow-wrap:anywhere}small{color:#506958}@media(max-width:700px){.grid{grid-template-columns:1fr}h1{font-size:28px}}
</style><main><p>2026-10-13 · 운영 배포 확인</p><h1>같은 행동도, 내가 고른 이유에 따라<br>다르게 읽는 첫풀이·무료풀이</h1>
<p>핵심은 “나를 안다고 말하는 문장”에서 끝내지 않는 것입니다. 사주가 제안한 모습에 내가 답하고, 그 답으로 더 정확해진 설명과 아직 모르는 부분을 함께 남기도록 구현했습니다.</p>
<p><a href="https://saju.megaload.co.kr">운영 사이트 열기</a> · <a href="validation.json">검증 결과</a> · <a href="release-manifest.json">배포 버전</a></p>
<h2>이전 문제와 이번 변화</h2><table><tr><th>이전 확인된 문제</th><th>이번 구현</th></tr>
<tr><td>첫 장 이후 문장이 일반론에 가까움</td><td>20가지 성향 조합마다 다른 두 번째 해석과 세 번째 질문</td></tr>
<tr><td>답을 바꿔도 본문은 같음</td><td>가까운 이유 A/B를 고르면 서로 다른 본문 40개 중 해당 설명 표시</td></tr>
<tr><td>‘때에 따라’라고 답해도 해석 범위가 같음</td><td>관계·평가·요즘 등 직접 고른 범위로 설명을 좁힘</td></tr>
<tr><td>무료에서 첫풀이 반복</td><td>행동 뒤의 서로 다른 마음을 비교하는 새 해석 제공</td></tr>
<tr><td>어색한 자동 말투·첫 문장 중복</td><td>직접 쓴 문장 보존, 첫 화면의 제목 중복 제거</td></tr>
<tr><td>맞지 않는 답의 처리 부족</td><td>반대 행동·다른 이유·모름을 구분. 해석이나 두 이유가 맞지 않으면 해당 결제 제안 숨김</td></tr></table>
<h2>같은 사람, 다른 이유를 골랐을 때</h2><p>실제 운영 화면에서 같은 생년월일로 선택만 바꿔 확인했습니다. 아래 설명은 선택한 이유에서 이어지며, 사용자가 말하지 않은 사건이나 과거를 추가하지 않습니다.</p><div class="grid"><section><h3>A · 실제 고칠 곳이 남아서</h3><img src="390-reason-a.png" alt="실제 부족한 부분이 걸린다는 답에 대한 풀이"></section><section><h3>B · 나를 부족하게 볼까 봐</h3><img src="390-reason-b.png" alt="결과와 자신에 대한 평가를 함께 느낀다는 답에 대한 풀이"></section></div>
<h2>첫 화면</h2><img src="390-first-self.png" alt="중복을 제거한 첫풀이와 네 가지 답변">
<h2>확인한 범위</h2><p>관련 자동 검증 346개와 단어 필터 검증 26개를 통과했습니다. 타입 검사와 운영 빌드도 통과했습니다. 320·390·1366px에서 이유별 본문 변화, 상황별 설명, 답 변경 시 이전 선택 제거, 새로고침 복원, 첫풀이·무료풀이·보고서의 기록 연결, 저장 차단 시 처리, 가로 넘침을 확인했습니다.</p><p>운영 API 첫풀이 11개 조건과 무료풀이 27개 조건이 배포 원본과 일치합니다. 서버 소스 지문도 확인했습니다. 실제 결제는 실행하지 않았으며, 결제 전 가격·미리보기 연결까지 확인했습니다.</p><p>추가로 실행한 기존 말투 테스트에서 2개 실패가 있었습니다. 두 실패는 이전 운영 소스에서도 동일하게 재현되는 공유 문구 및 practice 계약 문제입니다. 전체 저장소 테스트가 모두 통과했다고 보고하지 않습니다.</p>
<h2>품질 판단과 남은 한계</h2><p>이전의 ‘답을 저장해도 같은 설명’ 문제는 해결했습니다. 다음 장에서 새로운 질문을 만나고, 답에 따라 실제로 다른 설명을 읽는 흐름까지 완성했습니다. 다만 20가지 사주 조합과 직접 작성한 선택형 해석을 쓰는 구조이며, 입력한 메모를 자동 분석하지 않습니다. 메모와 답은 현재 기기에 저장됩니다. 실제 공감도와 결제 전환 상승은 사용자 데이터로 추가 확인해야 합니다.</p>
<h2>전체 20가지 해석 · 40개 답변 본문</h2><p>각 제목을 펼치면 첫 문장, 추가 해석, 구분 질문과 두 답변을 모두 볼 수 있습니다.</p>'''+cards+'<p><small>서버 지문 <code>'+e(m['fingerprint'])+'</code></small></p></main></html>'
(out/'design-and-validation.html').write_text(html,encoding='utf-8')
assert '�' not in html and len(data)==20
print('Saved design-and-validation.html, all-interpretations.json, validation.json')
