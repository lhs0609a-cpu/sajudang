"""Build an offline, inspectable report from the completed production audit."""
from pathlib import Path
import csv
import json
from html import escape
from statistics import mean

OUT = Path(__file__).resolve().parents[1] / 'output/quality-100-20261014'
samples = json.loads((OUT / 'samples.json').read_text(encoding='utf-8'))
measurements = json.loads((OUT / 'measurements.json').read_text(encoding='utf-8'))
s = measurements['summary']
rubric = [
    dict(name='인물의 선명함', weight=20, first=15, free=16,
         reason='첫 문장의 행동 묘사는 공감할 지점이 있다. 무료의 A/B 해석도 구별된다. 다만 동일한 사주 역할 조합에서는 인물의 중심 설명이 반복된다.'),
    dict(name='입력 정보의 종합', weight=20, first=13, free=13,
         reason='MBTI는 실제로 반영된다. 그러나 같은 MBTI·고민에서 사주가 달라도 같은 조합이면 무료 핵심 5장 본문이 같다. MBTI 축 설명과 고민 문구를 붙이는 비중이 크다.'),
    dict(name='새로운 자기이해', weight=15, first=11, free=12,
         reason='같은 행동의 다른 이유를 구별하는 점은 유용하다. 하지만 선택한 답을 설명하거나 자신에게 다시 질문하는 문장이 많아, 답변 이후의 추가 발견은 제한적이다.'),
    dict(name='충분한 해석 분량', weight=15, first=14, free=14,
         reason='첫풀이 평균 2,396자, 무료 하단 평균 3,367자로 짧지 않다. 공통 마무리와 반복 안내를 제외한 정보 밀도에는 개선 여지가 있어 길이만으로 만점을 주지 않았다.'),
    dict(name='전체 전개와 연결', weight=10, first=8, free=8,
         reason='첫풀이→답 선택→무료 5장의 흐름은 이어진다. 다만 A/B 설명을 첫풀이에서 상당 부분 먼저 보여주며, 유료 기존 본문은 선택한 답과 다른 동기를 다시 중심에 놓는 사례가 있다.'),
    dict(name='쉽고 구체적인 표현', weight=10, first=7, free=7,
         reason='쉬운 행동 언어가 늘었다. 그러나 “기준·조건·범위·구분”을 설명하는 문장이 잦고, 실제 출력에 “해낸 결과과”, “여지” 뒤의 잘못된 조사 등이 남았다.'),
    dict(name='해석의 정직함', weight=5, first=4, free=4,
         reason='사건을 단정하지 않고 선택한 답과 모르는 범위를 구분한다. 다만 유형만으로 개인의 심리를 알아낸 듯한 첫 표현이 있으며, 실제 이용자 적합도는 검증되지 않았다.'),
    dict(name='다음 단계의 가치', weight=5, first=2, free=2,
         reason='다음 질문은 있으나 유료에서 얻을 3가지 답의 안내 문구가 100건 모두 같다. 긴 유료 원고는 존재하지만, 이 사람에게만 추가로 밝혀질 내용을 구매 전에 충분히 증명하지 못한다.'),
]
totals = {stage: sum(r[stage] for r in rubric) for stage in ('first', 'free')}
overall = mean(totals.values())
assert sum(r['weight'] for r in rubric) == 100
assert totals == {'first': 74, 'free': 76} and overall == 75
scores = dict(date='2026-10-14', product='풍운도령', price_krw=19900,
              score_scope='첫풀이·무료풀이 콘텐츠 품질: 기존 8개 기준의 배점을 유지한 편집 평가',
              method='100개 합성 사주 운영 응답과 통제 비교를 근거로 한 전체 묶음 평가. 100명의 만족도나 100개 개별 채점의 평균이 아님.',
              rubric=rubric, totals=totals, overall=overall,
              verdict='19,900원에 강하게 구매를 추천할 완성도는 아직 아니다.',
              previous_score_correction='앞선 90점은 소수 사례와 개선된 부분에 비중을 둔 후한 평가였다. 100개 비교, 문장 조립 오류, 유료 연결 검토를 반영해 정정한다.')
(OUT / 'scores.json').write_text(json.dumps(scores, ensure_ascii=False, indent=2), encoding='utf-8')
fields = ['id', 'pair', 'concern', 'mbti', 'choice', 'first_chars', 'free_core_chars', 'free_lower_chars',
          'paid_incremental_chars', 'paid_continuation_chars', 'paid_legacy_main_chars',
          'common_50_cases_paragraphs', 'common_50_cases_char_share', 'first_reused_paragraphs',
          'grammar_first', 'grammar_free', 'grammar_paid']
with (OUT / 'case-measurements.csv').open('w', encoding='utf-8-sig', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    for row in measurements['cases']:
        writer.writerow({k: ' / '.join(row[k]) if isinstance(row[k], list) else row[k] for k in fields})

def length_row(title, key, scope):
    v = s[key]
    return f'<tr><th>{title}</th><td>{v["min"]:,.0f}–{v["max"]:,.0f}자</td><td>{v["mean"]:,.0f}자</td><td>{scope}</td></tr>'

table = ''.join(f'<tr><th>{r["name"]}</th><td>{r["weight"]}</td><td>{r["first"]}</td><td>{r["free"]}</td><td>{escape(r["reason"])}</td></tr>' for r in rubric)
lengths = ''.join([
    length_row('첫풀이', 'first_chars', '운영 응답 3장 텍스트 합계. 제목·CTA 문구 포함.'),
    length_row('무료풀이 하단', 'free_lower_chars', '선택한 핵심 5장 + 운의 흐름 문단 + 입력 설명. 상단 요약·버튼 제외.'),
    length_row('유료 추가 본문', 'paid_incremental_chars', '운영과 동일한 소스로 재현한 유료 전용 장. 접힌 근거 텍스트 포함.'),
])
viewer = []
for r in samples:
    paragraphs = r['reading']['narrative']['branches'][r['choice']]
    free_parts = [f'[{k}]\n' + '\n\n'.join(v) for k, v in paragraphs.items()]
    free_parts += [f'[{p["label"]} · {p["span"]}]\n' + '\n\n'.join(p['paragraphs']) for p in r['reading']['periods']]
    free_parts += ['[추가 입력 설명]\n' + '\n\n'.join(d['text'] for d in r['reading']['narrative']['disclosures'])]
    viewer.append(dict(id=r['id'], birth=r['birth'], pair=r['pair'], mbti=r['mbti'], concern=r['concern'], choice=r['choice'],
                       first='\n\n'.join(f'[{i+1}장]\n{t}' for i,t in enumerate(r['first'])),
                       free='\n\n'.join(free_parts), paid='\n\n'.join(f'[{c["title"]}]\n{c["text"]}' for c in r['paid_local'])))
data = json.dumps(viewer, ensure_ascii=False).replace('<', '\\u003c').replace('>', '\\u003e').replace('&', '\\u0026')
grammar_examples = ''.join(f'<tr><td>{g["id"]}</td><td>{escape(g["stage"])}</td><td>{escape(g["quote"])}</td></tr>' for g in [
    next(g for g in measurements['grammar'] if g['stage']=='first' and g['word']=='여지”이라는'),
    next(g for g in measurements['grammar'] if g['stage']=='free' and g['word']=='결과과'),
    next(g for g in measurements['grammar'] if g['stage']=='paid' and g['word']=='절차을'),
    next(g for g in measurements['grammar'] if g['stage']=='paid' and g['word']=='결과이라면'),
])
html = '''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>풍운도령 · 사주 100개 품질 및 결제 가치 감사</title>
<style>
:root{color-scheme:light;font-family:"Malgun Gothic",system-ui,sans-serif;color:#242c35;background:#edf1f4}*{box-sizing:border-box}body{margin:0}main{max-width:1150px;margin:auto;padding:40px 24px 80px}header,section{background:white;border:1px solid #d9e1e6;border-radius:16px;padding:28px;margin:0 0 22px}h1{font-size:30px;margin:8px 0 20px}h2{font-size:22px;margin:0 0 18px}h3{font-size:18px;margin-top:26px}p,li{line-height:1.9}small,.muted{color:#617080}.tag{font-size:13px;color:#526274;letter-spacing:.08em}.verdict{font-size:21px;font-weight:700}.scores{display:flex;gap:14px;flex-wrap:wrap;margin:24px 0}.score{background:#f2f6f8;padding:18px 24px;border-radius:12px;flex:1;min-width:160px}.score strong{display:block;font-size:36px;color:#1f5667}.scroll{overflow-x:auto}table{width:100%;border-collapse:collapse;line-height:1.7;font-size:14px}th,td{text-align:left;vertical-align:top;padding:13px 10px;border-bottom:1px solid #dde3e8}thead{background:#f2f6f8}th{min-width:100px}blockquote{border-left:4px solid #9bb3bf;background:#f5f8fa;margin:16px 0;padding:14px 18px;line-height:1.9}.warn{background:#fff5ec;border:1px solid #efd5b7;padding:18px;border-radius:10px}a{color:#126681}label{display:inline-block;margin:0 16px 14px 0}select,button{font:inherit;padding:9px;border:1px solid #becbd2;border-radius:7px;background:white}pre{white-space:pre-wrap;overflow-wrap:anywhere;font-family:inherit;font-size:16px;line-height:2;background:#f8fafb;padding:22px;border:1px solid #dde4e9;border-radius:10px;max-height:760px;overflow:auto}details{margin-top:18px}summary{cursor:pointer;font-weight:700}code{overflow-wrap:anywhere;font-size:12px}@media(max-width:650px){main{padding:16px 10px}header,section{padding:20px 16px}h1{font-size:25px}th,td{padding:10px 7px}pre{padding:15px}}@media print{body{background:white}main{padding:0}section,header{break-inside:avoid}#viewer{display:none}}
</style><main>
<header><div class="tag">2026.10.14 · 풍운도령 · 운영 응답 100개</div>
<h1>분량은 충분하다.<br>19,900원을 강하게 권할 개인화와 완성도는 부족하다.</h1>
<p class="verdict">첫풀이·무료풀이 종합 75점 / 100점. 구매 추천은 보류.</p>
<div class="scores"><div class="score">첫풀이<strong>74점</strong></div><div class="score">무료풀이<strong>76점</strong></div><div class="score">단순 평균<strong>75점</strong></div></div>
<p>앞서 제시한 90점은 후한 평가였습니다. 이번에는 100개 사주의 운영 응답, 동일 조건 비교, 실제 문장 오류, 유료에서 추가되는 내용을 함께 검토했습니다. 좋아진 부분은 있으나 95점이라고 판단할 근거는 없습니다.</p>
<p class="muted">점수는 기존 8개 기준을 유지한 편집 평가입니다. 측정 수치와 구분해야 하며, 100명의 구매 의사·만족도 또는 100개 개별 채점의 평균을 뜻하지 않습니다. 사주·MBTI가 실제 인격을 정확히 설명한다는 검증도 아닙니다.</p></header>
<section><h2>1. 무엇을 실제로 검사했나</h2>
<ul><li>서로 다른 생년월일 100개. 1960–2006년생, 남성 47·여성 53, 출생시간 입력 81·미상 19.</li>
<li>사주 역할 조합 20종 × 각 5개를 고른 층화 표본. 후보 242개에서 선정. 일반 이용자 분포를 대표하는 무작위 표본은 아닙니다.</li>
<li>MBTI 16유형과 미입력 10건. 돈·일·애정 각 20, 관계·방향 각 15, 건강·주거 각 5. A/B 선택 각 50건.</li>
<li>운영 서버에서 사주·첫풀이·무료풀이를 호출했고 100건 모두 성공했습니다. 첫풀이와 무료 핵심 내러티브가 보관한 배포 소스의 결과와 모두 일치했습니다.</li>
<li>동일 MBTI·고민으로 바꾼 통제 비교와 유료 본문은 운영 서버와 fingerprint가 같은 배포 소스로 생성했습니다. 핵심 본문 중복은 C001·C002를 운영 서버에 추가 호출해 재확인했습니다.</li>
<li>100개 핵심 발췌, 반복 문단, 대표 사례의 상세 본문, 무료·유료 연결을 검토했습니다. 100개의 유료 전체 본문을 사람이 모두 정독한 평가로 제시하지 않습니다.</li></ul>
<p class="warn">실제 결제·결제 후 화면·실사용자 구매율은 이번에 검증하지 않았습니다. 유료는 동일 소스에서 재현한 본문 기준입니다. A/B 확인 응답에 집중했으며, “아니다/둘 다 아니다” 경로와 모든 브라우저 화면을 이번 표본에서 다시 시험하지 않았습니다.</p>
<p>운영 주소: <a href="https://saju.megaload.co.kr">saju.megaload.co.kr</a><br>본문 버전: <code>rule-reading-v27-reason-depth</code> · 첫풀이: <code>rule-teaser-v20-reason-depth</code><br>소스 fingerprint: <code>d11394158dba0028147a64c3e3b48c601f90c62e1f7a08bd3f0d5da7e3f7c14e</code></p></section>
<section><h2>2. 분량: 짧아서 설득력이 약한 단계는 지났다</h2>
<div class="scroll"><table><thead><tr><th>구간</th><th>최소–최대</th><th>평균</th><th>측정 범위</th></tr></thead><tbody>__LENGTHS__</tbody></table></div>
<p>HTML 태그를 제거하고 공백을 정리한 문자 수입니다. 실제 화면의 줄 수나 즉시 노출 분량과 같지 않습니다. 유료는 무료에 추가되는 장만 센 값이며 접힌 근거까지 포함합니다.</p>
<p>분당 500–800자를 읽는다고 가정하면 첫풀이 약 3–5분, 무료 하단 약 4–7분, 유료 추가 본문 약 22–35분입니다. 실제 독서 시간은 측정하지 않았습니다. 지금 더 필요한 것은 분량 확대보다 한 장을 읽을 때마다 새로 알게 되는 내용입니다.</p>
<p>첫풀이 문단을 무료 핵심에 그대로 복사한 경우는 0건입니다. 반면 무료 핵심 15문단 중 3문단은 100건 모두 공통이며, 핵심 본문 글자 수의 약 18–21%입니다. 이 비율은 확인된 공통 문단만 센 하한이며 전체의 추상성이나 무가치함을 뜻하지 않습니다.</p></section>
<section><h2>3. 개인화: 입력은 반영되지만 종합 해석의 깊이가 제한된다</h2>
<div class="scroll"><table><thead><tr><th>통제 비교</th><th>관찰 결과</th><th>해석</th></tr></thead><tbody>
<tr><th>MBTI·고민 동일, 사주 변경</th><td>100개 → 핵심 본문 20묶음. 같은 조합의 5개는 A/B 본문 모두 동일.</td><td>핵심 5장만 비교한 결과. 사주 근거·운의 흐름·첫풀이까지 페이지 전체가 동일하다는 뜻은 아님.</td></tr>
<tr><th>MBTI 변경</th><td>100건 모두 핵심 5장 중 4장 변경.</td><td>미반영은 아님. 다만 I/E·S/N·T/F·J/P 축 설명을 교체하는 비중이 큼.</td></tr>
<tr><th>고민·세부선택 변경</th><td>100건 모두 핵심 5장 중 2장 변경.</td><td>성향이 안정적인 것은 자연스럽지만, 새로운 고민에 적용하는 핵심 전개가 깊게 달라지지는 않음.</td></tr>
<tr><th>유료에서 얻을 답 안내</th><td>3개 혜택 문구가 100건 동일.</td><td>다음 질문은 달라져도, 그 사람에게 어떤 추가 발견을 제공하는지 약속이 구체적이지 않음.</td></tr>
</tbody></table></div>
<p>20조합 × A/B로 핵심 의미 분기는 40개입니다. 문구를 무작위로 바꾸면 해결되는 문제가 아닙니다. 같은 조합 안에서도 실제 입력 차이가 해석의 우선순위와 결론에 어떤 차이를 만드는지 설명해야 합니다. 그 차이를 설명할 근거가 없으면 개인별 사실처럼 만들어내면 안 됩니다.</p>
<h3>좋아진 사례: 행동과 이유를 구별한다</h3>
<blockquote>C011 · INTJ · 일 고민<br>“당신은 상대의 실망만 걱정하는 것이 아니라 거절 뒤 실제 불이익이나 다툼을 고려한다고 답했습니다. 여기서는 착해서 거절을 못한다는 설명으로 충분하지 않습니다.”</blockquote>
<p>사용자가 고른 현실 조건을 존중합니다. 성격 문제로 몰아가지 않는 점은 좋습니다. 다만 이후에는 답을 다시 설명하거나 스스로 확인할 질문을 주는 비중이 커집니다. ‘내가 한 말을 정리해준다’에서 ‘미처 연결하지 못한 내 모습을 발견했다’로 넘어가는 부분이 더 필요합니다.</p>
<h3>고민 연결이 약한 사례</h3>
<blockquote>C074 · INFP · 연인과 갈등 / 믿음·거짓말 문제<br>“배울 내용의 양보다 배우는 사람으로 보이는 자리가 걸리는 모습입니다.”<br>“질문이 생기는 것을 시작 실패가 아니라 실제 배움의 일부로 볼 수 있는지가 갈림점입니다.”</blockquote>
<p>선택한 성향 질문에 대한 설명은 되지만, 입력한 관계 고민과 연결되는 발견이 본문 중심에서 충분히 발전하지 않습니다. 일이나 학습 문맥으로도 읽힐 수 있습니다.</p></section>
<section><h2>4. 유료 가치: 원고는 많지만 연결과 완성도가 발목을 잡는다</h2>
<p>확인된 가격은 <strong>19,900원</strong>입니다. 유료 전용 장은 평균 약 17,505자입니다. ‘내용이 없다’고 할 수준은 아닙니다. 문제는 그 추가 분량이 구매자가 기대하는 더 정교한 자기 이해로 일관되게 이어지느냐입니다.</p>
<h3>무료에서 인정한 이유를 기존 유료 설명이 다시 흐린다</h3>
<blockquote>C077 · 선택 A · 무료<br>“당신은 오래 들인 것이 아까워서보다 앞으로도 얻고 싶은 것이 남아 있어 이어간다고 답했습니다.”<br><br>같은 사례 유료 기존 본문의 제목<br>“들인 정성이 아까워서, 지금 필요한 선택을 놓치고 있지는 않나요”</blockquote>
<p>유료 앞부분은 선택한 답을 반영하지만, 뒤의 기존 설명이 다른 동기를 다시 중심에 놓습니다. 조건부 질문이므로 문장 자체를 거짓이라고 단정할 수는 없습니다. 그러나 독자에게는 ‘방금 아니라고 한 이유를 또 설명한다’는 경험이 될 수 있습니다. C067에서도 새 의견이 납득되지 않는다는 답 뒤에 기존 판단에 대한 애착 설명이 이어집니다.</p>
<p>유료의 중심 장에서 새로 추가된 연결 본문은 평균 1,602자, 기존 본문은 평균 4,869자입니다. 약 75%가 기존 본문으로 남아 있습니다. 기존 글이라는 사실 자체가 감점 이유는 아닙니다. 선택 응답을 끝까지 유지하지 못하고 말투·관점이 달라지는 것이 문제입니다.</p>
<h3>문장 조립 오류가 프리미엄 인상을 깎는다</h3>
<p>확인한 12개 오류·어색한 표현 패턴을 검색했을 때 첫풀이 <strong>50/100건</strong>, 무료 하단 <strong>20/100건</strong>, 유료 본문 <strong>69/100건</strong>에서 하나 이상 발견했습니다. 전체 문법 검사 결과가 아니며, 미검출 사례가 무오류라는 뜻은 아닙니다.</p>
<div class="scroll"><table><thead><tr><th>사례</th><th>구간</th><th>실제 출력 발췌</th></tr></thead><tbody>__GRAMMAR__</tbody></table></div>
<p>유료에는 사주 배치·시기·선택 조건을 다루는 추가 내용이 있습니다. 다만 추가 분량의 크기만으로 19,900원의 만족도나 추천 가능성을 입증할 수 없습니다. 현재 판단은 ‘무료로 읽어볼 만한 부분은 있지만, 꼭 사보라고 권하기는 어렵다’입니다.</p></section>
<section><h2>5. 같은 8개 기준으로 다시 채점</h2>
<div class="scroll"><table><thead><tr><th>기준</th><th>배점</th><th>첫풀이</th><th>무료</th><th>판단 근거</th></tr></thead><tbody>__RUBRIC__<tr><th>합계</th><td>100</td><td><strong>74</strong></td><td><strong>76</strong></td><td>두 단계 단순 평균 75점</td></tr></tbody></table></div>
<p>분량과 작동 여부를 개인화·구매 가치와 혼동하지 않고 채점했습니다. 점수의 소수점 정밀도나 통계적 신뢰구간은 제시하지 않습니다. 실제 이용자 평가 없이 이 점수를 시장의 만족도 점수로 해석할 수 없습니다.</p>
<h3>강하게 구매를 권하려면 먼저 해결할 것</h3>
<ol><li><strong>선택한 답을 유료 끝까지 유지:</strong> 새 도입부를 붙이는 데 그치지 말고 기존 본문·제목·조언의 전제를 함께 바꿔야 합니다.</li>
<li><strong>반복 설명을 추가 발견으로 교체:</strong> 같은 말의 확장 대신 ‘겉에서 보이는 행동 → 사용자가 확인한 이유 → 강점이 부담이 되는 조건 → 예외’가 각 장에서 새로 드러나야 합니다.</li>
<li><strong>입력을 함께 해석:</strong> MBTI 문단과 고민 문구를 붙이는 수준을 넘어, 충돌하거나 일치하는 정보가 결론을 어떻게 바꾸는지 보여줘야 합니다. 없는 상황을 지어내면 안 됩니다.</li>
<li><strong>문장 조립 오류 제거:</strong> 첫풀이·무료·유료 모두 같은 출력 검수를 적용해야 합니다.</li>
<li><strong>유료 추가 가치를 실제 발췌로 입증:</strong> 누구에게나 같은 혜택 목록보다 이 답 다음에 어떤 새로운 이해가 나오는지 보여주고, 실제 이용자의 구매 후 평가로 검증해야 합니다.</li></ol></section>
<section id="viewer"><h2>6. 100개 결과 직접 읽기</h2>
<p>합성 입력입니다. 첫풀이·무료는 운영 응답, 유료는 동일 배포 소스에서 재현한 텍스트입니다. 화면 디자인을 재현한 것이 아니라 본문을 검토하기 위한 보기입니다.</p>
<label>사례 <select id="case"></select></label><label>구간 <select id="stage"><option value="first">첫풀이</option><option value="free" selected>무료 하단</option><option value="paid">유료 추가 본문 · 소스 재현</option></select></label>
<p id="meta" class="muted"></p><pre id="body"></pre><p><a id="raw" href="cases/C011.json">선택한 사례 원본 JSON</a></p>
</section>
<section><h2>7. 재검토용 자료</h2>
<p><a href="case-measurements.csv">100개 측정표 CSV</a> · <a href="scores.json">점수와 근거 JSON</a> · <a href="measurements.json">전체 측정 결과</a> · <a href="sampling-plan.json">표본 설계</a> · <a href="runtime.json">운영 버전 확인</a> · <a href="control-live.json">운영 통제 비교 2건</a> · <a href="errors.json">호출 오류 기록</a></p>
<p class="muted">이번 작업은 평가와 보고서 작성입니다. 서비스 본문을 수정하거나 새로 배포하지 않았습니다.</p></section>
</main><script type="application/json" id="data">__DATA__</script>
<script>
const rows=JSON.parse(document.getElementById('data').textContent);
const cases=document.getElementById('case'),stage=document.getElementById('stage');
for(const r of rows){const o=document.createElement('option');o.value=r.id;o.textContent=r.id+' · '+r.pair.join('/')+' · '+(r.mbti||'MBTI 미입력');cases.appendChild(o)}
const names={work:'일',money:'돈',love:'애정',people:'관계',dir:'방향',health:'건강',real_estate:'주거'};
function render(){const r=rows.find(x=>x.id===cases.value),b=r.birth;document.getElementById('meta').textContent=`${b.year}.${b.month}.${b.day} · ${b.sex} · 출생시간 ${b.hour_known?b.hour+':'+String(b.minute).padStart(2,'0'):'미상'} · ${names[r.concern]} · 선택 ${r.choice.toUpperCase()}`;document.getElementById('body').textContent=r[stage.value];document.getElementById('raw').href='cases/'+r.id+'.json'}
cases.value='C011';cases.addEventListener('change',render);stage.addEventListener('change',render);render();
</script></html>'''
for marker, value in [('__LENGTHS__', lengths), ('__GRAMMAR__', grammar_examples), ('__RUBRIC__', table), ('__DATA__', data)]:
    html = html.replace(marker, value)
(OUT / 'quality-review.html').write_text(html, encoding='utf-8')
assert '__DATA__' not in html
print(json.dumps(dict(report=str(OUT/'quality-review.html'), scores=totals, overall=overall, cases=len(viewer)),ensure_ascii=False))
