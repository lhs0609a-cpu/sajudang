from pathlib import Path
import ast,json,sys
root=Path(__file__).resolve().parents[1];out=root/'output/plain-free-reading-20261013'
load=lambda name:json.loads((out/name).read_text(encoding='utf-8'))
m=load('release-manifest.json');live=load('production-release.json');context=load('production-context-check.json');browser=load('first-to-free-browser.json');first=load('production-first-checks.json')
sys.path.insert(0,str(root/'services/api'))
from quality_revision import source_fingerprint
assert source_fingerprint(root)==source_fingerprint(m['release'])==m['fingerprint']==context['fingerprint']==live['fingerprint']
assert len(live['reports'])==26 and len(context['contexts'])==27 and len(first['checks'])==11
assert browser['origin']=='https://saju.megaload.co.kr' and len(browser['checks'])==9 and not browser['errors']
def chapters(path):
    tree=ast.parse(path.read_text(encoding='utf-8'))
    return next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='CHAPTERS' for t in n.targets))
old=chapters(Path(m['baseline'])/'services/api/engine/free_reading_editorial.py')
from engine.free_reading_plain import CHAPTERS,SAY
names=dict(salary='급여·평가',money='일의 대가',saving='저축',invest='투자 고민',work='직장',exam='시험',love='연애',people='인간관계',dir='진로',health='휴식',real_estate='집 선택')
rows=[dict(name=names[k],before=list(old[k]),after=list(v),say=SAY[k]) for k,v in CHAPTERS.items()]
assert len(rows)==11 and all(r['before']!=r['after'] for r in rows)
html='''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>무료풀이 쉬운 문장 개편</title><style>body{max-width:1100px;margin:32px auto;padding:0 20px;background:#faf7ef;color:#253b32;font:17px/1.9 system-ui}h1,h2{line-height:1.5}select{font:inherit;padding:8px;max-width:100%}.grid{display:grid;grid-template-columns:1fr 1fr;gap:24px}article{border:1px solid #bdc7b2;border-radius:12px;padding:20px;margin:15px 0}img{width:100%;max-width:390px}a{color:#315e41}@media(max-width:650px){.grid{grid-template-columns:1fr}}</style><h1>무료풀이를 구체적이고 쉬운 말로 바꿨습니다</h1><p>11개 고민의 설명·질문·할 일을 다시 썼습니다. 생활 속 예시와 그대로 바꿔 쓸 말을 함께 제공합니다. 예시는 실제로 겪은 일을 맞혔다고 주장하는 내용이 아닙니다.</p><select id="pick" aria-label="고민 선택"></select><div class="grid"><section><h2>수정 전</h2><div id="before"></div></section><section><h2>수정 후</h2><div id="after"></div><article id="say"></article></section></div><h2>실제 운영 화면</h2><div class="grid"><img src="390-free-reading-reason.png" alt="쉬운 상황 설명"><img src="390-free-reading-choice.png" alt="구체적인 확인 방법"></div><p>관련 테스트와 운영 API의 원고 일치 여부, 3개 화면 크기에서 첫풀이와 무료본문 이동을 확인했습니다. 상세 결과는 <a href="validation.json">검증 기록</a>에 담았습니다.</p><p><a href="https://saju.megaload.co.kr/pay?step=d0">운영 무료풀이</a></p><script>const rows=DATA;const pick=document.querySelector('#pick');rows.forEach((r,i)=>{const o=document.createElement('option');o.value=i;o.textContent=r.name;pick.append(o)});function draw(){const r=rows[pick.value];for(const key of ['before','after']){const box=document.querySelector('#'+key);box.replaceChildren();r[key].forEach(text=>{const a=document.createElement('article');a.textContent=text;box.append(a)})}document.querySelector('#say').textContent=r.say}pick.addEventListener('change',draw);draw();</script></html>'''
(out/'assessment.html').write_text(html.replace('DATA',json.dumps(rows,ensure_ascii=False).replace('<','\\u003c')),encoding='utf-8')
(out/'validation.json').write_text(json.dumps(dict(version=live['version'],fingerprint=m['fingerprint'],rewritten_concerns=11,related_tests_passed=m['related_tests_passed'],live_report_checks=26,live_contexts=27,first_checks=11,browser_journeys=9,answer_arrivals=27,actual_payment_executed=False),indent=2),encoding='utf-8')
assert '\ufffd' not in (out/'assessment.html').read_text(encoding='utf-8')
print('Saved and checked eleven before/after free-reading comparisons.')
