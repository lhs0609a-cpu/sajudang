"""Compare the same synthetic inputs; no human quality/conversion score is inferred."""
import gzip,json,hashlib
from html import escape
from pathlib import Path
out=Path('output/specific-reading-20261016')
before=Path('output/reading-retention-20261016/generated')
after=out/'final-generated'
def load(folder):
 rows=[]
 for file in folder.glob('texts-*.jsonl.gz'):
  with gzip.open(file,'rt',encoding='utf-8') as f:rows.extend(json.loads(line) for line in f)
 return sorted(rows,key=lambda r:r['id'])
old,new=load(before),load(after)
assert len(old)==len(new)==200
assert json.loads((before/'population.json').read_text(encoding='utf-8'))==json.loads((after/'population.json').read_text(encoding='utf-8'))
def stats(rows):
 return dict(count=len(rows),headlines=len({r['headline'] for r in rows}),
  grammar_error_rows=sum(any(s in r['free_selected'] for s in ['방식”를','방식”는','방식”가']) for r in rows),
  paid_explanations=len({r['offer']['next_reason'] for r in rows}),
  paid_section_sets=len({tuple(r['offer']['answer_points']) for r in rows}),
  median_first_chars=sorted(len(r['first']) for r in rows)[len(rows)//2],
  median_free_selected_chars=sorted(len(r['free_selected']) for r in rows)[len(rows)//2])
result=dict(before=stats(old),after=stats(new),same_inputs=True,
 tests=dict(regression=150,followup=12,constraint_paths=160),
 browser=json.loads((out/'component-check.json').read_text(encoding='utf-8')),
 build='pending',deployed=False,quality95_verified=False,
 note='문자 수는 접힌 내용을 포함한 서버 출력입니다. 문구 종류 증가가 정확도 증가를 입증하지 않습니다. 알려진 조사 오류 세 패턴만 계수했습니다. 사용자 정확도·결제욕구·이탈 감소는 미측정이며 대표 제목 20종의 한계도 남아 있습니다.')
(out/'comparison.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
samples=[];seen=set()
for row in new:
 if row['topic'] not in seen:seen.add(row['topic']);samples.append(row)
(out/'examples.json').write_text(json.dumps(samples,ensure_ascii=False,indent=2),encoding='utf-8')
html='''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>첫풀이·무료풀이 개편 실제 출력</title><style>body{max-width:900px;margin:32px auto;padding:0 20px;font:17px/1.8 system-ui;background:#faf8f4;color:#29251f}article{padding:24px;background:white;border:1px solid #ddd;margin:24px 0}pre{white-space:pre-wrap;overflow-wrap:anywhere;font:inherit}summary{cursor:pointer}td,th{padding:12px;border-bottom:1px solid #ddd}</style><h1>첫풀이·무료풀이 개편 실제 출력</h1><p>동일한 합성 입력 200건의 이전·이후 결과를 비교했습니다. 첫풀이의 중복 질문을 줄이고, 상황·이유 32개에 추가 해석과 유료 실행 항목을 작성했습니다. 이유와 제약의 조합 160개 경로를 검사했습니다.</p><p>95점 달성이나 실제 결제율 상승을 뜻하지 않습니다. 아직 미배포이며 전체 사이트 E2E 대신 실제 컴포넌트와 합성 입력으로 별도 브라우저 검사를 수행했습니다. 스크린샷에는 검사용 기본 CSS를 사용했습니다.</p><table><tr><th>측정 항목</th><th>이전</th><th>이후</th></tr>'''
for key,label in [('grammar_error_rows','알려진 조사 오류가 있는 출력'),('paid_explanations','서로 다른 유료 연결 설명'),('paid_section_sets','서로 다른 유료 제공 항목 조합'),('median_first_chars','첫풀이 전체 글자 수 중앙값'),('median_free_selected_chars','선택 후 무료 핵심 글자 수 중앙값')]:
 html+=f'<tr><td>{label}</td><td>{result["before"][key]}</td><td>{result["after"][key]}</td></tr>'
html+='</table><p>검사 상태는 comparison.json에 기록했습니다. 대표 제목은 여전히 20종이며, 본문을 읽은 사용자 평가가 추가로 필요합니다.</p>'
for row in samples:
 html+=f'<article><h2>{escape(row["topic"])} · 사례 {row["id"]}</h2>'
 for label,key in [('첫풀이','first'),('답하기 전 무료풀이','free_initial'),('선택 후 무료풀이','free_selected')]:html+=f'<details><summary>{label}</summary><pre>{escape(row[key])}</pre></details>'
 html+=f'<h3>실제로 연결한 유료 안내</h3><pre>{escape(json.dumps(row["offer"],ensure_ascii=False,indent=2))}</pre></article>'
(out/'review.html').write_text(html+'</html>',encoding='utf-8')
print(json.dumps(result,ensure_ascii=False))
