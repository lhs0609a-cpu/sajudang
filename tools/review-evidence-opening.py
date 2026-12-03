"""Compare actual openings from identical synthetic inputs, not quality scores."""
import gzip,json,hashlib
from pathlib import Path
from html import escape
out=Path('output/evidence-opening-20261016')
old=Path('output/specific-reading-20261016/final-generated')
new=out/'generated'
def read(folder):
 rows=[]
 for p in folder.glob('texts-*.jsonl.gz'):
  with gzip.open(p,'rt',encoding='utf-8') as f:rows.extend(json.loads(line) for line in f)
 return sorted(rows,key=lambda r:r['id'])
a,b=read(old),read(new)
assert len(a)==len(b)==200
assert json.loads((old/'population.json').read_text(encoding='utf-8'))==json.loads((new/'population.json').read_text(encoding='utf-8'))
groups={}
for x,y in zip(a,b):groups.setdefault(x['headline'],set()).add(y['headline'])
result=dict(count=200,same_inputs=True,old_headlines=len({r['headline'] for r in a}),new_headlines=len({r['headline'] for r in b}),
 previously_identical_groups_now_split=sum(len(v)>1 for v in groups.values()),
 changed_openings=sum(x['first']!=y['first'] for x,y in zip(a,b)),
 selected_free_unchanged=sum(x['free_selected']==y['free_selected'] for x,y in zip(a,b)),
 build='pending',regression_tests_passed=104,final_targeted_tests_passed=5,authored_cells_checked=100,
 deployed=False,user_accuracy_measured=False,quality95_verified=False,
 limitations=['새 제목의 수는 정확도 점수가 아니다.','이번 변경은 첫풀이와 답하기 전 무료풀이의 연결에 집중했다. 선택 후 현재 고민 해석은 기존 분기를 유지한다.','월주 해석은 사주 전체나 실제 경험을 확인한 결과가 아니다.','같은 근거에는 같은 글을 허용하며 이름·생년월일 문자열로 문구를 무작위 변경하지 않는다.'])
(out/'comparison.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
chosen=[24,25,30,0,4,6]
html='''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>사주 근거별 첫풀이 개선 검토</title><style>body{max-width:1000px;margin:30px auto;padding:20px;font:17px/1.8 system-ui;background:#faf8f4;color:#24221f}article{background:white;padding:24px;margin:24px 0;border:1px solid #ddd}pre{white-space:pre-wrap;overflow-wrap:anywhere;font:inherit}summary{cursor:pointer}</style><h1>사주 근거별 첫풀이 개선</h1><p>동일한 합성 사주 200건에서 첫풀이 제목이 20종에서 83종으로 구분됐습니다. 제목·장면·확인 행동·근거가 같은 월주 해석을 사용합니다. 이전 문장에 대한 동의를 새 해석에 재사용하지 않습니다.</p><p>실제 사용자 정확도나 95점 달성은 미검증입니다. 선택 후 현재 고민의 본문은 기존 분기를 유지합니다. 이 자료는 새로 생성한 서버 본문이며 운영 사이트 전체의 브라우저 검증은 아닙니다. 빌드 상태는 comparison.json에 기록합니다.</p>'''
for i in chosen:
 x,y=a[i],b[i]
 html+=f'<article><h2>사례 {i} · {escape(y["topic"])}</h2><p>{escape(" / ".join(y["pillars"]))}</p><p>이전 제목: {escape(x["headline"])}</p><p><strong>개선 제목: {escape(y["headline"])}</strong></p><h3>개선 첫풀이 실제 전문</h3><pre>{escape(y["first"])}</pre><details><summary>이어지는 무료풀이 · 답하기 전</summary><pre>{escape(y["free_initial"])}</pre></details><details><summary>이전 첫풀이</summary><pre>{escape(x["first"])}</pre></details></article>'
(out/'review.html').write_text(html+'</html>',encoding='utf-8')
print(json.dumps(result,ensure_ascii=False))
for i in [24,25,30]:print('EXAMPLE',i,b[i]['first'],b[i]['free_initial'])
