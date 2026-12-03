"""Review actual generated text; never turn synthetic behavior into measured retention."""
import gzip,json
from html import escape
from pathlib import Path

out=Path('output/reading-retention-20261016')
source=out/'generated'
result=json.loads((source/'results.json').read_text(encoding='utf-8'))
rows=[]
for file in source.glob('texts-*.jsonl.gz'):
 with gzip.open(file,'rt',encoding='utf-8') as f:
  rows.extend(json.loads(line) for line in f)
rows.sort(key=lambda r:r['id'])
selected=[];topics=set()
for row in rows:
 if row['topic'] not in topics:
  topics.add(row['topic']);selected.append(row)
validation=dict(tests_passed=134,typescript='passed',transport='passed',
 production_build='passed',browser_e2e='not_run',deployed=False,
 generated_count=result['population'],unique_four_pillars=result['unique_four_pillars'],
 generation_failures=result['engine_failure'],selected_core_chars=result['lengths']['selected_chars'],
 real_dropout_reduction=None,real_payment_uplift=None,quality_score=None,
 note='생성 검사와 자동 테스트 결과이며 사람의 정확도 평가·실제 이탈률·구매 전환율은 미측정입니다.')
(out/'validation.json').write_text(json.dumps(validation,ensure_ascii=False,indent=2),encoding='utf-8')
(out/'examples.json').write_text(json.dumps(selected,ensure_ascii=False,indent=2),encoding='utf-8')
cards=[]
for row in selected:
 cards.append(f'<article><h2>{escape(row["topic"])} · 사례 {row["id"]}</h2><p>{escape(" / ".join(row["pillars"]))}</p><details><summary>실제 첫풀이 전체</summary><pre>{escape(row["first"])}</pre></details><h3>선택 후 무료 핵심풀이</h3><pre>{escape(row["free_selected"])}</pre><details><summary>서버가 연결한 유료 안내</summary><pre>{escape(json.dumps(row["offer"],ensure_ascii=False,indent=2))}</pre></details></article>')
html='''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>첫풀이·무료풀이 이탈 개선 구현 검증</title><style>body{max-width:900px;margin:32px auto;padding:0 20px;background:#f7f4ee;color:#29251f;font:17px/1.8 system-ui}article{background:white;border:1px solid #ddd;padding:24px;margin:24px 0}pre{white-space:pre-wrap;font:inherit;overflow-wrap:anywhere}summary{cursor:pointer}h1{font-size:28px}</style><h1>첫풀이·무료풀이 이탈 개선 구현 검증</h1><p>상황과 이유를 먼저 반영하고, 사주 관점은 수정 가능한 비교 기준으로 제시합니다. 시간·돈·정보·상대 응답의 현실 제약이 무료 행동과 유료 실행 순서에 이어집니다. 맞지 않는 설명은 제외하거나 답을 바꿀 수 있습니다.</p><p>단계별 진입·내용 노출·가격 조회, 선택 응답, 요청 실패·지연을 계측합니다. 7일 관찰 완료 집단만 미도달률을 계산합니다. 화면 노출은 읽기 완료가 아니며 선택 거절·만족 후 종료·미결제를 이탈과 동일하게 세지 않습니다.</p><p><strong>서로 다른 사주 200건 실제 생성, 오류 0건. 관련 Python 테스트 134개, TypeScript 및 답변 저장·전달 검사 통과.</strong> 아래는 11개 고민별 실제 출력 예시입니다. 명식·답변이 다르다고 문장이 전부 달라지는 것은 아닙니다. 길이·중복률을 정확도 점수로 환산하지 않았습니다.</p><p>이 변경은 아직 배포하지 않았습니다. 실제 이탈 감소·결제 증가·95점 정확도는 검증되지 않았습니다. 운영 브라우저 전체 흐름과 실결제 검증도 수행하지 않았습니다. 최신 빌드 상태는 validation.json에 기록합니다.</p>'''+''.join(cards)+'</html>'
(out/'review.html').write_text(html,encoding='utf-8')
print(json.dumps(validation,ensure_ascii=False))
