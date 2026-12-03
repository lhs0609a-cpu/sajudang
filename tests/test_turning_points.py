from copy import deepcopy
from datetime import date
import pytest
from engine.calendar import build_chart
from engine.features import build_features
from engine.rule_reading import analyze
from engine import personal_portrait as portrait, portrait_lived_reading as lived
from engine import portrait_turning_points as turning
from engine import portrait_concern_links as links

def context(year=1993, month=11, day=25, concern='money', topic=None):
    f=build_features(build_chart(year,month,day,None,None,'F',False),as_of=date(2026,10,7))
    return analyze(f,'pungun',concern,topic)

def test_real_charts_change_the_mechanism_not_only_the_title():
    groups={}
    for year in range(1970,2000):
        for month in (1,4,7,10):
            p=context(year,month,14);q=portrait.select(p)
            point=turning.select(p,q)
            if not point:continue
            groups[(q.primary,q.secondary)]=point
            selected=lived.select(p,q)['scene']
            assert selected[1]+' '+selected[2]==links.LINKS[point['key']][0]
            assert all(ident in p.facts for ident in point['evidence_ids'])
    assert len(groups)>=15
    for (primary,secondary),point in groups.items():
        inverse=groups.get((secondary,primary))
        if inverse:
            assert point['scene']!=inverse['scene']
            assert point['cost']!=inverse['cost']
            assert point['action']!=inverse['action']

def test_motive_is_not_chosen_by_the_users_concern():
    points=[]
    for concern in ('money','work','love','people','dir'):
        p=context(concern=concern);q=portrait.select(p)
        point=lived.select(p,q)['turning_point']
        points.append((point['key'],point['evidence_ids']))
    assert all(p==points[0] for p in points)

@pytest.mark.parametrize('concern,topic',[
 ('work',{'choice':'exam'}),('money',{'choice':'invest'}),
 ('money',{'choice':'estate'}),('money',{'choice3':'keep'}),
 ('health',None),('real_estate',None)])
def test_specialist_question_keeps_its_context(concern,topic):
    p=context(concern=concern,topic=topic)
    assert lived.select(p,portrait.select(p))['turning_point'] is None

def test_limited_support_changes_action():
    p=context();q=portrait.select(p);other=deepcopy(p)
    for group in ('비겁','인성'):other.facts['role.'+group]['value']['counted']=0
    for group in ('식상','재성','관성'):other.facts['role.'+group]['value']['counted']=4
    other.facts['chart.strength']['value']['classification']='신약'
    point=turning.select(other,q)
    assert point['limited']
    assert point['action']==turning.combinations.CAPACITY[q.primary][1]

def test_saving_does_not_get_the_salary_negotiation_scene():
    p=context(topic={'choice':'pay','choice3':'keep'});q=portrait.select(p)
    scene=lived.select(p,q)['scene']
    application=portrait.base_application(p,q)
    assert scene[0]==application.title
    assert scene[1]==application.scene

def test_authored_pairs_have_different_counterexamples():
    assert set(turning.READINGS)==set(turning.combinations.DIRECTED)
    assert len({r[2] for r in turning.READINGS.values()})==20
    assert all(len(r)==3 and all(len(s)>70 for s in r) for r in turning.READINGS.values())

def test_rest_and_rejection_do_not_show_new_tasks():
    p=context(topic={'choice5':'pause'})
    assert lived.render(p,portrait.select(p))==''
    assert portrait.audit(p)['turning_point'] is None
