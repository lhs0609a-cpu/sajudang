"""Compare the new reading with the previously verified production samples."""
import json
import re
import sys
from datetime import date
from html import escape, unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / (sys.argv[1] if len(sys.argv)>1 else 'output/paid-overhaul-20261012')
sys.path.insert(0, str(ROOT / 'services/api'))
from engine.calendar import build_chart
from engine.features import build_features
from engine.report import build_report
from engine.rule_reading import analyze, VERSION
from engine.paid_decision_brief import select

before = json.loads((ROOT / (sys.argv[2] if len(sys.argv)>2 else 'output/purchase-quality-20261012') / 'samples.json').read_text(encoding='utf-8'))
after = []
cards = []
for old in before:
    f = build_features(build_chart(*old['birth'], None, None, 'F', False), as_of=date(2026, 10, 12))
    args = (f, 'synthetic-quality-review', 'pungun')
    free = build_report(*args, 'free', old['concern'], extras={'topic': old['topic']})
    paid = build_report(*args, 'one', old['concern'], extras={'topic': old['topic']})
    ids = {c['id'] for c in free['cuts']}
    item = select(analyze(f, 'pungun', old['concern'], old['topic']))
    row = dict(old, free_html=next(c['reader_html'] for c in free['cuts'] if c['id'] == 'spine_depth'),
               paid_cuts=[c for c in paid['cuts'] if c['id'] not in ids], offer=free['free_journey']['paid'],
               scenario=item['case'].scene, a_when=item['case'].a_when, b_when=item['case'].b_when)
    after.append(row)
    def content(r):
        return '<h3>무료 핵심 풀이</h3>'+r['free_html']+'<h3>결제 후 추가 본문</h3>'+''.join(
            '<section><h3>'+escape(c['title'])+'</h3>'+c['reader_html']+'</section>' for c in r['paid_cuts'])
    cards.append('<details><summary>'+escape(str(old['birth'])+' · '+old['label'])+'</summary><div class="pair"><article><h2>개선 전</h2>'+content(old)+'</article><article><h2>개선 후</h2>'+content(row)+'</article></div></details>')

metrics = []
for label in dict.fromkeys(r['label'] for r in before):
    measure = lambda rows: {field: len({r[field] for r in rows if r['label']==label}) for field in ('scenario','a_when','b_when')}
    metrics.append(dict(concern=label, before=measure(before), after=measure(after)))
result = dict(version=VERSION, samples=len(after), comparison=metrics,
              scope='풍운도령 · 합성 출생일 3개 × 고민 7개 · 출생 시간 미상',
              paid_source='현재 소스로 생성한 유료 본문. 실제 결제 또는 고객 데이터 접근 없음.',
              conversion_or_satisfaction_measured=False)
OUT.mkdir(parents=True, exist_ok=True)
for name, data in [('samples',after),('evidence',result)]:
    (OUT/(name+'.json')).write_text(json.dumps(data, ensure_ascii=False, indent=2),encoding='utf-8')
page='''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>유료 풀이 개선 전후 검토</title><style>body{max-width:1400px;margin:24px auto;padding:16px;color:#24312b;background:#f5f3ed;font:16px/1.85 system-ui}.pair{display:grid;grid-template-columns:1fr 1fr;gap:24px}article{min-width:0;background:white;padding:20px}details{margin:16px 0}summary{cursor:pointer;background:#e5eade;padding:12px}p,li{overflow-wrap:anywhere}table{width:100%;table-layout:fixed;overflow-wrap:anywhere}section{margin:24px 0}.paid-choice-grid{display:grid;grid-template-columns:1fr 1fr;gap:16px}@media(max-width:800px){.pair,.paid-choice-grid{grid-template-columns:1fr}}</style><h1>유료 풀이 개선 전후</h1><p>급여 맥락, 사용자 답변 반영, 사주에 따른 후속 상황, 선택 변경 조건을 보강했습니다. 합성 사례 21건의 실제 본문 비교입니다. 구매 전환율이나 고객 만족도를 측정한 결과는 아닙니다.</p>'''+''.join(cards)+'</html>'
(OUT/'review.html').write_text(page,encoding='utf-8')
print(json.dumps(result,ensure_ascii=False,indent=2))
