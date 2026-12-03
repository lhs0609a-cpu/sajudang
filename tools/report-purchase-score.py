from pathlib import Path
from html import escape
from datetime import datetime,timezone
import json
root=Path(__file__).resolve().parents[1];out=root/'output/purchase-score-20261016'
metrics=json.loads((out/'measurements.json').read_text(encoding='utf-8'))['summary']
live=json.loads((out/'live-generated.json').read_text(encoding='utf-8'))
areas=[
 dict(name='첫풀이',criteria={'첫 문장 구체성':18,'읽기 흐름':17,'고민과의 연결':15,'간결성과 문장 완성도':16,'해석 범위의 정직성':18},reason='행동과 속마음의 차이를 구체적으로 제시한다. 다만 투자 고민에 보답 의무, 시험 고민에 선택권 이야기가 먼저 나오는 등 고민 연결에 간격이 있고, 펼친 본문에는 반복과 조사 오류가 남는다.'),
 dict(name='무료풀이',criteria={'해석의 깊이':17,'답변에 따른 차이':15,'새로운 정보의 밀도':14,'적용 가능성':16,'해석 범위의 정직성':18},reason='직접 고른 경험에 따라 최초 해석을 수정하는 점은 좋다. 뒤쪽은 공통 문장이 많고, 실제 경험의 반복 요약이 새로운 발견을 대신하는 구간이 있다.'),
 dict(name='깊은 개인화 설계',criteria={'사용자 답 반영':18,'개인별 고유성':12,'고민별 적합성':14,'구체적 원인 구분':13,'반대 경험 존중':18},reason='선택에 반응하는 기능은 작동한다. 그러나 편해진 응답 20건의 유료 질문이 모두 같으며, 본문이 고른 답을 다시 설명하는 수준에 머무는 구간이 있다. 실제 성격 적중률을 뜻하는 점수가 아니다.'),
 dict(name='결제욕구 설계',criteria={'받을 내용의 명확성':17,'무료에서 유료로 이어지는 질문':14,'유료에서만 얻는 새로움':13,'가격 대비 고유 가치':13,'약속과 본문의 일치':18},reason='선택 비용과 실제 대화문을 보여주고 약속한 항목을 본문에서 제공한다. 그러나 같은 주제의 유료 첫 문장이 같고 무료 본문을 재사용한다. 19,900원을 낼 만큼 나만의 답이라는 설득은 아직 약하다. 실제 구매 의향 점수가 아니다.'),
]
for a in areas:a['score']=sum(a['criteria'].values())
average=sum(a['score'] for a in areas)/len(areas)
card=dict(created_at=datetime.now(timezone.utc).isoformat(),assessment_type='Single AI reviewer editorial judgment, not empirical user rating',
 scope='Saved 40 generated records measured; core opening/question/insight excerpts across 20 role pairs reviewed, selected longer passages reviewed; 4 production reports newly generated. No claim to have manually read every paragraph in all 40 records.',
 rubric='Each area has five criteria, 0–20 each; 18–20 strong with minor gaps, 15–17 useful with visible gaps, 12–14 general or weakly connected, below 12 insufficient. These are reviewer-assigned judgments, not a validated psychometric scale. Four areas have equal weight.',
 areas=areas,unrounded_composite=average,rounded_composite=int(average+0.5),measurement_summary=metrics,live_generated_cases=len(live['records']),real_user_quality_score=None,real_user_recognition_score=None,real_user_purchase_intent=None)
(out/'scorecard.json').write_text(json.dumps(card,ensure_ascii=False,indent=2),encoding='utf-8')
html=['<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>첫풀이·무료풀이 검수 결과</title><style>body{max-width:900px;margin:40px auto;padding:20px;font:17px/1.8 system-ui;color:#21372c;background:#faf8f0}table{border-collapse:collapse;width:100%}td,th{padding:12px;border-bottom:1px solid #ccc;text-align:left}section{margin:28px 0}strong{color:#8a4618}</style><h1>종합 검수 79점 / 100점</h1><p><strong>실제 출력물을 보고 매긴 AI 검수점수입니다. 사용자 평가·적중률·구매 의향의 실측값은 아닙니다.</strong> 네 항목 동일 가중치 평균은 78.5점입니다.</p><p>저장된 40건을 전수 수치 분석하고, 20가지 성향 조합의 핵심 도입·질문·해석과 일부 긴 본문을 검수했습니다. 운영 사이트에서도 4건을 새로 생성했습니다. 40건 전체 모든 문단을 정독했다고 주장하지 않습니다.</p><table><tr><th>항목</th><th>점수</th><th>평가</th></tr>']
for a in areas:html.append(f'<tr><td>{a["name"]}</td><td>{a["score"]}</td><td>{a["reason"]}</td></tr>')
html+=['</table><h2>실제로 측정한 수치</h2><ul><li>무료 본문의 공통 문단 비중: 평균 36.8%. 40건 중 20건 이상에 등장하는 40자 이상 동일 문단의 글자 비중입니다. 안내 문장도 포함하므로 모두 불필요한 중복이라는 뜻은 아닙니다.</li><li>유료 핵심 장에서 해당 무료 본문을 그대로 재사용한 문단 비중: 평균 19.3%. 40자 이상 문단 기준이며 전체 유료 상품의 중복률은 아닙니다.</li><li>편해졌다는 응답 20건의 결제 질문: 동일 문장 1종.</li><li>유료 첫 문단: 40건에서 10종. 고민이 같으면 성향과 응답이 달라도 첫 문단이 같습니다.</li><li>약속한 세 항목 제목이 실제 유료 본문에 존재: 40/40건. 제목 존재는 내용의 질이나 만족도를 보장하지 않습니다.</li></ul>',
 '<h2>구체적인 감점 사례</h2><p>시험 고민의 첫 해석은 “좋은 조건이어도, 내 뜻대로 할 수 없으면 마음이 식는 편이지요”인데 유료 예시는 혼자 답안을 쓰는 연습으로 이동합니다. 선택권과 공부 방법 사이의 개인별 연결이 충분히 설명되지 않습니다.</p><p>“편해졌던 조건을 다음에도 지키려면 무엇을 먼저 정해야 할까요?”라는 질문은 모든 편해진 응답에 같습니다. 답을 반영했지만 나만의 다음 질문이라는 힘이 약합니다.</p><p>“그 설명의 근거가 실제로 부족하다는 생각”와, “시점를” 같은 조사 오류도 실제 출력에서 확인했습니다.</p>',
 '<h2>채점 기준</h2><p>각 항목은 5개 기준 × 20점입니다. 18–20점은 큰 결함이 적음, 15–17점은 유용하지만 뚜렷한 빈틈이 있음, 12–14점은 일반적이거나 연결이 약함을 뜻합니다. 점수는 단일 AI 검수자의 판단이며 검증된 사용자 평가 척도가 아닙니다.</p>']
for a in areas:html.append('<p>'+a['name']+': '+', '.join(f'{k} {v}/20' for k,v in a['criteria'].items())+'</p>')
html+=['<h2>측정 범위와 한계</h2><p>합성 여성 프로필·출생 시각 미상·MBTI 미선택 표본입니다. 첫풀이 3개 조각, 무료 spine_depth 장, 유료 concern_pattern 장을 분석했으며 다른 상담사나 모든 사용자 조건을 대표하지 않습니다. 같은 성향에서 a/eases와 b/persists를 함께 바꾸었으므로 이 표본만으로 각 입력의 독립 효과를 측정할 수 없습니다.</p><p>실제 사용자 적중감·구매 의향·전환율은 미측정입니다. 관련 테스트 221개 통과와 화면 동작 확인을 위 품질 점수의 자동 가산점으로 사용하지 않았습니다.</p><p><a href="measurements.json">전수 측정값</a> · <a href="scorecard.json">채점표</a> · <a href="live-generated.json">운영에서 새로 생성한 응답 4건</a></p></html>']
(out/'review.html').write_text(''.join(html),encoding='utf-8')
assert card['rounded_composite']==79 and len(live['records'])==4
print(json.dumps({'scores':{a['name']:a['score'] for a in areas},'composite':average,'report':str(out/'review.html')},ensure_ascii=False))
