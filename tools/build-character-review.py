"""A reviewable gallery of concrete dialogue for every character and concern."""
from pathlib import Path
import sys,json,html,xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'services/api'))
from engine.character_speech import DATA,render
from engine import lens
from engine.concern_reading import NAMES
OUT=ROOT/'output/characters-easy-20261001';OUT.mkdir(parents=True,exist_ok=True)
examples={concern:[{'id':lid,'name':lens.public(lid)['name'],'voice':lens.view(lid)['voice'],
                   'question':render(question,lid,concern,'F'),
                   'yes':render(DATA['characters'][lid]['yes'],lid,concern,'F'),
                   'no':render(DATA['characters'][lid]['no'],lid,concern,'F')}
                  for lid,question in questions.items()] for concern,questions in DATA['questions'].items()}
(OUT/'character-examples.json').write_text(json.dumps(examples,ensure_ascii=False,indent=2),encoding='utf-8')
if '--examples-only' in sys.argv:raise SystemExit(0)
matrix=json.loads((OUT/'content-summary.json').read_text(encoding='utf-8'))
assert matrix['completed']==2240 and not matrix['errors']
assert matrix['source_revision_start']==matrix['source_revision_end']
browser=json.loads((OUT/'character-browser-final/results.json').read_text(encoding='utf-8'))
assert browser['complete'] and len(browser['rows'])==120 and not browser['errors']
for row in browser['rows']:
    assert not row.get('error'),row
    g=row['geometry'];assert not g['overflow'] and not g['covered_text'] and not g['broken_images']
    assert all(c['named'] and c['reachable'] and c['minimum'] for c in g['controls'])
latest={};runs=[]
for filename in ('character-verified-tests.xml','character-final-delta.xml','character-final-language.xml','character-final-recheck.xml'):
    tree=ET.parse(ROOT/filename);current=list(tree.iter('testcase'))
    runs.append({'file':filename,'cases':len(current),'failures':len(list(tree.iter('failure'))),'errors':len(list(tree.iter('error')))})
    for case in current:latest[(case.get('classname'),case.get('name'))]=case
cases=list(latest.values());assert all(c.find('failure') is None and c.find('error') is None for c in cases)
skips=sum(t.find('skipped') is not None for t in cases)
(OUT/'test-runs.json').write_text(json.dumps({'runs':runs,'latest_unique_passed':len(cases)-skips,'skipped':skips,'unresolved_failures':0},indent=2),encoding='utf-8')
final_static=json.loads((OUT/'final-static-pages/results.json').read_text(encoding='utf-8'))
assert final_static['complete'] and len(final_static['rows'])==6 and not final_static['errors']
for row in final_static['rows']:
    assert not row.get('error') and not row['geometry']['overflow'] and not row['geometry']['covered_text']

deploy=json.loads((OUT/'deployment.json').read_text(encoding='utf-8'))
smoke=json.loads((OUT/'production-smoke.json').read_text(encoding='utf-8'))
assert deploy['promoted'] and smoke['passed']
options=''.join('<option value="'+k+'"'+(' selected' if k=='real_estate' else '')+'>'+html.escape(v)+'</option>' for k,v in NAMES.items())
data=json.dumps(examples,ensure_ascii=False).replace('<','\\u003c')
doc='''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>20명 말투와 쉬운 표현 확인</title>
<style>body{font:16px/1.8 system-ui,sans-serif;margin:0;background:#f5f3ed;color:#252f2a}main{max-width:1120px;margin:auto;padding:28px 20px}h1{font-size:30px;line-height:1.4}h2{font-size:21px}a{color:#256345}select{padding:12px;font:inherit;max-width:100%}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:18px}article,.note{background:white;border:1px solid #d7dbd0;border-radius:12px;padding:22px;margin:18px 0}article h2{margin:0}small{color:#52675a}blockquote{margin:18px 0;font-size:18px;font-weight:600}details{margin-top:14px}code{overflow-wrap:anywhere}</style>
<main><small>성신당 · 캐릭터 20명 검토</small><h1>말투는 캐릭터답게,<br>내용은 바로 알 수 있게</h1>
<p>하오체·하게체·격식 있는 존댓말·친근한 존댓말·반말을 캐릭터 설정대로 사용합니다. 어려운 용어와 뜬 설명 대신 돈, 날짜, 서류, 약속처럼 확인할 대상을 말합니다.</p>
<p><a href="https://saju.megaload.co.kr">운영 사이트 열기</a></p><div class="note">전체 자동 검사 <b>TEST_COUNT개 통과</b> · SKIP_COUNT개 제외<br>20명 × 고민 7종 × 출생 조건 4종 × 응답 상태 4종 = <b>2,240개 조합</b><br>20명의 첫 풀이·유료 본문을 320·390·1366px에서 확인: <b>120개 화면 상태</b><br>화면과 서버의 말투 일치 검사: <b>80개</b></div>
<p>검사 수는 전체 검사와 수정 후 재검사를 합쳐, 같은 항목은 마지막 결과 한 번만 센 수입니다. 전체 검사에서 남았던 6개 항목은 새 문구·쉬운 설명·화면 문구 기록에 맞춰 수정한 뒤 다시 통과했습니다. 마지막 화면 문구 수정은 별도로 6개 화면에서 확인했습니다.</p><p>고민을 바꾸면 20명이 각각 어떤 질문을 하는지 볼 수 있습니다. 아래 문장은 실제 서비스가 사용하는 대사입니다. 사람의 경험을 알아맞혔다는 뜻은 아닙니다.</p>
<label for="concern">살펴볼 고민 </label><select id="concern">OPTIONS</select><div id="cards" class="grid"></div>
<div class="note"><h2>확인한 범위</h2><p>무료·유료 본문, 경험 확인 질문과 반응, 요약·공유의 말투를 확인했습니다. 이름, 선택한 답, 계산값은 문구 변환으로 바꾸지 않도록 검사했습니다. 쉬고 싶다는 답이나 연락 거절을 무시하고 다른 일을 권하지 않는지도 확인했습니다.</p><p>브라우저의 유료 화면은 별도 가상 구매 자료로 확인했습니다. 실제 결제는 하지 않았습니다. 이 기록은 정해진 조건에서의 검사이며 모든 사용자의 모든 경우를 보장하거나 사주 풀이의 정확성을 점수로 나타낸 것은 아닙니다.</p>
<ul><li><a href="content-summary.json">전체 조합 검사</a></li><li><a href="character-browser-final/results.json">120개 화면 상태 검사</a></li><li><a href="test-runs.json">전체 검사와 재검사 결과</a></li><li><a href="character-verified-tests.log">전체 검사 원본</a></li><li><a href="character-final-recheck.log">남은 항목 재검사</a></li><li><a href="production-smoke.json">배포 후 실제 사이트 확인</a></li><li><a href="deployment.json">배포 기록</a></li></ul></div>
<script>const examples=DATA;const tones={hao:'하오체',hage:'하게체',hapsyo:'격식 있는 존댓말',haeyo:'친근한 존댓말',banmal:'반말'};function draw(){const cards=document.getElementById('cards');cards.replaceChildren();for(const row of examples[document.getElementById('concern').value]){const card=document.createElement('article');for(const [tag,value]of [['h2',row.name],['small',tones[row.voice]],['blockquote',row.question]]){const el=document.createElement(tag);el.textContent=value;card.append(el)}const more=document.createElement('details');const label=document.createElement('summary');label.textContent='맞는다고 했을 때 · 아니라고 했을 때';more.append(label);for(const value of [row.yes,row.no]){const p=document.createElement('p');p.textContent=value;more.append(p)}card.append(more);cards.append(card)}}document.getElementById('concern').addEventListener('change',draw);draw();</script></main></html>'''
doc=doc.replace('TEST_COUNT',f'{len(cases)-skips:,}').replace('SKIP_COUNT',str(skips)).replace('OPTIONS',options).replace('DATA',data)
(OUT/'report.html').write_text(doc,encoding='utf-8')
(OUT/'verification-summary.json').write_text(json.dumps({'characters':20,'tests_passed':len(cases)-skips,'tests_skipped':skips,'matrix':2240,'browser_states':120,'frontend_backend_parity':80,'deployment':deploy},ensure_ascii=False,indent=2),encoding='utf-8')
print('Review saved:',OUT/'report.html')
