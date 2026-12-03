from copy import deepcopy
from datetime import date
import pytest
from engine.calendar import build_chart
from engine.features import build_features
from engine.rule_reading import analyze
from engine.report import build_report
from engine import personal_portrait as portrait,portrait_specificity as specificity
from engine import paid_decision_comparison as comparison
from engine.evidence_packet import LENS_AXES

@pytest.fixture(scope='module')
def f():return build_features(build_chart(1993,11,25,None,None,'F',False),as_of=date(2026,10,7))

def test_same_pair_different_actual_placements_change_advice():
    cases={}
    for year in range(1970,2000):
        for month in (1,4,7,10):
            f=build_features(build_chart(year,month,14,None,None,'F',False),as_of=date(2026,10,7))
            p=analyze(f,'pungun','love');q=portrait.select(p)
            item=specificity.select(p,q)
            if not item:continue
            cases.setdefault((q.primary,q.secondary),{})[item['mode']]=item
            assert all(i in p.facts for i in item['evidence_ids'])
            assert '시주' not in item['proof']
    varying=[modes for modes in cases.values() if len(modes)>1]
    assert varying
    for modes in varying:
        assert len({x['correction'] for x in modes.values()})==len(modes)
        assert len({x['alternative'] for x in modes.values()})==len(modes)

def test_expressed_and_rooted_does_not_repeat_deficit_advice(f):
    p=analyze(f,'pungun','love');q=portrait.select(p);changed=deepcopy(p)
    changed.facts['role.'+q.secondary]['value'].update(mode='expressed_rooted',stems=['년주'],roots=['일주'])
    item=specificity.select(changed,q)
    assert '이미 쓰는 기준' in item['title']
    assert '처음부터 표현법이나 준비법을 모르는 사람' in item['correction']
    assert '년주' in item['proof'] and '일주' in item['proof']

@pytest.mark.parametrize('concern',['money','work','love','people','dir','health','real_estate'])
@pytest.mark.parametrize('lens',LENS_AXES)
def test_paid_comparison_uses_actual_selected_rule_and_stays_locked(f,concern,lens):
    p=analyze(f,lens,concern)
    chosen=comparison.select(p)
    assert chosen['route']==comparison.PRIORITIES[p.decision][0]
    assert chosen['evidence_ids']==p.evidence_ids
    free=build_report(f,'depth-value-review',lens,'free',concern)
    paid=build_report(f,'depth-value-review',lens,'all',concern)
    assert not any('data-paid-route' in c['html'] for c in free['cuts'])
    chapter=next(c for c in paid['cuts'] if c['id']=='concern_pattern')
    assert 'data-paid-route="'+chosen['route']+'"' in chapter['html']
    assert '어떤 사실이 나오면 판단을 바꿔야 하나요?' in chapter['html']
    assert '이 비교로 결론내리지 않아야 하는 경우' in chapter['html']

@pytest.mark.parametrize('concern,topic,key',[
 ('money',{'choice':'invest','choice3':'keep'},'invest'),
 ('money',{'choice':'estate','choice3':'keep'},'real_estate'),
 ('money',{'choice':'pay','choice3':'keep'},'saving'),
 ('work',{'choice':'exam'},'exam')])
def test_specialist_tradeoff_keeps_selected_topic(f,concern,topic,key):
    p=analyze(f,'pungun',concern,topic)
    assert comparison.select(p)['topic']==key
    assert comparison.select(p)['row']==comparison.CASES[key]
    from engine.rule_consultation import frame
    if key in ('invest','real_estate'):
        assert frame(p,'재성').finish!='지출 뒤 남길 금액'
    if key=='real_estate':assert frame(p,'재성').finish=='보유하는 동안 필요한 비용'

def test_rest_and_rejection_never_add_decision_tasks(f):
    for p in (analyze(f,'pungun','love',{'choice5':'pause'}),analyze(f,'pungun','love',revised=True)):
        assert comparison.render(p)==''
        assert specificity.render(p,portrait.select(p))==''

def test_secondary_placement_is_not_invented_when_absent(f):
    from dataclasses import replace
    p=analyze(f,'pungun','love');q=replace(portrait.select(p),secondary=None)
    assert specificity.select(p,q) is None

def test_same_selected_rule_can_have_different_actual_comparison(f):
    other=build_features(build_chart(1970,1,14,None,None,'F',False),as_of=date(2026,10,7))
    a=analyze(f,'pungun','love');b=analyze(other,'pungun','love')
    assert a.decision==b.decision
    assert comparison.interaction(a)!=comparison.interaction(b)
    assert comparison.render(a)!=comparison.render(b)
