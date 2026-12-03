from datetime import date
import pytest
from engine.calendar import build_chart
from engine.features import build_features
from engine.rule_reading import analyze
from engine.report import build_report
from engine.evidence_packet import LENS_AXES
from engine import free_decision_depth as depth,personal_portrait as portrait

@pytest.fixture(scope='module')
def f():return build_features(build_chart(1993,11,25,None,None,'F',False),as_of=date(2026,10,7))

@pytest.mark.parametrize('concern',['money','work','love','people','dir','health','real_estate'])
@pytest.mark.parametrize('lens',LENS_AXES)
def test_every_reader_exposes_complete_decision_reading_for_free(f,concern,lens):
    report=build_report(f,'free-depth-test',lens,'free',concern)
    core=next(c['html'] for c in report['cuts'] if c['id']=='spine_depth')
    assert 'data-free-decision-depth="free-decision-depth-v1"' in core
    assert '같은 고민에서도 두 선택의 대가는 다릅니다' in core
    assert '이 설명을 더 적용하지 않아야 하는 경우' in core
    assert 'daeun_now' not in [c['id'] for c in report['cuts']]

@pytest.mark.parametrize('concern,topic,key',[
 ('money',{'choice':'pay','choice3':'keep'},'saving'),
 ('money',{'choice':'invest','choice3':'keep'},'invest'),
 ('money',{'choice':'estate'},'real_estate'),
 ('work',{'choice':'exam'},'exam')])
def test_subtopic_gets_its_own_alternatives(f,concern,topic,key):
    p=analyze(f,'pungun',concern,topic);body=depth.render(p)
    assert depth.TOPICS[key]['question'] in body
    assert depth.TOPICS[key]['yes'] in body
    assert depth.TOPICS[key]['no'] in body
    assert depth.TOPICS['money']['question'] not in body

def test_environment_is_natal_not_chosen_by_concern(f):
    roles=[]
    for c in ('money','love','work'):
        p=analyze(f,'pungun',c);q=portrait.select(p);roles.append(q.primary)
        assert depth.ENVIRONMENTS[q.primary][1] in depth.render(p)
        if q.secondary:assert depth.SECOND_CHECK[q.secondary][1] in depth.render(p)
    assert len(set(roles))==1

@pytest.mark.parametrize('topic',[{'choice5':'pause'},{'choice4':'overloaded','choice5':'pause'}])
def test_rest_never_adds_a_workbook(f,topic):
    p=analyze(f,'pungun','money',topic)
    assert depth.render(p)==''

def test_revision_never_adds_a_workbook(f):
    assert depth.render(analyze(f,'pungun','money',revised=True))==''

def test_paying_does_not_change_the_free_answer(f):
    reports=[build_report(f,'same-chart','pungun',tier,'money') for tier in ('free','one','all')]
    bodies=[next(c['html'] for c in report['cuts'] if c['id']=='spine_depth') for report in reports]
    assert bodies[0]==bodies[1]==bodies[2]

def test_topics_have_complete_distinct_branches():
    assert len(depth.TOPICS)==10
    for t in depth.TOPICS.values():
        assert all(len(t[k])>80 for k in ('yes','later','no','record','stop'))
        assert len({t[k] for k in ('yes','later','no')})==3
