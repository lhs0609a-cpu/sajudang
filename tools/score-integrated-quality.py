"""Editorial audit of freshly fetched v26 samples; does not alter the app."""
from pathlib import Path
from datetime import datetime, timezone
import json
from html import escape

out = Path('output/quality-score-v26-20261013')
samples = json.loads((out / 'live-samples.json').read_text(encoding='utf-8'))
previous = json.loads(Path('output/integrated-self-20261013/live-samples.json').read_text(encoding='utf-8'))
assert len(samples) == 15 and samples == previous
criteria = [
    ('인물의 선명함', 20, 16, 17, '핵심 갈등은 선명하다. 다만 한 가지 반응을 여러 장에서 되풀이해 인물의 폭이 좁다.'),
    ('입력 정보의 종합', 20, 15, 16, 'MBTI와 고민은 실제 문장을 바꾼다. 여러 정보를 종합한 결론보다 각각의 문단을 이어 붙인 흔적이 남는다.'),
    ('새로운 자기이해', 15, 12, 13, '행동과 동기를 구분하는 해석은 유용하다. 뒤로 갈수록 처음 듣는 발견의 밀도가 낮아진다.'),
    ('충분한 해석 분량', 15, 14, 14, '분량은 충분하다. 반복과 해석 방법 안내가 포함되어 길이 전체가 새로운 설명은 아니다.'),
    ('전체 전개와 연결', 10, 8, 8, '장 구분과 답변 연결은 작동한다. 첫풀이와 무료풀이 사이의 중복, 선택한 이유와 공통 문단의 충돌이 남는다.'),
    ('쉽고 구체적인 표현', 10, 8, 8, '수정 요청을 자기 평가로 받아들이는 모습 등은 구체적이다. 기준·관점·마음의 비용 같은 추상 표현도 많다.'),
    ('해석의 정직함', 5, 4, 3, '모르는 정보와 반대 답변을 인정한다. 그러나 A 답변에서 배제한 동기를 뒤의 공통 설명이 다시 제시하는 문제가 있다.'),
    ('다음 단계의 가치', 5, 3, 3, '선택한 이유에 맞춘 후속 질문은 개선됐다. 무료에서 얻은 이해와 추가 결제로 얻을 발견의 차이는 아직 강하지 않다.'),
]
reuse = []
for index in [0, 5, 10]:
    sample = samples[index]
    first = ' '.join(sample['first'])
    for branch in ['a', 'b']:
        paragraphs = [p for k in ['value', 'loop', 'relationship', 'strength', 'mbti']
                      for p in sample['reading']['narrative']['branches'][branch][k]]
        reused = [p for p in paragraphs if p in first]
        reuse.append(dict(birth=sample['birth'], branch=branch,
                          total_paragraphs=len(paragraphs), reused_paragraphs=len(reused),
                          total_chars=sum(map(len, paragraphs)), reused_chars=sum(map(len, reused))))
scores = dict(checked_at_utc=datetime.now(timezone.utc).isoformat(),
              origin='https://saju.megaload.co.kr', version=samples[0]['version'],
              judgment='editorial_product_quality_not_conversion_or_personality_accuracy',
              first=sum(r[2] for r in criteria), free=sum(r[3] for r in criteria),
              target=95, target_met=False, fresh_sample_count=len(samples),
              matches_deployed_evidence=True,
              criteria=[dict(name=r[0], weight=r[1], first=r[2], free=r[3], reason=r[4]) for r in criteria],
              reuse_scope='3 synthetic birth dates, INFP/money, A and B, five core free chapters only; excludes periods, headings, disclosures and controls',
              reuse=reuse)
assert scores['first'] == 80 and scores['free'] == 82
(out / 'scores.json').write_text(json.dumps(scores, ensure_ascii=False, indent=2), encoding='utf-8')
rows = ''.join('<tr>' + ''.join(f'<td>{escape(str(v))}</td>' for v in r) + '</tr>' for r in criteria)
quote_a = samples[0]['reading']['narrative']['branches']['a']['value'][0]
quote_common = samples[0]['reading']['narrative']['branches']['a']['value'][1]
html = f'''<!doctype html><html lang="ko"><meta charset="utf-8"><title>첫풀이·무료풀이 v26 품질 재평가</title>
<style>body{{max-width:1050px;margin:48px auto;padding:0 24px;font:17px/1.8 system-ui;color:#193429;background:#faf8f1}}table{{border-collapse:collapse;width:100%;background:white}}th,td{{padding:12px;border:1px solid #ced7cf;text-align:left}}h1{{line-height:1.4}}blockquote{{border-left:4px solid #9d7740;margin:20px 0;padding:10px 22px;background:#f0eadb}}.score{{font-size:28px;font-weight:700}}small{{color:#58675e}}</style>
<h1>최신 운영본 품질 재평가</h1><p class="score">첫풀이 80점 · 무료풀이 82점 — 95점 미달</p>
<p>2026-10-13, 운영 서버의 15개 표본을 새로 받아 최신 v26 배포 증거와 동일함을 확인했습니다. 생일 3종, 고민 3종, INFP·ESTJ·MBTI 미입력의 제한된 표본입니다. 이전과 동일한 8개 항목·배점을 사용한 편집 평가입니다. 전환율이나 성격 정확도의 실측 점수가 아닙니다.</p>
<table><thead><tr><th>기준</th><th>배점</th><th>첫풀이</th><th>무료풀이</th><th>평가 근거</th></tr></thead><tbody>{rows}</tbody></table>
<h2>가장 크게 남은 문제</h2>
<ol><li><strong>읽은 만큼 새롭게 알게 되지 않습니다.</strong> 비교한 세 사주의 INFP·돈 고민 A/B 6개 분기 모두, 무료풀이 핵심 5장 21개 문단 중 10개가 첫풀이에 그대로 등장했습니다. 해당 문단들의 글자 수 기준 약 47~49%입니다. 시기 장·제목·추가 응답·버튼을 제외한 범위이며 전체 페이지의 중복률은 아닙니다.</li>
<li><strong>내 답보다 공통 해석이 다시 앞섭니다.</strong> 실제 수정할 부분이 있다고 답한 뒤에는 그 답에 맞춰 동기를 좁혀야 합니다. 현재는 다음 두 문단이 연속으로 표시됩니다.</li></ol>
<blockquote>{escape(quote_a)}</blockquote><blockquote>{escape(quote_common)}</blockquote>
<p>두 번째 문단이 조건부 표현을 포함하더라도, 앞에서 제외한 ‘남에게 덜 준비된 모습을 보이기 싫은 마음’을 다시 중심에 놓습니다. 사용자는 자신의 설명을 충분히 들었다고 느끼기 어렵습니다.</p>
<ol start="3"><li><strong>MBTI 반영은 됐지만 종합 해석은 더 필요합니다.</strong> I/E·T/F 등의 문단이 달라지는 것은 확인했습니다. 다만 서로 다른 사주에서도 급여 고민 문단이 그대로 반복되는 등, 사주·유형·고민·직접 선택한 이유가 하나의 개인적 결론으로 이어지는 정도는 제한적입니다.</li>
<li><strong>유료에서 추가로 얻을 이해가 덜 선명합니다.</strong> 답변에 맞춘 후속 질문은 생겼지만, 이미 읽은 핵심 갈등을 넘어서 어떤 새로운 결론을 얻는지 충분히 보여주지 못합니다. 이번 감사에서 실제 결제나 전환율 측정은 하지 않았습니다.</li></ol>
<h2>95점 판정에 필요한 변화</h2><p>선택한 답과 충돌하는 모든 후속 문단을 제거하고, 첫풀이의 핵심을 무료에서 짧게 연결한 뒤 각 장이 새로운 발견을 제공해야 합니다. MBTI·사주·상황의 결합으로 왜 이 사람에게 이런 반응이 생기는지 설명하고, 유료의 추가 질문에는 무료와 구별되는 답을 보여줘야 합니다. 분량을 더 늘리는 것만으로는 해결되지 않습니다.</p>
<p><a href="scores.json">점수와 중복 측정 데이터</a> · <a href="live-samples.json">이번에 새로 받은 운영 표본</a></p><small>앱 코드와 배포는 변경하지 않은 품질 점검입니다.</small></html>'''
(out / 'quality-review.html').write_text(html, encoding='utf-8')
print(json.dumps(dict(first=scores['first'], free=scores['free'], live_samples=len(samples), report=str(out / 'quality-review.html')), ensure_ascii=False))
