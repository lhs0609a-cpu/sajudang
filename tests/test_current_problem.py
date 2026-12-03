from html import unescape
import json
import pytest
from test_paid_signature import charts
from engine.rule_reading import analyze
from engine.self_knowledge import build
from engine.self_current_problem import CASES,clean,resolved,spec,paid,VERSION
from engine.report import build_report
from engine.guard import scan
from engine.first_reading_teaser import segment
from engine.rule_reading import RuleContext

TOPICS={'saving':('money',{'choice3':'keep'}),'money':('money',{'choice':'pay'}),'biz':('money',{'choice':'biz'}),'invest':('money',{'choice':'invest'}),'work':('work',{}),'exam':('work',{'choice':'exam'}),'love':('love',{}),'people':('people',{}),'dir':('dir',{}),'health':('health',{}),'real_estate':('real_estate',{})}

@pytest.mark.parametrize('topic',list(TOPICS))
def test_every_situation_reason_has_own_free_and_paid_followthrough(charts,topic):
    f=next(iter(charts.values()));concern,choice=TOPICS[topic]
    p=analyze(f,'pungun',concern,choice);item=build(p)
    assert item['problem']['topic']==topic
    first=unescape(segment(RuleContext(f,'pungun',concern,choice),'portrait')['html'])
    assert all(c['label'] in first for c in CASES[topic].values())
    assert '고른 고민에 연결하면' not in first
    for situation,c in CASES[topic].items():
        bodies=[]
        for ix,reason in enumerate(('a','b')):
            raw=dict(id=item['id'],answer='unsure',problem=dict(version=VERSION,topic=topic,situation=situation,reason=reason))
            extras=dict(topic=choice,self_knowledge=raw)
            free=build_report(f,'problem','pungun','free',concern,extras=extras)
            full=build_report(f,'problem','pungun','all',concern,extras=extras)
            freebody=unescape(next(x['html'] for x in free['cuts'] if x['id']=='spine_depth'))
            body=unescape(next(x['html'] for x in full['cuts'] if x['id']=='concern_pattern'))
            offer=free['free_journey']['paid']
            assert c['reasons'][ix]['insight'] in freebody
            assert c['reasons'][ix]['action'] in freebody
            assert c['reasons'][ix]['step'] in body
            assert c['reasons'][1-ix]['step'] not in body
            assert c['reasons'][ix]['step'] not in json.dumps(free,ensure_ascii=False)
            assert all(point in body for point in offer['answer_points'])
            assert offer['question'] in body and c['stop'] in body
            assert unescape(next(x['teaser'] for x in free['locked'] if x['id']=='concern_pattern')) in body
            assert not scan(free) and not scan(full)
            bodies.append(body)
        assert bodies[0]!=bodies[1]

@pytest.mark.parametrize('value',[{'situation':'unknown'},{'situation':'support'},{'situation':'support','reason':'unknown'}])
def test_unconfirmed_reason_never_gets_a_personal_paid_pitch(charts,value):
    f=next(iter(charts.values()));p=analyze(f,'pungun','money',{'choice3':'keep'});item=build(p)
    raw=dict(id=item['id'],answer='yes',choice='b',problem=dict(version=VERSION,topic='saving',**value))
    report=build_report(f,'unknown','pungun','free','money',extras={'topic':{'choice3':'keep'},'self_knowledge':raw})
    offer=report['free_journey']['paid']
    assert offer and '답변 없이 읽는 상황별 비교' in offer['next_reason']
    assert '직접 고른 이유' not in offer['free_answer']
    full=build_report(f,'unknown','pungun','one','money',extras={'topic':{'choice3':'keep'},'self_knowledge':raw})
    body=' '.join(x['html'] for x in full['cuts'] if x['id']=='concern_pattern')
    assert offer['question'] in body
    assert all(point in body for point in offer['answer_points'])
    for case in CASES['saving'].values():
        assert case['stop'] in body
        assert all(reason['step'] in body for reason in case['reasons'])

@pytest.mark.parametrize('field,value',[('version','old'),('topic','exam'),('situation','bogus')])
def test_stale_or_invalid_context_is_rejected(charts,field,value):
    p=analyze(next(iter(charts.values())),'pungun','money',{'choice3':'keep'});item=build(p)
    raw=dict(version=VERSION,topic='saving',situation='support',reason='b');raw[field]=value
    p.packet['self_response']={'id':item['id'],'problem':raw}
    assert clean(p,item) is None

def test_wrong_chart_identity_is_rejected(charts):
    p=analyze(next(iter(charts.values())),'pungun','money',{'choice3':'keep'});item=build(p)
    p.packet['self_response']={'id':'wrong','problem':dict(version=VERSION,topic='saving',situation='support',reason='b')}
    assert resolved(p,item) is None
