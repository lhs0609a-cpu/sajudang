"""Keep editorial judgments separate from functional evidence and measurements."""
from pathlib import Path
from datetime import datetime, timezone
import json
from html import escape

root=Path(__file__).resolve().parents[1]
out=root/'output/reason-depth-20261013'
samples=json.loads((out/'live-samples.json').read_text(encoding='utf-8'))
browser=json.loads((out/'integrated-self-browser.json').read_text(encoding='utf-8'))
live=json.loads((out/'production-integrated-check.json').read_text(encoding='utf-8'))
manifest=json.loads((out/'release-manifest.json').read_text(encoding='utf-8'))
runtime=json.loads((out/'runtime-fingerprint.json').read_text(encoding='utf-8'))
assert len(samples)==15 and {s['version'] for s in samples}=={'rule-reading-v27-reason-depth'}
assert live['teaser_version']=='rule-teaser-v20-reason-depth'
assert runtime['fingerprint']==manifest['fingerprint']
assert runtime['first_version']==live['teaser_version']
assert not browser['errors'] and [c['width'] for c in browser['checks']]==[320,390,1366]
previous=json.loads((root/'output/quality-score-v26-20261013/scores.json').read_text(encoding='utf-8'))
criteria=[
 ('인물의 선명함',20,17,18,'답변별 동기·관계·강점이 선명해졌습니다. 첫풀이는 여전히 하나의 핵심 갈등에 설명이 집중됩니다.'),
 ('입력 정보의 종합',20,17,18,'사주 조합·MBTI·선택한 이유·고민을 연결했습니다. 돈 고민은 40개로 세분화했지만 다른 고민의 연결은 상대적으로 넓습니다.'),
 ('새로운 자기이해',15,13,14,'무료 각 장을 새로 작성해 관계에서의 오해와 강점의 경계를 추가했습니다. 일부 공통 성찰 문장은 개인별 발견보다 읽는 방법의 설명에 가깝습니다.'),
 ('충분한 해석 분량',15,15,15,'첫풀이 3장과 무료 하단 6장의 충분한 분량을 유지했습니다. 확인한 범위에서 첫풀이 본문을 재사용한 무료 핵심 문단은 없습니다.'),
 ('전체 전개와 연결',10,9,9,'선택한 답이 하단 전체로 이어지고 공통 해석이 이를 뒤집던 문제를 제거했습니다. 첫풀이의 긴 세 번째 장은 핵심 질문과 설명의 집중도를 더 높일 여지가 있습니다.'),
 ('쉽고 구체적인 표현',10,9,9,'실제 수정과 평가 걱정, 요청받은 도움과 쓸모에 대한 부담을 분리했습니다. 일부 기준·범위·조건이라는 표현은 여전히 추상적입니다.'),
 ('해석의 정직함',5,4,5,'선택하지 않은 동기를 본문에 다시 붙이지 않으며 실제 제약을 성격의 문제로 바꾸지 않습니다. 첫풀이의 단정적으로 들리는 제목은 아직 경험으로 확인하기 전의 제안입니다.'),
 ('다음 단계의 가치',5,4,4,'유료 후속 내용에서 무료 문단을 복사하던 부분을 제거했습니다. 조건 변화·협의 범위·예외를 추가로 해석하지만 결제를 강하게 권할 차별성에는 여지가 있습니다.'),
]
reuse=[]
for sample in samples:
    first=' '.join(sample['first'])
    for branch,chapters in sample['reading']['narrative']['branches'].items():
        paragraphs=[p for chapter in chapters.values() for p in chapter]
        duplicate=[p for p in paragraphs if p in first]
        assert not duplicate
        reuse.append(dict(birth=sample['birth'],concern=sample['concern'],mbti=sample['mbti'],branch=branch,total=len(paragraphs),reused=len(duplicate)))
first_total=sum(samples[0]['first_chars'])
free_total=sum(len(t) for t in browser['checks'][0]['reasonB'].values())
scores=dict(checked_at_utc=datetime.now(timezone.utc).isoformat(),
    evaluation_kind='editorial_product_quality_not_conversion_or_personality_accuracy',
    criteria=[dict(name=r[0],weight=r[1],first=r[2],free=r[3],reason=r[4]) for r in criteria],
    first=sum(r[2] for r in criteria),free=sum(r[3] for r in criteria),
    previous_first=previous['first'],previous_free=previous['free'],target=95,target_met=False,
    first_chars=first_total,free_lower_chars=free_total,
    reuse_scope='15 live samples x A/B; five core free chapters; excludes periods, UI controls, headings and supplemental disclosures',
    reuse=reuse,related_tests=180,final_targeted_tests=30,actual_payment_executed=False,conversion_rate_measured=False)
assert scores['first']==88 and scores['free']==92
(out/'scores.json').write_text(json.dumps(scores,ensure_ascii=False,indent=2),encoding='utf-8')
rows=''.join('<tr>'+''.join('<td>'+escape(str(v))+'</td>' for v in row)+'</tr>' for row in criteria)
data=json.dumps(samples,ensure_ascii=False).replace('<','\\u003c')
old_quote='보여주는 것 자체가 두렵다고 덧붙이지 않겠습니다. → 덜 준비된 모습을 보이고 싶지 않은 마음이 함께 움직이는 쪽입니다.'
new_a=samples[0]['reading']['narrative']['branches']['a']['value'][0]
new_b=samples[0]['reading']['narrative']['branches']['b']['value'][0]
html=f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>첫풀이·무료풀이 재설계와 품질 재평가</title>
<style>body{{margin:40px auto;max-width:1100px;padding:0 22px;background:#faf8f1;color:#203b2c;font:17px/1.85 system-ui}}h1,h2,h3{{line-height:1.5}}.score{{font-size:27px;font-weight:700}}table{{border-collapse:collapse;background:white;width:100%}}td,th{{padding:12px;border:1px solid #c7d0c9;text-align:left}}blockquote,article{{margin:20px 0;padding:22px;background:white;border:1px solid #d1d7ce;border-radius:12px}}select,button{{font:inherit;padding:10px;margin:5px 0;max-width:100%}}small{{color:#596b60}}.table{{overflow-x:auto}}.reading p{{white-space:pre-wrap}}a{{color:#215d43}}img{{max-width:390px;width:100%}}</style></head><body>
<h1>첫풀이·무료풀이 재설계 후 재평가</h1><p class="score">첫풀이 80 → 88점 · 무료풀이 82 → 92점</p>
<p>2026-10-13 운영 배포본 기준입니다. 기존 8개 항목과 배점을 유지한 편집 평가이며, 95점 목표에는 아직 미달합니다. 테스트 통과율이나 전환율을 점수로 바꾸지 않았습니다.</p>
<p><a href="https://saju.megaload.co.kr">운영 사이트</a> · <a href="scores.json">점수와 측정 데이터</a> · <a href="release-manifest.json">배포 기록</a></p>
<h2>이번에 바꾼 내용</h2><ul><li>20가지 사주 조합 × 두 답변에 맞춰 40개 해석, 총 160개 핵심 문단을 작성했습니다. 내 기준·반응의 흐름·관계·강점을 각각 다룹니다.</li><li>돈 고민과 연결되는 설명도 40개를 따로 작성했습니다. 같은 월급 고민이라도 고른 이유에 따라 해석이 달라집니다.</li><li>첫풀이와 무료 핵심 본문의 완전 일치 문단을 제거했습니다. 추가 고민의 상세 설명도 첫풀이와 무료에서 그대로 반복하지 않도록 바꿨습니다.</li><li>선택한 답 뒤에 공통 동기를 다시 붙이던 구조를 제거했습니다. 화면 상단에서도 선택 전의 해석을 반복하지 않습니다.</li><li>유료 후속 해석에서 무료 본문을 재인쇄하던 부분을 없애고, 조건이 달라질 때의 해석·합의할 범위·예외를 다루도록 바꿨습니다.</li></ul>
<h2>답변 충돌의 수정 예</h2><p>이전에는 실제 수정할 부분이 있다고 골라도 아래 두 해석이 이어졌습니다.</p><blockquote>{escape(old_quote)}</blockquote>
<p>지금은 고른 이유별로 본문이 갈립니다.</p><blockquote><strong>실제로 고칠 부분이 있을 때</strong><p>{escape(new_a)}</p></blockquote><blockquote><strong>부족하게 보일까 걱정될 때</strong><p>{escape(new_b)}</p></blockquote>
<h2>동일 기준 재채점</h2><div class="table"><table><thead><tr><th>항목</th><th>배점</th><th>첫풀이</th><th>무료풀이</th><th>판정 근거와 남은 감점</th></tr></thead><tbody>{rows}</tbody></table></div>
<h2>확인한 사실</h2><ul><li>새로 받은 운영 표본 15개 × A/B 2개, 총 30개 분기의 핵심 5장을 대조했습니다. 이전 대표 표본의 첫풀이 재사용은 21개 중 10개였고, 이번 각 분기에서는 15개 중 0개입니다. 문단 전체의 정확한 일치를 검사한 결과이며 의미 중복이 전혀 없다는 뜻은 아닙니다.</li><li>대표 표본의 첫풀이 3장 합계는 {first_total:,}자입니다. 추가 고민을 입력한 브라우저 표본의 무료 하단 6장은 {free_total:,}자입니다. 동일 조건에서 변화량을 비교한 수치가 아니라 각 표본의 현재 분량입니다.</li><li>관련 테스트 180개 통과, 마지막 중복·캐시 수정은 관련 테스트 30개로 재검증했습니다. 타입 검사와 웹 빌드도 통과했습니다.</li><li>운영 화면 320·390·1366px에서 하단 6장 변경, MBTI 변경, 답변 유지, 해석 거절, 결제 화면 연결을 확인했습니다.</li><li>첫풀이 9개 조건의 응답과 캐시, 선택한 이유 18개 조건의 후속 미리보기가 최종 배포 소스와 일치했습니다. 운영 API 소스 지문도 일치합니다.</li></ul>
<p><small>실제 결제를 실행하거나 구매 전환율을 측정하지 않았습니다. 표본은 합성 입력이며 실제 이용자가 자신을 얼마나 정확히 이해했다고 느끼는지 측정한 조사도 아닙니다.</small></p>
<h2>95점에 남은 차이</h2><p>첫풀이에는 하나의 핵심 갈등을 여러 각도에서 되짚는 비중이 아직 큽니다. 무료풀이에는 개인별 해석 사이에 공통 MBTI 설명과 성찰 방법이 남아 있습니다. 돈 외 고민의 연결도 이번에 세분화한 돈 설명만큼 촘촘하지 않습니다. 이러한 차이를 감점에 반영했습니다.</p>
<h2>실제 운영 문장 비교</h2><label>표본 <select id="sample"></select></label> <label>읽을 부분 <select id="branch"><option value="first">첫풀이 3장</option><option value="a">무료풀이 · 첫 번째 이유</option><option value="b">무료풀이 · 두 번째 이유</option></select></label><div id="reading" class="reading"></div>
<script id="samples" type="application/json">{data}</script><script>
const samples=JSON.parse(document.getElementById('samples').textContent),select=document.getElementById('sample'),branch=document.getElementById('branch'),reading=document.getElementById('reading');
samples.forEach((s,i)=>{{const o=document.createElement('option');o.value=i;o.textContent=s.birth.join('-')+' · '+s.concern+' · '+(s.mbti||'MBTI 미입력');select.append(o)}});
function render(){{const s=samples[Number(select.value)],n=s.reading.narrative;reading.replaceChildren();const rows=branch.value==='first'?s.first.map((t,i)=>[(i+1)+'번째 첫풀이',[t]]):Object.entries(n.branches[branch.value]).map(([k,p])=>[n.titles[k],p]);for(const [title,ps] of rows){{const a=document.createElement('article'),h=document.createElement('h3');h.textContent=title;a.append(h);for(const t of ps){{const p=document.createElement('p');p.textContent=t;a.append(p)}}reading.append(a)}}}}
select.onchange=branch.onchange=render;render();
</script></body></html>'''
(out/'quality-review.html').write_text(html,encoding='utf-8')
manifest.update(production_verified=True,reading_version='rule-reading-v27-reason-depth',first_version=live['teaser_version'],published_url='https://saju.megaload.co.kr')
(out/'release-manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
print(json.dumps(dict(first=scores['first'],free=scores['free'],first_chars=first_total,free_lower_chars=free_total,live_branches=len(reuse),report=str(out/'quality-review.html')),ensure_ascii=False))
