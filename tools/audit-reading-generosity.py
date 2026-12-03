"""Measure actual visible prose, excluding collapsed evidence and markup."""
import json, sys
from datetime import date
from html.parser import HTMLParser
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'services/api'))
from engine.calendar import build_chart
from engine.features import build_features
from engine.rule_reading import RuleContext,NAMES
from engine.concern_reading import present_hook_segments
from engine.report import build_report

class Visible(HTMLParser):
    def __init__(self):
        super().__init__();self.depth=0;self.parts=[];self.paragraphs=[];self.current=None
    def handle_starttag(self,tag,attrs):
        if tag=='details':self.depth+=1
        if tag=='p' and not self.depth:self.current=[]
    def handle_endtag(self,tag):
        if tag=='details':self.depth-=1
        if tag=='p' and self.current is not None:
            self.paragraphs.append(''.join(self.current));self.current=None
    def handle_data(self,data):
        if not self.depth:
            self.parts.append(data)
            if self.current is not None:self.current.append(data)

def text(html):
    v=Visible();v.feed(html);return v

OUT=ROOT/'output/reading-value-20261006'
OUT.mkdir(parents=True,exist_ok=True)
rows=[];samples=[]
for birth in [(1993,11,25,None,None,'F'),(1987,6,12,14,30,'M'),(2001,2,3,8,0,'F')]:
    f=build_features(build_chart(*birth,hour_known=birth[3] is not None),as_of=date(2026,10,6))
    for concern in NAMES:
        topic={'choice':'pay','choice3':'keep'} if concern=='money' else None
        ctx=RuleContext(f,'pungun',concern,topic)
        previews=present_hook_segments(ctx,[])
        report=build_report(f,'generosity-review','pungun','free',concern,extras={'topic':topic})
        cuts={c['id']:c['html'] for c in report['cuts'] if c['id'] in ('spine_depth','concern_scale','concern_turn','spine_scene','lens_bridge')}
        parsed={key:text(html) for key,html in cuts.items()}
        paragraphs=[p for v in parsed.values() for p in v.paragraphs]
        rows.append(dict(birth=list(birth),concern=concern,
            preview_chars=sum(len(''.join(text(p['html']).parts)) for p in previews),
            free_chars=sum(len(''.join(p.parts)) for p in parsed.values()),
            free_paragraphs=len(paragraphs),duplicate_paragraphs=len(paragraphs)-len(set(paragraphs)),
            chapter_chars={key:len(''.join(v.parts)) for key,v in parsed.items()}))
        if birth[0]==1993:samples.append(dict(concern=concern,previews=previews,cuts=cuts))
name=sys.argv[1] if len(sys.argv)>1 else 'current'
(OUT/(name+'-metrics.json')).write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
(OUT/(name+'-samples.json')).write_text(json.dumps(samples,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(dict(samples=len(rows),preview_range=[min(r['preview_chars'] for r in rows),max(r['preview_chars'] for r in rows)],
    free_range=[min(r['free_chars'] for r in rows),max(r['free_chars'] for r in rows)],
    paragraphs_range=[min(r['free_paragraphs'] for r in rows),max(r['free_paragraphs'] for r in rows)],
    duplicate_paragraphs=sum(r['duplicate_paragraphs'] for r in rows)),ensure_ascii=False))
