from pathlib import Path
from datetime import date
import sys,json
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root/'services/api'))
from engine.calendar import build_chart
from engine.features import build_features
from engine.personal_portrait import select
from engine.rule_reading import analyze
from engine.paid_signature import build
out=root/'output/personal-signature-20261012';out.mkdir(parents=True,exist_ok=True)
charts={}
for year in range(1970,2000):
 for month in (1,4,7,10):
  birth=(year,month,14);f=build_features(build_chart(*birth,None,None,'F',False),as_of=date(2026,10,12))
  q=select(analyze(f,'pungun','love'))
  if q.secondary:charts.setdefault((q.primary,q.secondary),(birth,f))
assert len(charts)==20
topics=[('급여','money',{'choice':'pay'}),('수입','money',{}),('저축','money',{'choice3':'keep'}),('투자 자료','money',{'choice':'invest'}),('주거','money',{'choice':'estate'}),('직장','work',{}),('시험','work',{'choice':'exam'}),('연애','love',{}),('관계','people',{}),('진로','dir',{}),('생활·휴식','health',{})]
rows=[]
for pair,(birth,f) in charts.items():
 for label,concern,topic in topics:
  rows.append(dict(pair=' → '.join(pair),birth=birth,domain=label,reading=build(analyze(f,'pungun',concern,topic))))
(out/'signature-samples.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
page='''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>20개 사주 조합 × 11개 고민 · 실제 출력</title><style>body{max-width:850px;margin:auto;padding:28px 20px;background:#faf6ee;color:#263d35;font:17px/1.9 system-ui}h1,h2{line-height:1.5}select{font:inherit;padding:10px;max-width:100%;margin:8px}article{background:#fffdf7;border:1px solid #bec5b5;border-radius:18px;padding:24px;margin:22px 0}#turn{background:#e8efdf;padding:18px;border-radius:12px}.note{font-size:14px;color:#58604f}summary{cursor:pointer}a{color:#285d42}</style><h1>사주 조합과 고민을 바꿔 읽어보세요</h1><p>실제 계산으로 찾은 합성 출생일 20개와 고민 11개, 총 220개 유료 핵심 풀이입니다. 조합의 순서는 월지 중심·주된 뿌리·천간의 배치로 정합니다. 무작위 문구나 이름으로 차이를 만들지 않습니다.</p><label>고민<select id="domain"></select></label><label>조합<select id="pair"></select></label><p id="birth" class="note"></p><article><h2 id="title"></h2><p id="loop"></p><h3>살려야 할 강점</h3><p id="gift"></p><h3>반복을 끊을 지점</h3><p id="turn"></p><h3>선택한 고민에 적용</h3><p id="application"></p><details><summary>배치에 따른 차이와 해석을 바꿀 기준</summary><p id="placement"></p><h3 id="exception"></h3><p id="alternative"></p></details><p class="note">전통 사주에 근거한 해석 가설입니다. 실제 경험과 다르다면 적용하지 않으며, 구매 만족도를 측정한 결과는 아닙니다.</p></article><p><a href="assessment.html">구현·운영 검증 보고서</a></p><script>const rows=DATA;
for(const key of ['domain','pair']){const el=document.getElementById(key);for(const value of new Set(rows.map(r=>r[key]))){const option=document.createElement('option');option.value=value;option.textContent=value;el.append(option)}el.addEventListener('change',show)}
function show(){const r=rows.find(r=>r.domain===document.getElementById('domain').value&&r.pair===document.getElementById('pair').value);document.getElementById('birth').textContent='합성 출생일 '+r.birth.join('-')+' · 여성 · 시간 미상 · 2026-10-12 기준';for(const key of ['title','loop','gift','turn','application','placement','exception','alternative'])document.getElementById(key).textContent=r.reading[key]}show();</script></html>'''
page=page.replace('DATA',json.dumps(rows,ensure_ascii=False).replace('</','<\\/'))
(out/'signature-review.html').write_text(page,encoding='utf-8')
print('Saved 220 inspectable paid signature outputs across 20 actual natal pairs.')
