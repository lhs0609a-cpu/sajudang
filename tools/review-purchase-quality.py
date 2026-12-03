"""Read-only editorial evidence from the deployed snapshot, using synthetic people."""
import json
import re
import sys
from pathlib import Path
from datetime import date
from html import escape, unescape
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'output/purchase-quality-20261012'
manifest = json.loads((ROOT / 'output/free-persuasion-20261012/release-manifest.json').read_text())
sys.path.insert(0, str(Path(manifest['release']) / 'services/api'))
from engine.calendar import build_chart
from engine.features import build_features, Features
from engine.report import build_report
from engine.rule_reading import analyze, VERSION
from engine.paid_decision_brief import select

CASES = [('급여', 'money', {'choice': 'pay', 'choice3': 'earn'}),
         ('저축', 'money', {'choice3': 'keep'}), ('직장', 'work', {'choice': 'org'}),
         ('시험', 'work', {'choice': 'exam'}), ('연애', 'love', {}),
         ('관계', 'people', {}), ('진로', 'dir', {})]
BIRTHS = [(1993, 11, 25), (1978, 7, 31), (1984, 4, 5)]


def plain(html):
    return re.sub(r'\s+', ' ', unescape(re.sub('<[^>]*>', ' ', html))).strip()


rows = []
for birth in BIRTHS:
    f = build_features(build_chart(*birth, None, None, 'F', False), as_of=date(2026, 10, 12))
    for label, concern, topic in CASES:
        free = build_report(f, 'synthetic-quality-review', 'pungun', 'free', concern, extras={'topic': topic})
        paid = build_report(f, 'synthetic-quality-review', 'pungun', 'one', concern, extras={'topic': topic})
        free_ids = {c['id'] for c in free['cuts']}
        added = [c for c in paid['cuts'] if c['id'] not in free_ids]
        p = analyze(f, 'pungun', concern, topic)
        case = select(p)
        rows.append(dict(label=label, concern=concern, birth=birth, topic=topic, price=free['lens']['price'],
                         decision=p.decision, free_html=next(c['reader_html'] for c in free['cuts'] if c['id']=='spine_depth'),
                         paid_cuts=added, offer=free['free_journey']['paid'],
                         scenario=case['case'].scene, a_when=case['case'].a_when, b_when=case['case'].b_when))

# Verify current responses against the snapshot used to read the paid bodies.
BASE = 'https://saju.megaload.co.kr'
def api(path, body):
    with urlopen(Request(BASE+'/api/backend'+path, data=json.dumps(body).encode(),
                         headers={'Content-Type':'application/json','Origin':BASE}), timeout=60) as response:
        return json.load(response)

chart = api('/v1/chart', dict(year=1993,month=11,day=25,hour=None,minute=None,sex='F',hour_known=False,birth_city='서울'))
verified = []
for label, concern, topic in (CASES[0], CASES[3], CASES[4]):
    live = api('/v1/report', dict(chart_id=chart['chart_id'],lens_id='pungun',tier='free',concern=concern,extras={'topic':topic}))
    expected = build_report(Features(**chart['features']),chart['chart_id'],'pungun','free',concern,extras={'topic':topic})
    assert live['reading_basis']['version']==VERSION
    assert live['free_journey']==expected['free_journey']
    assert [c['reader_html'] for c in live['cuts']]==[c['reader_html'] for c in expected['cuts']]
    verified.append(label)

sensitivity=[]
for label, _, _ in CASES:
    group=[r for r in rows if r['label']==label]
    sensitivity.append(dict(label=label,charts=len(group),distinct_decisions=len({r['decision'] for r in group}),
                            distinct_paid_scenarios=len({r['scenario'] for r in group}),
                            distinct_a_conditions=len({r['a_when'] for r in group}),distinct_b_conditions=len({r['b_when'] for r in group})))
evidence=dict(scope='풍운도령 · 합성 출생일 3개 × 고민 7개 · 출생 시간 미상',
              price=rows[0]['price'],version=VERSION,samples=len(rows),live_free_verified=verified,
              paid_source='배포 스냅샷에서 생성한 실제 유료 본문. 실결제와 고객 데이터 접근 없음.',
              sensitivity=sensitivity,conversion_or_satisfaction_measured=False)
OUT.mkdir(parents=True,exist_ok=True)
(OUT/'samples.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
(OUT/'evidence.json').write_text(json.dumps(evidence,ensure_ascii=False,indent=2),encoding='utf-8')
cards=[]
for r in rows:
    chapters=''.join('<details><summary>'+escape(c['title'])+'</summary>'+c['reader_html']+'</details>' for c in r['paid_cuts'])
    cards.append('<details><summary>'+escape(str(r['birth'])+' · '+r['label'])+'</summary><div class="pair"><article><h2>무료 핵심 본문</h2>'+r['free_html']+'</article><article><h2>결제 후 추가되는 항목</h2>'+chapters+'</article></div></details>')
page='<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>결제 가치 검토 자료</title><style>body{max-width:1400px;margin:32px auto;padding:16px;color:#24312b;background:#f5f3ed;font:16px/1.85 system-ui}.pair{display:grid;grid-template-columns:1fr 1fr;gap:24px}article{min-width:0;background:white;padding:20px}details{margin:16px 0}summary{cursor:pointer;background:#e5eade;padding:12px}p{overflow-wrap:anywhere}table{width:100%;table-layout:fixed;overflow-wrap:anywhere}@media(max-width:800px){.pair{grid-template-columns:1fr}}</style><h1>19,900원 결제 가치 검토 자료</h1><p>풍운도령 · 합성 출생일 3개 × 고민 7개. 운영과 일치한 배포 스냅샷의 무료/유료 본문입니다. 표본의 내용 비교이며 고객 만족도나 구매 전환 측정이 아닙니다.</p>'+''.join(cards)+'</html>'
(OUT/'review.html').write_text(page,encoding='utf-8')
print(json.dumps(evidence,ensure_ascii=False,indent=2))
