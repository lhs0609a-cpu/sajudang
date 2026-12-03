"""Export actual report markup for a small, synthetic editorial review."""
import json
import sys
from html import escape
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'services/api'))
from engine.calendar import build_chart
from engine.features import build_features
from engine.report import build_report

out = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / 'output/free-reading-improvement-20261012'
out.mkdir(parents=True, exist_ok=True)
cases = []
for year, month, day, concern, topic in [
    (1993, 11, 25, 'money', {'choice': 'pay', 'choice3': 'earn'}),
    (1988, 4, 17, 'work', {'choice': 'org', 'choice5': 'compare'}),
    (1997, 8, 9, 'love', {'choice2': 'talk'}),
    (1993, 11, 25, 'work', {'choice5': 'pause'}),
]:
    f = build_features(build_chart(year, month, day, None, None, 'F', False), as_of=date(2026, 10, 12))
    report = build_report(f, 'synthetic-review', 'pungun', 'free', concern, extras={'topic': topic})
    core = next(c for c in report['cuts'] if c['id'] == 'spine_depth')
    assert core['html'].count('data-free-decision-brief') == 1
    journey = report.get('free_journey') or {}
    paid = journey.get('paid')
    continuation = ''
    if paid:
        cut = next(c for c in report['locked'] if c['id'] == paid['chapter_id'])
        continuation = '<section class="review-continuation"><h2>이 질문에서 이어지는 상세 풀이</h2>'
        continuation += '<p class="reading-free-takeaway">무료에서 짚은 핵심<strong>' + escape(paid.get('free_answer', '')) + '</strong></p>'
        continuation += '<h3>' + escape(paid['question']) + '</h3><p>' + escape(paid.get('next_reason', '')) + '</p>'
        continuation += '<ul>' + ''.join('<li>' + escape(v) + '</li>' for v in paid.get('answer_points', [])) + '</ul>'
        continuation += '<blockquote><p>실제 유료 본문 미리보기</p>' + cut['reader_teaser'] + '</blockquote>'
        continuation += '<p>' + escape(cut['reader_deliverable']) + '</p></section>'
    cases.append({'label': f'{year}.{month}.{day} · {concern}' + (' · 쉬기' if topic.get('choice5') == 'pause' else ''), 'html': core['html'] + continuation, 'paid': paid})

styles = '\n'.join((ROOT / 'apps/web/styles' / name).read_text(encoding='utf-8') for name in ['tokens.css', 'reading-priority.css'])
payload = json.dumps(cases, ensure_ascii=False).replace('<', '\\u003c')
page = '''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>무료풀이 개선 검토</title><style>''' + styles + '''
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--paper);font-family:"Malgun Gothic",sans-serif}
main{max-width:680px;margin:auto;padding:24px 16px 80px}h1{font-size:24px}p{line-height:1.95}h2{font-size:22px;line-height:1.65}h3{margin-top:28px;line-height:1.7}
select{max-width:100%;padding:12px;background:var(--bg2);color:var(--paper);border:1px solid var(--line2);font:inherit}
summary{cursor:pointer}details{margin:20px 0}summary:focus-visible{outline:2px solid var(--gold)}
.personal-portrait{padding-top:24px;border-top:1px solid var(--line2)}table{width:100%;table-layout:fixed}td,th{overflow-wrap:anywhere}
</style><main class="phone"><h1>무료풀이 개선 검토</h1><p>고민의 답 → 조건별 비교 → 지금 확인할 한 가지 → 성향과 상세 근거.<br>실제 생성 로직의 본문을 담은 검토본입니다. 합성 생년월일이며 출생 시간은 미상입니다.</p>
<label for="sample">사례 선택 </label><select id="sample"></select><article id="reading"></article></main>
<script type="application/json" id="cases">''' + payload + '''</script><script>
const cases=JSON.parse(document.getElementById('cases').textContent),select=document.getElementById('sample');
cases.forEach((c,i)=>{const o=document.createElement('option');o.value=i;o.textContent=c.label;select.append(o)});
function render(){document.getElementById('reading').innerHTML=cases[Number(select.value)].html}select.addEventListener('change',render);render();
</script></html>'''
(out / 'review.html').write_text(page, encoding='utf-8')
(out / 'samples.json').write_text(json.dumps(cases, ensure_ascii=False, indent=2), encoding='utf-8')
print(out)
