from pathlib import Path
from datetime import datetime,timezone
from html import escape
import json
root=Path(__file__).resolve().parents[1];out=root/'output/purchase-rescore-20261016'
old=json.loads((root/'output/purchase-score-20261016/scorecard.json').read_text(encoding='utf-8'))
metrics=json.loads((out/'measurements.json').read_text(encoding='utf-8'))['summary']
live=json.loads((out/'live-generated.json').read_text(encoding='utf-8'))
scores=[[18,17,16,16,18],[17,18,17,17,18],[18,16,16,17,18],[18,16,17,15,18]]
reasons=[
 '고민 연결 문장이 추가되고 일부 조사 오류가 개선됐다. 첫 문장의 장점은 유지되지만 시험의 선택권과 답안 작성 문제 사이의 연결은 약하다. 전체 첫풀이 평균 글자 수는 2674자에서 2743자로 늘어 간결성 점수를 올리지 않았다.',
 '성향별 구분과 작은 행동이 구체화됐고 답변별 변화가 접기 전에도 보인다. 공통 문단과 반복 요약은 줄었지만, 같은 응답과 한계를 여러 장에서 다시 설명하는 구간은 남는다.',
 '편해진 응답의 질문이 20종으로 나뉘고 성향별 실행 순서가 추가됐다. 그러나 저축 고민에 결과물의 완성도와 평가 준비를 연결하거나, 부동산 고민에 계획의 빈틈을 메우는 작업을 붙이는 등 의미 연결이 약한 사례가 남는다.',
 '실제 선택 비용과 후속 실행 내용을 제공하며 무료 본문 재사용은 줄었다. 다만 유료 첫 문단의 문구 다양성이 곧 내용의 고유 가치를 뜻하지 않는다. 주제별 기본 선택지는 공유되며 19,900원을 낼 만큼 개인 상황에 맞는 설명인지에 대한 설득은 더 필요하다.'
]
areas=[]
for prev,values,reason in zip(old['areas'],scores,reasons):
    criteria=dict(zip(prev['criteria'],values));areas.append(dict(name=prev['name'],criteria=criteria,score=sum(values),previous_score=prev['score'],reason=reason))
average=sum(a['score'] for a in areas)/4
card=dict(created_at=datetime.now(timezone.utc).isoformat(),assessment_type=old['assessment_type'],rubric=old['rubric'],
 scope='40 saved generated records remeasured; 20 role pairs next questions and paid execution excerpts reviewed; first card, free excerpt and full paid main chapter reviewed in cases 3, 8, 13; 4 production free reports regenerated. Not a full manual review of every paragraph or a paid transaction.',
 areas=areas,unrounded_composite=average,rounded_composite=int(average+0.5),previous_composite=old['unrounded_composite'],measurement_summary=metrics,live_generated_cases=len(live['records']),
 real_user_quality_score=None,real_user_recognition_score=None,real_user_purchase_intent=None,
 caveats=['Single reviewer judgment; scores are not statistical estimates or measured user ratings.','Exact paragraph matching depends on boundaries; combining a generic sentence with a specific paragraph can lower the common-paragraph metric.','A unique opening may differ by quoted answer or phrasing without a substantively different decision.','Same synthetic sampling limits as previous report apply.'])
assert average==85.25 and len(live['records'])==4
(out/'scorecard.json').write_text(json.dumps(card,ensure_ascii=False,indent=2),encoding='utf-8')
parts=['<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>개선 후 재검수</title><style>body{max-width:920px;margin:40px auto;padding:20px;font:17px/1.8 system-ui;color:#26352c;background:#faf8f0}table{width:100%;border-collapse:collapse}td,th{padding:12px;border-bottom:1px solid #ccc;text-align:left}</style><h1>개선 후 종합 검수: 85점</h1><p>동일한 4개 항목·20개 세부 기준·동일 가중치로 다시 평가했습니다. 평균은 85.25점이며 이전 78.5점보다 6.75점 높습니다. 목표 95점에는 도달하지 못했습니다.</p><p><strong>점수는 실제 글을 읽은 단일 AI 검수자의 판단입니다. 사용자 적중감·구매 의향·전환율을 실측한 점수는 아닙니다.</strong></p><table><tr><th>항목</th><th>이전</th><th>현재</th><th>평가</th></tr>']
for a in areas:parts.append(f'<tr><td>{a["name"]}</td><td>{a["previous_score"]}</td><td>{a["score"]}</td><td>{a["reason"]}</td></tr>')
parts+=['</table><h2>직접 측정한 변화</h2><ul><li>무료 공통 문단 비중: 36.8% → 16.2%</li><li>유료 핵심 장의 무료 문단 재사용: 19.3% → 0.9%</li><li>편해졌다는 응답 20건의 다음 질문: 1종 → 20종</li><li>40건의 유료 첫 문단: 10종 → 40종</li></ul><p>공통 문단은 40건 중 20건 이상에 등장한 40자 이상 동일 문단의 글자 비중입니다. 문단을 합친 영향도 있으므로 의미상의 반복이 같은 비율로 줄었다는 뜻은 아닙니다. 첫 문단의 문구가 다르다는 사실도 조언이 모두 다르다는 뜻은 아닙니다.</p><h2>95점을 주지 않은 구체적인 이유</h2><p>저축 사례에서는 “수입은 있었지만 월말에 남는 돈이 적은 때”에 “완료 기준을 정해 작은 결과를 만든 뒤 실제 피드백이나 확인 가능한 결과에 노출합니다”라는 조언이 이어집니다. 저축 행동과 결과물 평가 사이의 연결을 독자가 직접 메워야 합니다.</p><p>시험 사례에서도 시간·선택권을 지키는 기준과 혼자 답안을 쓰는 방법을 연결하지만, 왜 그 기준이 현재의 공부 문제를 설명하는지는 충분히 확인되지 않았습니다.</p><h2>세부 점수</h2>']
for a in areas:parts.append('<p>'+escape(a['name'])+': '+escape(', '.join(f'{k} {v}/20' for k,v in a['criteria'].items()))+'</p>')
parts+=['<h2>검토 범위</h2><p>저장된 생성 글 40건의 수치를 다시 계산했습니다. 20가지 성향 조합의 후속 질문과 실행 문단을 읽었고, 사례 3·8·13의 첫 카드·무료 발췌·유료 핵심 장 전체를 읽었습니다. 운영 사이트에서 무료 응답 4건을 새로 생성했습니다. 모든 글의 모든 문단을 정독하거나 실제 결제를 수행한 검사는 아닙니다.</p><p>표본은 여성·출생 시각 미상·MBTI 미선택인 합성 입력입니다. 전체 이용자나 모든 유료 장을 대표하지 않습니다. 사용자 구매 의향·정확한 적중감은 미측정입니다.</p><p><a href="scorecard.json">전체 채점표</a> · <a href="measurements.json">측정값</a> · <a href="live-generated.json">운영 응답 4건</a></p></html>']
(out/'review.html').write_text(''.join(parts),encoding='utf-8')
print(json.dumps({'scores':{a['name']:a['score'] for a in areas},'composite':average},ensure_ascii=False))
