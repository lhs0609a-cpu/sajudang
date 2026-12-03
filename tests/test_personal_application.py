"""The free answer, purchase promise and entitled continuation must agree."""
from html import unescape
import json
import pytest
from test_paid_signature import charts
from engine.rule_reading import analyze, RuleContext
from engine.self_knowledge import build
from engine.self_knowledge_application import ACTIONS
from engine.self_knowledge_branches import CRITERIA
from engine.report import build_report
from engine.first_reading_teaser import segment
from engine.teaser_story import story
from engine.guard import scan


@pytest.mark.parametrize('choice', ['a', 'b'])
def test_confirmed_reason_action_and_paid_promise_remain_identical(charts, choice):
    for pair, f in charts.items():
        p=analyze(f,'pungun','work',{'choice':'exam'})
        item=build(p)
        application=item['application'][choice]
        assert application['action']==ACTIONS[pair][0 if choice=='a' else 1]
        assert all(criterion in application['distinction'] for criterion in CRITERIA[pair])
        extras={'topic':{'choice':'exam'},'self_knowledge':{'id':item['id'],'answer':'yes','choice':choice}}
        free=build_report(f,'application','pungun','free','work',extras=extras)
        full=build_report(f,'application','pungun','all','work',extras=extras)
        cut=next(c for c in free['locked'] if c['id']=='concern_pattern')
        body=next(c['html'] for c in full['cuts'] if c['id']=='concern_pattern')
        paid=free['free_journey']['paid']
        assert cut['reader_question']==paid['question']==application['question']
        assert cut['reader_deliverable']==paid['next_reason']
        assert application['reason'] in paid['free_answer']
        assert application['action'] in body
        assert all(point in unescape(body) for point in paid['answer_points'])
        assert unescape(cut['teaser']) in unescape(body)
        assert '① 확인 뒤 부담이 줄었다면' not in json.dumps(free,ensure_ascii=False)
        assert not scan(free) and not scan(full)


@pytest.mark.parametrize('answer,choice', [('no','a'),('unsure','b'),('yes','neither')])
def test_unconfirmed_reasons_never_sell_a_confirmed_followthrough(charts,answer,choice):
    f=next(iter(charts.values()));item=build(analyze(f,'pungun','money'))
    extras={'self_knowledge':{'id':item['id'],'answer':answer,'choice':choice}}
    free=build_report(f,'no','pungun','free','money',extras=extras)
    full=build_report(f,'no','pungun','all','money',extras=extras)
    body=next(c['html'] for c in full['cuts'] if c['id']=='concern_pattern')
    assert '① 확인 뒤 부담이 줄었다면' not in body
    assert '아직 확인하지 않은 이유' in free['free_journey']['paid']['question']


def test_timing_purchase_keeps_timing_question(charts):
    f=next(iter(charts.values()));topic={'choice5':'compare'}
    item=build(analyze(f,'pungun','money',topic))
    free=build_report(f,'time','pungun','free','money',extras={'topic':topic,'self_knowledge':{'id':item['id'],'answer':'yes','choice':'a'}})
    offer=free['free_journey']['paid']
    assert offer['chapter_id']=='daeun_now'
    cut=next(c for c in free['locked'] if c['id']=='daeun_now')
    assert offer['question']==cut['reader_question']


def test_non_self_first_reading_gives_complete_answer_and_evidence(charts):
    f=next(iter(charts.values()))
    for lens in ('yeondam','wolha'):
        p=analyze(f,lens,'love');ctx=RuleContext(f,lens,'love')
        for stage in ('portrait','0','2'):
            html=unescape(segment(ctx,stage)['html'])
            assert story(p,stage).sentence in html
            assert 'teaser-mask' not in html
            assert '이 해석을 고른 근거' in html
