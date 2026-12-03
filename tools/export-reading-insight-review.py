"""Human review: actual before/after prose, not a synthetic quality score."""
import json
import re
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/reading-journey-v6'
def data(edition):
    page=(ROOT/f'output/reading-journey-{edition}/review.html').read_text('utf-8')
    return json.loads(re.search(r'<script id="data" type="application/json">(.*?)</script>',page,re.S)[1])

old={(x['lens'],x['case']):x for x in data('v5')}
new=data('v6')
rows=[]
for item in new:
    prior=old[(item['lens'],item['case'])]
    before=next(c for c in prior['cuts'] if c['id']=='spine_depth')
    after=next(c for c in item['cuts'] if c['id']=='spine_depth')
    rows.append({'lens':item['lens'],'name':item['name'],'case':item['case'],
                 'before':before['html'].split('<details')[0],
                 'after':after['html'].split('<details')[0]})

page='''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>사주당 · 같은 사주, 바뀐 설명</title>
<style>*{box-sizing:border-box}body{margin:0;background:#f4f1e9;color:#233c31;font:16px/1.85 system-ui}header{background:#203d30;color:#fff9e9;padding:40px max(24px,calc((100vw - 1240px)/2))}h1{font-size:clamp(30px,4vw,48px);line-height:1.4}main{max-width:1240px;margin:auto;padding:24px}select{font:inherit;max-width:100%;padding:10px;border:1px solid #a5b29c;border-radius:8px}label{display:inline-flex;flex-direction:column;margin:0 16px 20px 0;gap:6px}.grid{display:grid;grid-template-columns:1fr 1fr;gap:24px}article{padding:28px;background:#fffdf8;border:1px solid #d3dccb;border-radius:16px;min-width:0}article>h2{font-size:15px;letter-spacing:.12em;color:#816338}h3{font-size:17px;margin:26px 0 8px}p{word-break:keep-all;overflow-wrap:anywhere}a{color:inherit}header a{color:#e7d39c}.after h3:first-child+p{font-size:22px;font-weight:bold;line-height:1.55}.notes{padding:22px;border-left:3px solid #8c743b;background:#e9efdf;margin:24px 0}li{margin:12px 0}@media(max-width:740px){.grid{grid-template-columns:1fr}article{padding:20px}}</style>
<header><small>READING EDITION V6 · 검토용 합성 사주</small><h1>문장이 다른가보다,<br>무엇을 이해하게 하는가.</h1><p>같은 출생 정보와 같은 상담 답변으로 만든 이전 풀이와 새 풀이입니다.</p><a href="review.html">전체 80개 풀이 읽기</a> · <a href="design.html">바꾼 구조와 검증 범위</a></header>
<main><label>상담자<select id="lens"></select></label><label>출생 입력<select id="birth"></select></label><div class="grid"><article><h2>이전 운영 버전</h2><div id="before"></div></article><article class="after"><h2>새로 구현한 버전</h2><div id="after"></div></article></div><div class="notes"><strong>직접 읽으며 확인할 질문</strong><ul><li>첫 질문만 읽고 무엇을 구분해야 하는지 알 수 있나요?</li><li>예시를 내 경험과 비교할 수 있나요? 겪었다고 단정하는 말은 없나요?</li><li>계산 사실에서 생활의 질문으로 넘어가는 이유가 설명되나요?</li><li>맞지 않는 경우와 오늘 해볼 일이 구체적인가요?</li><li>추가 풀이가 무료와 다른 질문에 답하나요?</li></ul>차별성·테스트 통과는 실제 만족도나 결제율의 증명이 아닙니다. 예시는 개인의 과거를 알아낸 사실이 아닙니다.</div></main>
<script id="data" type="application/json">DATA</script><script>const rows=JSON.parse(document.getElementById('data').textContent),lens=document.getElementById('lens'),birth=document.getElementById('birth');for(const row of rows){if(![...lens.options].some(o=>o.value===row.lens))lens.add(new Option(row.name,row.lens));if(![...birth.options].some(o=>o.value===row.case))birth.add(new Option(row.case,row.case));}function render(){const row=rows.find(r=>r.lens===lens.value&&r.case===birth.value);document.getElementById('before').innerHTML=row.before;document.getElementById('after').innerHTML=row.after;}lens.onchange=render;birth.onchange=render;render();</script></html>'''
(OUT/'before-after.html').write_text(page.replace('DATA',json.dumps(rows,ensure_ascii=False).replace('<','\\u003c')),encoding='utf-8')
(OUT/'design.html').write_text('''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>사주당 · 설명과 구매 여정 개편</title><style>body{max-width:920px;margin:40px auto;padding:24px;background:#f4f1e9;color:#233c31;font:17px/1.9 system-ui}h1{line-height:1.4}h2{margin-top:40px}li{margin:12px 0}a{color:#516d35}table{width:100%;border-collapse:collapse}td,th{border:1px solid #bcc9b2;padding:14px;text-align:left}</style>
<h1>날카로운 질문, 쉬운 설명,<br>실제 답으로 이어지는 구매</h1><p>2026-09-30 · 새 구현 검토본</p>
<h2>진단</h2><p>이전 버전은 숫자를 지운 뒤 문장이 달라지는지를 충분히 검사했지만, 읽은 사람이 무엇을 이해하고 어떤 결정을 할 수 있는지는 충분히 다루지 못했습니다. 역할·배치·조건이라는 추상적인 말이 앞서고, 비슷한 근거와 유보 문장이 여러 단계에 반복됐습니다. 구매 안내도 각 항목이 실제로 답하는 것보다 원인·갈림길·행동이라는 넓은 약속을 반복했습니다.</p>
<h2>새 설명의 구조</h2><ol><li>20명 × 계산 조건 3가지 = 60개 고유한 질문과 생활 예시를 작성했습니다. 예시는 경험을 지어내지 않고 대조할 상황으로 표시합니다.</li><li>겉에 드러난 글자와 속의 성분, 달의 중심 성분에 따라 무엇을 확인할지 달라집니다. 첫 세 상담 답변의 근거 선택과 뒤 두 답변의 행동 우선순위는 유지합니다.</li><li>무료 핵심은 질문 → 예시 → 이유 → 계산 근거 → 다른 경우 → 행동으로 읽습니다. 설명이 틀렸다는 응답은 처음 질문과 예시를 철회합니다.</li><li>추가 풀이에는 아직 말하지 않은 경우와 이미 말했는데 반복되는 경우를 비교하고, 실제 사용할 질문과 선택을 바꿀 기준을 넣었습니다.</li><li>실제 유료 항목에 질문과 제공 범위를 붙여 본문·중간 미리보기·구매 화면이 같은 약속을 이어받게 했습니다. 무료에서 준 행동을 유료에서만 주는 것처럼 안내하던 표현을 없앴습니다.</li></ol>
<h2>페이지 전체</h2><p>고객용 화면의 입력·해석·상담자 선택·무료 요약·결제·결과·보관·일진·추천·공유·이용 안내를 공통 화면 설명으로 연결했습니다. 짧은 제목만 보이고 필요한 사람이 펼쳐 읽습니다. 대문, 상담자 소개, 무료 상세, 구매 미리보기와 추가 분석 결과는 본문도 수정했습니다. 관리자 페이지는 구매 유도 대상에 포함하지 않았습니다.</p>
<h2>추가 분석의 고정값 제거</h2><table><tr><th>종류</th><th>새 동작</th></tr><tr><td>연도별</td><td>실제 연간지와 본인의 출생일 글자·역할 분포를 비교합니다. 범위 끝은 2100년까지 표시합니다.</td></tr><tr><td>월별</td><td>sxtwl의 정확한 절입 시각과 기존 월간 계산식을 사용합니다. 천문 절입 시각과 출생지 경도 보정 기준을 구분해 표시합니다.</td></tr><tr><td>날짜 후보</td><td>요일·월로 만든 임의 점수를 없앴습니다. 입력한 실제 날짜의 일간지와 본인의 사주를 비교하며 순위를 만들지 않습니다.</td></tr><tr><td>궁합</td><td>두 사람의 일간 관계를 양방향으로 계산하고 일지 충·합·반복을 구분합니다. 심층 상품은 공동 비용과 대화 합의 항목을 추가합니다. 새로 입력한 상대 정보는 명식 저장 없이 계산합니다.</td></tr><tr><td>오늘의 풀이</td><td>날짜 글자에서 생활의 질문과 행동으로 이어지는 쉬운 설명을 추가했습니다. 기존 계산과 점수는 변경하지 않았습니다.</td></tr></table>
<h2>검증의 의미</h2><p>계산·입력·거절 응답·잠금·시각 미상·시기 경계·브라우저 동작을 검사합니다. 실제 만족도와 결제율은 운영 사용자 관측 전에는 알 수 없습니다. “모두에게 맞는 말”, 임의 정확도, 급하게 사게 만드는 가짜 마감은 품질 기준에 넣지 않았습니다.</p><p><a href="before-after.html">같은 사주로 전후 비교</a> · <a href="review.html">80개 실제 조립 결과</a></p></html>''',encoding='utf-8')
print(f'Saved before/after review: {len(rows)} matched reports')
