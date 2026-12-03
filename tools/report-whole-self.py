from pathlib import Path
from html import escape as e
from html.parser import HTMLParser
import json,sys
root=Path(__file__).resolve().parents[1];out=root/'output/whole-self-20261013'
m=json.loads((out/'release-manifest.json').read_text());browser=json.loads((out/'whole-self-browser.json').read_text())
release=json.loads((out/'production-release.json').read_text());contexts=json.loads((out/'production-context-check.json').read_text())
assert release['fingerprint']==contexts['fingerprint']==m['fingerprint']
assert browser['normalFlowAsksMbti'] and not browser['errors'] and len(browser['checks'])==3
assert all(c['allSixChaptersChange'] and c['paymentButtonReady'] and c['oldTablesRemoved'] for c in browser['checks'])
sys.path.insert(0,str(Path(m['release'])/'services/api'))
from engine.self_knowledge_story import STORIES
from engine.self_knowledge import PAIRS
from engine.self_knowledge_mbti import AXES
content=[dict(pair=list(pair),headline=PAIRS[pair][0],a=list(rows[0]),b=list(rows[1])) for pair,rows in STORIES.items()]
(out/'all-lower-chapters.json').write_text(json.dumps(content,ensure_ascii=False,indent=2),encoding='utf-8')
panels=''
for row in content:
    panels+='<details><summary>'+e(row['headline'])+'</summary><div class="grid">'
    for key in ('a','b'):panels+='<section><h3>이유 '+key.upper()+'</h3>'+''.join('<p>'+e(t)+'</p>' for t in row[key])+'</section>'
    panels+='</div></details>'
html='''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>첫풀이부터 결제까지 · 전체 개선 확인</title><style>body{margin:0;background:#f3f0e6;color:#233a2d;font:17px/1.9 system-ui,sans-serif}main{max-width:1060px;margin:auto;padding:40px 24px}h1{font-size:34px;line-height:1.45}h2{margin-top:48px}h3{line-height:1.6}a{color:#265d47}table{border-collapse:collapse;width:100%;background:white}td,th{border:1px solid #c4ccba;padding:14px;text-align:left}.grid{display:grid;grid-template-columns:1fr 1fr;gap:24px}section,details{background:#fffdf6;padding:22px;border-radius:12px;margin:18px 0}summary{font-weight:700;cursor:pointer}img{width:100%;max-width:390px;border-radius:12px}code{overflow-wrap:anywhere}small{color:#526343}@media(max-width:700px){.grid{grid-template-columns:1fr}h1{font-size:28px}}</style><main>
<p>2026-10-13 · 풍운도령 운영 배포 확인</p><h1>위 카드에서 끝나던 풀이를<br>아래 본문과 결제 화면까지 연결했습니다.</h1>
<p><a href="https://saju.megaload.co.kr">운영 사이트</a> · <a href="release-manifest.json">배포 원본</a> · <a href="whole-self-browser.json">실제 브라우저 검증</a> · <a href="production-release.json">운영 API·결제 접근 검증</a></p>
<h2>실제로 달라진 범위</h2><table><tr><th>구간</th><th>이번 구현</th></tr><tr><td>입력</td><td>태어난 시간 다음에 MBTI를 묻습니다. 16가지 선택과 모름을 제공하며 무료풀이에서도 수정할 수 있습니다.</td></tr><tr><td>첫풀이 세 장</td><td>사주에서 읽은 행동·동기·구분 질문에 입력한 MBTI의 비교 문장을 반영합니다.</td></tr><tr><td>아래 전체 본문</td><td>중요한 가치, 반복 반응, 관계, 강점과 부담, MBTI 비교, 시기와 나의 여섯 장으로 구성합니다. 이전 역할 비교표·업무 과제·중복 사례를 무료 본문에서 제거했습니다.</td></tr><tr><td>답의 반영</td><td>이유 A/B를 바꾸면 여섯 장 모두에서 관련 내용이 달라집니다. 거절한 해석은 아래 장에서도 보류합니다.</td></tr><tr><td>MBTI의 반영</td><td>입력한 성향을 관련 네 장에서 비교합니다. 사주 계산과 기존 응답은 유지합니다.</td></tr><tr><td>결제 전 연결</td><td>내가 남긴 질문과 MBTI가 결제 화면에 이어집니다. 유료 미리보기는 안내문 대신 실제 해석 문장을 보여줍니다. 가격·환불 조건과 활성화된 결제 버튼까지 확인했습니다.</td></tr></table>
<h2>같은 사주와 답, MBTI를 바꿨을 때</h2><p>실제 브라우저에서 INFP → ESTJ로 변경했습니다. 아래는 상단 카드가 아닌 ‘관계에서 달라지는 나’ 장입니다.</p><div class="grid"><section><h3>INFP를 선택했을 때</h3><img src="390-relationship-infp.png" alt="INFP가 관계 해석에 반영된 실제 화면"></section><section><h3>ESTJ로 바꿨을 때</h3><img src="390-relationship-estj.png" alt="ESTJ로 바꾸자 관계 해석도 달라진 실제 화면"></section></div>
<h2>첫풀이와 결제 화면</h2><div class="grid"><section><h3>첫풀이부터 MBTI 반영</h3><img src="390-first-mbti.png" alt="MBTI를 포함한 실제 첫풀이"></section><section><h3>내 질문이 이어지는 결제 화면</h3><img src="390-checkout.png" alt="내 질문과 성향이 유지되는 결제 화면"></section></div>
<h2>검증한 내용과 한계</h2><p>320·390·1366px에서 전체 장의 답변 변화, 네 장의 MBTI 변화, 옛 표 제거, 첫풀이의 MBTI 반영, 답 복원, 거절 전파, 보고서 화면 연결, 제목 색 대비, 결제 버튼 준비 상태를 확인했습니다. 운영 API는 26개 보고서 조건 및 27개 생년월일·고민 조합에서 배포 원본과 비교했고 서버 소스 지문도 확인했습니다.</p><p>실제 금액을 결제하지 않았으며 카드 승인·결제 성공 콜백을 이번 작업에서 실행한 것은 아닙니다. 결제 전환율 상승과 이용자의 공감도 역시 아직 측정 결과가 없습니다.</p><p>이번 개선은 직접 작성한 20가지 성향 조합과 이유별 설명을 사용합니다. MBTI는 본인이 선택한 선호를 비교하는 정보이고, 입력한 메모를 자동 분석하지 않습니다. 유형이나 사주를 실제 경험을 확인한 진단처럼 사용하지 않습니다. 유료 본문 전체를 사용자의 선택형 응답에 맞춰 새로 생성하는 기능을 약속하지 않습니다.</p>
<h2>아래 본문 전체 문장 확인</h2><p>20개 조합 × 두 이유에 대해 반복 반응·관계·강점의 설명 120개와 다음 질문 40개를 작성했습니다. 제목을 펼치면 문장을 직접 검토할 수 있습니다.</p>'''+panels+'<p><small>배포 지문 <code>'+e(m['fingerprint'])+'</code></small></p></main></html>'
(out/'design-and-validation.html').write_text(html,encoding='utf-8')
class Links(HTMLParser):
    def handle_starttag(self,tag,attrs):
        for k,v in attrs:
            if k in ('src','href') and not v.startswith(('https:','#')):assert (out/v).is_file(),v
Links().feed(html)
assert '�' not in html
print('Checked and saved design-and-validation.html and all-lower-chapters.json')
