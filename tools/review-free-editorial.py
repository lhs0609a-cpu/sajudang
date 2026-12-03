"""Reproducible local before/after review; never contacts production."""
import json
import re
import sys
from collections import Counter
from datetime import date
from html import escape, unescape
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'services/api'))
from engine.calendar import build_chart
from engine.features import build_features
from engine.report import build_report
from engine.evidence_packet import LENS_AXES
from engine.rule_reading import NAMES
from engine.topic import ask_spec

OUT = ROOT / 'output/free-editorial-20261012'
IDS = ('spine_depth', 'concern_scale', 'concern_turn', 'spine_scene', 'lens_bridge', 'solace', 'closing_cut')

class Visible(HTMLParser):
    def __init__(self):
        super().__init__(); self.depth = 0; self.parts = []
    def handle_starttag(self, tag, attrs):
        if tag == 'details': self.depth += 1
    def handle_endtag(self, tag):
        if tag == 'details': self.depth -= 1
    def handle_data(self, data):
        if not self.depth: self.parts.append(data)

def plain(body):
    return re.sub(r'\s+', ' ', unescape(re.sub('<[^>]+>', ' ', body))).strip()

def collect():
    f = build_features(build_chart(1993, 11, 25, None, None, 'F', False), as_of=date(2026, 10, 12))
    rows = []
    for concern in NAMES:
        spec = ask_spec(concern)
        topic = {('choice' if n == 1 else 'choice'+str(n)): spec['options'+('' if n == 1 else str(n))][0]['id'] for n in range(1, 4)}
        topic.update(choice4='ready', choice5='compare')
        for lid in LENS_AXES:
            report = build_report(f, 'editorial-review', lid, 'free', concern, extras={'topic': topic})
            cuts = {c['id']: c['reader_html'] for c in report['cuts'] if c['id'] in IDS}
            body = ''.join(cuts.get(cid, '') for cid in IDS)
            visible = Visible(); visible.feed(cuts['spine_depth'])
            ps = [plain(p) for p in re.findall(r'<p\b[^>]*>(.*?)</p>', body, re.S) if len(plain(p)) >= 25]
            rows.append(dict(lens=lid, name=report['lens']['name'], concern=concern, topic=topic,
                             length=len(plain(body)), core_visible=len(' '.join(visible.parts)),
                             duplicate_paragraphs=sum(n > 1 for n in Counter(ps).values()), html=body))
    return rows

if __name__ == '__main__':
    phase = sys.argv[1]
    if phase not in ('before', 'after'): raise SystemExit('Use before or after')
    OUT.mkdir(parents=True, exist_ok=True)
    target = OUT / (phase+'.json')
    if phase == 'before' and target.exists(): raise SystemExit('Baseline already exists; refusing to replace it')
    rows = collect()
    target.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({'phase': phase, 'reports': len(rows), 'total_chars': sum(r['length'] for r in rows),
                      'core_visible_chars': sum(r['core_visible'] for r in rows),
                      'reports_with_duplicates': sum(bool(r['duplicate_paragraphs']) for r in rows)}))
    if phase == 'after':
        before = json.loads((OUT/'before.json').read_text(encoding='utf-8'))
        cards = []
        for old, new in zip(before, rows):
            assert (old['lens'], old['concern'], old['topic']) == (new['lens'], new['concern'], new['topic'])
            cards.append('<details><summary>'+escape(new['name']+' · '+NAMES[new['concern']])+f' — 전체 {old["length"]:,} → {new["length"]:,}자 / 핵심 펼침 {old["core_visible"]:,} → {new["core_visible"]:,}자</summary><div class="pair"><article><h2>개선 전</h2>'+old['html']+'</article><article><h2>개선 후</h2>'+new['html']+'</article></div></details>')
        page='<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>무료풀이 개선 전후</title><style>body{margin:32px auto;padding:20px;max-width:1400px;background:#f6f4ee;color:#23372d;font:16px/1.9 system-ui}summary{cursor:pointer;padding:16px;background:#e8eee6}details{margin:14px 0}article{background:white;padding:24px;min-width:0}h2,h3{line-height:1.5}.pair{display:grid;grid-template-columns:1fr 1fr;gap:24px}table{width:100%;font-size:14px}td,th{padding:8px;border-bottom:1px solid #ddd}p{word-break:keep-all;overflow-wrap:anywhere}@media(max-width:850px){.pair{grid-template-columns:1fr}}</style><h1>무료풀이 개선 전후</h1><p>동일한 합성 입력: 1993-11-25 · 여성 · 출생 시간 모름 · 2026-10-12 기준. 20명 × 7개 고민. 접힌 설명도 모두 무료입니다. 로컬 생성문 비교이며 운영 배포나 사용자 만족도 측정 결과가 아닙니다. 글자 수는 HTML 태그를 제외한 값으로, 실제 화면의 줄바꿈과는 다릅니다.</p>'+''.join(cards)+'</html>'
        (OUT/'review.html').write_text(page, encoding='utf-8')
