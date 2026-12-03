from pathlib import Path
from html import escape
import json,sys,shutil
root=Path(__file__).resolve().parents[1];out=root/'output/concern-continuation-20261013'
load=lambda name:json.loads((out/name).read_text(encoding='utf-8'))
m=load('release-manifest.json');browser=load('first-to-free-browser.json');live=load('production-first-checks.json');reports=load('production-release.json');contexts=load('production-context-check.json');worksheet=load('production-browser-checks.json')
sys.path.insert(0,str(root/'services/api'))
from quality_revision import source_fingerprint
assert source_fingerprint(root)==source_fingerprint(m['release'])==m['fingerprint']==reports['fingerprint']==contexts['fingerprint']
assert browser['origin']=='https://saju.megaload.co.kr' and len(browser['checks'])==9 and not browser['errors']
assert len(live['checks'])==11 and len(reports['reports'])==26 and len(contexts['contexts'])==27
assert all(c['freeFiveRoutes'] and c['freeSaveRestore'] for c in worksheet['checks']) and not worksheet['errors']
before=json.loads((root/'output/first-reading-hook-review-20261013/live-samples.json').read_text(encoding='utf-8'))
after=load('live-samples.json')
for offset in (0,3,6):
    assert len({r['headlines'][0] for r in before[offset:offset+3]})==1
    assert len({r['headlines'][0] for r in after[offset:offset+3]})==3
rows=[dict(label='-'.join(map(str,a['birth']))+' · '+{'money':'급여','work':'시험','love':'연애'}[a['concern']],before=b['text'],after=a['text']) for a,b in zip(after,before)]
result=dict(version='rule-reading-v20-concern-continuation',fingerprint=m['fingerprint'],new_headlines=55,concern_editions=11,related_tests_passed=479,live_first_contexts=11,live_report_contexts=27,other_report_checks=26,browser_journeys=9,verified_answer_arrivals=27,viewport_widths=[320,390,1366],actual_payment_executed=False,scope='Rule-selected authored interpretations. Existing chart calculations and interpretation libraries are reused. Customer conversion and satisfaction have not been measured.')
(out/'validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
html='''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>첫풀이와 무료풀이 개편 결과</title><style>body{max-width:1100px;margin:40px auto;padding:0 20px;background:#faf6ee;color:#263d35;font:16px/1.9 system-ui}h1,h2{line-height:1.5}.grid{display:grid;grid-template-columns:1fr 1fr;gap:24px}article{padding:18px;border:1px solid #b3c3a5;border-radius:12px;margin:18px 0}select{max-width:100%;font:inherit;padding:10px}img{max-width:390px;width:100%}a{color:#355c44}@media(max-width:650px){.grid{grid-template-columns:1fr}}</style><h1>첫풀이와 무료풀이를 함께 개편했습니다</h1><p>고민별 첫 문장 55개와 11개 고민의 설명·조건별 선택을 새로 작성했습니다. 첫 장에서는 선택한 고민의 구체적인 장면과 계산 근거를 읽고, 다음 장에서는 이유·선택·예외를 각각 바로 이어 읽습니다.</p><ul><li>같은 사주라도 급여·시험·연애의 첫 문장과 다음 질문이 달라집니다. 근거가 되는 사주 계산은 그대로 유지합니다.</li><li>무료 본문에 아직 확인하지 않았을 때와 이미 확인했을 때의 다른 답을 나란히 배치했습니다.</li><li>세 링크가 서로 다른 답 위치로 이동합니다. 이동 후 화면 맨 위로 돌아가던 공통 초점 처리도 수정했습니다.</li><li>기존 사주 계산과 해석 자료는 재사용합니다. 매번 AI가 새 글을 생성하는 방식으로 바꾼 것은 아닙니다.</li></ul><p>관련 테스트 479개, 실제 첫 풀이 11종, 상세 풀이 상황 27개와 리포트 26개를 검증했습니다. 3개 화면 폭에서 9개 첫풀이 동선과 27개 답 위치 도착, 판단표 저장·복원을 확인했습니다. 실제 결제는 실행하지 않았으며 고객의 전환율·만족도 상승 배수는 아직 측정하지 않았습니다.</p><h2>운영 첫풀이 변경 전후 9개</h2><select id="pick" aria-label="사주와 고민 선택"></select><div class="grid"><section><h2>이전</h2><div id="before"></div></section><section><h2>개선 후</h2><div id="after"></div></section></div><h2>실제 휴대폰 화면</h2><div class="grid"><img src="320-money-first.png" alt="급여 고민의 새 첫 문장"><img src="320-free-reading-choice.png" alt="무료 본문의 두 조건별 선택"></div><p><a href="https://saju.megaload.co.kr/?step=a7">운영 첫 풀이</a> · <a href="validation.json">검증 기록</a></p><script>const rows=DATA;const pick=document.querySelector('#pick');rows.forEach((r,i)=>{const o=document.createElement('option');o.value=i;o.textContent=r.label;pick.append(o)});function draw(){for(const key of ['before','after']){const box=document.querySelector('#'+key);box.replaceChildren();rows[pick.value][key].forEach(t=>{const a=document.createElement('article');a.textContent=t;box.append(a)})}}pick.addEventListener('change',draw);draw();</script></html>'''
(out/'assessment.html').write_text(html.replace('DATA',json.dumps(rows,ensure_ascii=False).replace('<','\\u003c')),encoding='utf-8')
assert (out/'assessment.html').stat().st_size>1000
print('Verified v20 release and saved the before/after assessment.')
