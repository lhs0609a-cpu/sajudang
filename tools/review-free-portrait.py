"""Export synthetic before/after free readings, never customer records."""
from pathlib import Path
from datetime import date
import json,sys,subprocess,os
root=Path(__file__).resolve().parents[1];out=root/'output/free-portrait-20261013'
m=json.loads((out/'release-manifest.json').read_text())
if len(sys.argv)>1:
    sys.path.insert(0,str(Path(sys.argv[1])/'services/api'))
    from engine.calendar import build_chart
    from engine.features import build_features
    from engine.report import build_report
    rows=[]
    cases=[('money',{},'수입'),('money',{'choice':'pay'},'급여'),('money',{'choice3':'keep'},'저축'),('money',{'choice':'invest'},'투자'),('money',{'choice':'estate'},'부동산'),('work',{},'일'),('work',{'choice':'exam'},'시험'),('love',{},'관계'),('people',{},'인간관계'),('dir',{},'진로'),('health',{},'생활·휴식')]
    for year,month,day in [(1993,11,25),(1978,7,31),(1984,4,5),(1990,2,17)]:
        f=build_features(build_chart(year,month,day,None,None,'F',False),as_of=date(2026,10,13))
        for concern,topic,label in cases:
            rep=build_report(f,'synthetic-review','pungun','free',concern,extras={'topic':topic})
            cut=next(c for c in rep['cuts'] if c['id']=='spine_depth')
            rows.append(dict(label=f'{year}-{month}-{day} · {label}',html=cut['reader_html']))
    print(json.dumps(rows,ensure_ascii=True));sys.exit()
datasets=[]
for location in [m['baseline'],m['release']]:
    run=subprocess.run([sys.executable,str(Path(__file__)),location],capture_output=True,text=True,check=True,creationflags=subprocess.CREATE_NO_WINDOW)
    datasets.append(json.loads(run.stdout))
rows=[dict(label=a['label'],before=a['html'],after=b['html']) for a,b in zip(*datasets)]
(out/'free-before-after.json').write_text(json.dumps(rows,ensure_ascii=False),encoding='utf-8')
html='''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>풍운도령 무료풀이 개선 검토</title><style>body{max-width:1200px;margin:32px auto;padding:0 20px;background:#faf6ee;color:#263d35;font:16px/1.9 system-ui}select{padding:12px;max-width:100%;font:inherit}.grid{display:grid;grid-template-columns:1fr 1fr;gap:28px}article{min-width:0;padding:20px;border:1px solid #bdc9b2;border-radius:12px;overflow-wrap:anywhere}h2{font-size:25px;line-height:1.5}h3{font-size:19px}details{margin:20px 0;padding:12px;background:#edf0e3}summary{cursor:pointer}small{display:block}a{color:inherit}@media(max-width:700px){.grid{grid-template-columns:1fr}}</style><h1>풍운도령 무료풀이 · 변경 전후</h1><p>가상 출생 정보 4개 × 고민 11종, 총 44개 비교입니다. 성향 조합별 해석·전환점·예외·자리와 시기 근거를 무료에 통합했습니다. 실제 고객의 결제율이나 만족도를 측정한 자료는 아닙니다.</p><select id="pick" aria-label="비교할 사주와 고민"></select><div class="grid"><section><h2>이전 무료풀이</h2><article id="before"></article></section><section><h2>개선한 무료풀이</h2><article id="after"></article></section></div><script>const rows=DATA;const pick=document.querySelector('#pick');rows.forEach((r,i)=>{const o=document.createElement('option');o.value=i;o.textContent=r.label;pick.append(o)});function draw(){const r=rows[pick.value];document.querySelector('#before').innerHTML=r.before;document.querySelector('#after').innerHTML=r.after}pick.addEventListener('change',draw);draw();</script></html>'''
(out/'review.html').write_text(html.replace('DATA',json.dumps(rows,ensure_ascii=False).replace('<','\\u003c')),encoding='utf-8')
print('44 before/after free reading comparisons saved.')
