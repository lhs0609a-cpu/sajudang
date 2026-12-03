"""Rendered-output contracts, NOT a score for empathy or predictive accuracy."""
from html.parser import HTMLParser
from html import unescape
import re
from collections import Counter

CRITERIA = {
 'one_answer':'첫 문단에 하나의 우선 판단',
 'evidence':'실제 사주 근거와 계산 사실의 연결',
 'interaction':'두 역할의 관계를 설명',
 'answers':'사용자 답 보존 및 생활 적용',
 'scene':'조건으로 제시한 생활 장면',
 'action':'그 판단에 연결된 구체적 실행',
 'counter':'설명이 맞지 않을 조건',
 'period':'실제 시기 비교와 반복 제한',
 'comfort':'실제 존재하는 근거에 연결한 위로',
 'readability':'짧은 문단·근거 접기·말투·본문 반복',
}

class Visible(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True);self.depth=0;self.current=None;self.paragraphs=[]
    def handle_starttag(self,tag,attrs):
        if tag=='details':self.depth+=1
        if tag=='p' and not self.depth:self.current=[]
    def handle_endtag(self,tag):
        if tag=='details':self.depth-=1
        if tag=='p' and self.current is not None:
            self.paragraphs.append(''.join(self.current));self.current=None
    def handle_data(self,data):
        if self.current is not None and not self.depth:self.current.append(data)

def paragraphs(html):
    p=Visible();p.feed(html);return p.paragraphs

def evaluate(report,plan):
    from engine import rule_consultation as c,rule_reading as r
    from engine.rule_speech import render
    from engine.guard import check
    rows={x['id']:x.get('reader_html',x['html']) for x in report['cuts']}
    lens=plan.packet['character']['id']
    core=rows.get('spine_depth','');period=rows.get('spine_scene','')
    core_p=paragraphs(core);period_p=paragraphs(period)
    all_p=sum((paragraphs(rows.get(k,'')) for k in ('spine_depth','concern_scale','concern_turn','spine_scene','lens_bridge','solace','closing_cut')),[])
    full=' '.join(all_p)
    boundary=bool(r.boundary_action(plan))
    rendered=lambda s:unescape(render(s,lens))
    fact_ids={x['id'] for x in plan.packet['facts']}
    data=report.get('reading_basis',{}).get('interpretation',{})
    parts={x['kind']:x for x in c.nodes(plan)}
    expected=c.frame(plan)
    no_duplicate=len(all_p)==len(set(all_p))
    sentences=[x.strip() for t in all_p for x in re.split(r'(?<=[.!?])\s+',t) if x.strip()]
    # Quoted selections can be longer; readers' options must remain verbatim.
    prose=[t for t in all_p if not t.startswith('직접 고른 고민')]
    checks={
     'one_answer': bool(core_p) and core_p[0]==rendered(r.conclusion(plan)) and sum(x['selected'] for x in data.get('alternatives',[]))==1,
     'evidence': data.get('fingerprint')==plan.packet['fingerprint'] and set(data.get('evidence_ids',[]))<=fact_ids and rendered(r.proof(plan)) in unescape(core) and all(set(n['evidence_ids'])<=fact_ids for n in parts.values()),
     'interaction': rendered(c.relation(plan)) in core_p and plan.source!=plan.target,
     'answers': all(x['value']['answer'] in unescape(core) for x in plan.packet['facts'] if x['kind']=='user_disclosure') and (not c.constraint(plan) or rendered(c.constraint(plan)) in core_p),
     'scene': boundary or (rendered(c.scene(plan)) in core_p and expected.document in rendered(c.scene(plan)) and ('다면' in c.scene(plan) or '더라도' in c.scene(plan))),
     'action': rendered(r.boundary_action(plan) if boundary else c.action(plan)) in core_p and (boundary or expected.document in c.action(plan)),
     'counter': boundary or (rendered(c.counter(plan)) in core_p and '다면' in c.counter(plan)),
     'period': all(str(plan.facts[k]['value'].get('start_year',plan.facts[k]['value'].get('year',''))) in period for k in plan.packet['period_ids']) and len(period_p)==len(set(period_p)) and bool(period_p),
     'comfort': rendered(c.acknowledgment(plan)) in paragraphs(rows.get('solace','')) and any(x['value'].get('mode')!='absent' for x in plan.packet['facts'] if x['id'].startswith('role.')),
     'readability': no_duplicate and '<details' in core and max(map(len,prose),default=0)<=240 and max(map(len,sentences),default=0)<=90 and check(full)[0] and not any(x in full for x in ('지급일으로','통로을','기준과과')),
    }
    return dict(passed=all(checks.values()),checks=checks,
      failed=[k for k,v in checks.items() if not v],max_paragraph=max(map(len,prose),default=0),
      max_sentence=max(map(len,sentences),default=0),visible_characters=len(full),duplicate_paragraphs=[p for p,n in Counter(all_p).items() if n>1])
