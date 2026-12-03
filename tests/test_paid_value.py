"""Purchase promises must be fulfilled, grounded and distinct from free copy."""
from copy import deepcopy
from datetime import date
import re
from collections import Counter
from html import unescape

import pytest

from engine.calendar import build_chart
from engine.features import build_features
from engine.report import build_report
from engine.rule_reading import analyze
from engine.guard import SAFE_FALLBACK
from engine.paid_decision_brief import select, render, CASES
from engine.paid_period_comparison import select as periods, render as period_render

TOPICS=[('money',{'choice':'pay'},'salary'),('money',{'choice':'biz'},'money'),
        ('money',{'choice3':'keep'},'saving'),('money',{'choice':'invest','choice3':'keep'},'invest'),
        ('money',{'choice':'estate'},'real_estate'),('work',{},'work'),('work',{'choice':'exam'},'exam'),
        ('love',{},'love'),('people',{},'people'),('dir',{},'dir'),('health',{},'health')]

@pytest.fixture(params=[(1993,11,25),(1978,7,31),(1984,4,5)])
def chart(request):
    return build_features(build_chart(*request.param,None,None,'F',False),as_of=date(2026,10,12))

@pytest.mark.parametrize('concern,topic,key',TOPICS)
def test_purchased_answer_delivers_promised_comparison_without_leaking_it(chart,concern,topic,key):
    p=analyze(chart,'pungun',concern,topic)
    item=select(p)
    assert item['key']==key
    assert item['evidence_ids'] and set(item['evidence_ids'])<=p.facts.keys()
    body=render(p)
    assert all(x in body for x in (item['case'].a_when,item['case'].b_when,item['case'].a_cost,item['case'].b_cost,item['case'].result))
    assert '가상의' in body and '미확정' in body
    free=build_report(chart,'value-gate','pungun','free',concern,extras={'topic':topic})
    paid=build_report(chart,'value-gate','pungun','one',concern,extras={'topic':topic})
    for report in (free,paid):
        assert SAFE_FALLBACK not in str(report['cuts'])
    locked=next(c for c in free['locked'] if c['id']=='concern_pattern')
    core=next(c for c in paid['cuts'] if c['id']=='concern_pattern')
    assert item['case'].question in locked['reader_deliverable']
    assert 'data-paid-brief=' in core['reader_html']
    assert not any('data-paid-brief=' in c['html'] for c in free['cuts'])
    assert item['case'].scene not in str(free)
    # A real excerpt occurs once, not as a summary repeated above the answer.
    excerpt=unescape(re.sub('<[^>]+>','',locked['reader_teaser']))
    plain=unescape(re.sub('<[^>]+>','',core['reader_html']))
    assert plain.count(excerpt)==1
    paragraphs=[unescape(re.sub('<[^>]+>','',s)).strip() for s in re.findall(r'<p\b[^>]*>(.*?)</p>',core['reader_html'],re.S)]
    assert not [s for s,n in Counter(paragraphs).items() if n>1 and len(s)>25]

def test_route_changes_when_evidence_changes_not_when_name_changes(chart):
    p=analyze(chart,'pungun','work')
    expected={'hidden_unexpressed':'A','visible_unrooted':'B','supported':'trial'}
    for decision,route in expected.items():
        changed=deepcopy(p);changed.decision=decision
        assert select(changed)['route']==route
        assert f'data-decision-route="{route}"' in render(changed)

def test_period_comparison_uses_actual_dates_and_does_not_invent_missing_period(chart):
    p=analyze(chart,'pungun','love')
    item=periods(p)
    assert item
    text=period_render(p)
    for period in (item['current'],item['upcoming']):
        assert f'{period["start_year"]}~{period["end_year"]}년' in text
    p.facts.pop('period.next_decade')
    assert periods(p) is None and period_render(p)==''

@pytest.mark.parametrize('topic',[{'choice5':'pause'},{'choice4':'overloaded'},{'choice4':'refuse'}])
def test_rest_and_decline_do_not_add_a_paid_workbook(chart,topic):
    p=analyze(chart,'pungun','money',topic)
    from engine.rule_reading import boundary_action
    if not boundary_action(p):
        p=analyze(chart,'pungun','money',revised=True)
    assert select(p) is None and render(p)==period_render(p)==''

def test_cases_do_not_turn_one_situation_into_every_concern():
    assert len(CASES)==11
    assert len({c.scene for c in CASES.values()})==11
    for key in ('love','people'):
        assert all(x not in CASES[key].scene for x in ('급여','투자','교재'))
    assert '50만 원' in CASES['money'].scene and '17,857원' in CASES['money'].scene
