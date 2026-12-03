from copy import deepcopy
from datetime import date
from itertools import permutations
import pytest
from engine.calendar import build_chart
from engine.features import build_features
from engine.rule_reading import analyze,GROUPS
from engine.report import build_report
from engine.personal_portrait import select as portrait
from engine import paid_pair_decisions as decisions
from engine.paid_specialist_decisions import ROWS
from engine.paid_reading_offer import preview,offer

@pytest.fixture(scope='module')
def charts():
    rows={}
    for year in range(1970,2000):
        for month in (1,4,7,10):
            f=build_features(build_chart(year,month,14,None,None,'F',False),as_of=date(2026,10,7))
            q=portrait(analyze(f,'pungun','love'))
            if q.secondary:rows.setdefault((q.primary,q.secondary),f)
    assert len(rows)==20
    return rows

def test_complete_ordered_pair_library():
    assert set(decisions.DECISIONS)==set(permutations(GROUPS,2))
    paragraphs=[x for row in decisions.DECISIONS.values() for x in row]
    assert len(paragraphs)==len(set(paragraphs))==100
    assert all(len(x)>70 and '. ' in x for x in paragraphs)
    assert set(decisions.REVERSALS)==set(decisions.DECISIONS)
    assert sum(len(x) for x in ROWS.values())==25

@pytest.mark.parametrize('topic',decisions.TOPICS)
def test_real_charts_change_the_actual_decision_not_just_evidence(charts,topic):
    answers=[]
    for pair,f in charts.items():
        p=analyze(f,'pungun',topic);item=decisions.select(p)
        assert tuple(item['pair'])==pair
        assert item['decision']==decisions.DECISIONS[pair][decisions.TOPICS.index(topic)]
        assert item['reversal']==decisions.REVERSALS[pair][0]
        assert all(i in p.facts for i in item['evidence_ids'])
        assert '시주' not in decisions.render(p)
        assert item['preview']==preview(p)
        assert item['reversal'] in offer(p)[1]
        assert item['decision'] in decisions.render(p)
        answers.append(item['decision'])
    assert len(set(answers))==20

@pytest.mark.parametrize('concern,extra,key',[
 ('money',{'choice3':'keep'},'saving'),('money',{'choice':'invest','choice3':'keep'},'invest'),
 ('money',{'choice':'estate','choice3':'keep'},'real_estate'),
 ('work',{'choice':'exam'},'exam'),('health',{},'health'),('real_estate',{},'real_estate')])
def test_specialists_vary_by_natal_role_without_wrong_domain(charts,concern,extra,key):
    values=set()
    for pair,f in charts.items():
        p=analyze(f,'pungun',concern,extra);item=decisions.select(p)
        assert item['topic']==key
        assert item['decision']==ROWS[key][GROUPS.index(pair[0])][0]
        values.add(item['decision'])
        if key=='saving':assert not any(x in item['decision'] for x in ('작업','상품','결과물','승인'))
    assert len(values)==5

def test_same_pair_placement_changes_visible_application(charts):
    p=analyze(next(iter(charts.values())),'pungun','love');q=portrait(p)
    values=[]
    for mode in ('hidden_only','expressed_only','expressed_rooted'):
        changed=deepcopy(p)
        changed.facts['role.'+q.secondary]['value']['mode']=mode
        item=decisions.select(changed)
        assert item['pair']==decisions.select(p)['pair']
        values.append(item['placement'])
        assert item['placement'] in decisions.render(changed)
    assert len(set(values))==3

def test_gate_preview_and_no_task_when_user_rejects(charts):
    for f in charts.values():
        free=build_report(f,'pair-review','pungun','free','love')
        paid=build_report(f,'pair-review','pungun','all','love')
        assert all('data-paid-pair' not in c['html'] for c in free['cuts'])
        body=next(c['html'] for c in paid['cuts'] if c['id']=='concern_pattern')
        teaser=next(c for c in free['locked'] if c['id']=='concern_pattern')
        assert 'data-paid-pair' in body and teaser['reader_teaser'] in body
        assert decisions.render(analyze(f,'pungun','love',revised=True))==''
        assert decisions.render(analyze(f,'pungun','love',{'choice5':'pause'}))==''

def test_no_fabricated_second_role(charts):
    p=deepcopy(analyze(next(iter(charts.values())),'pungun','love'))
    for g in GROUPS:
        p.facts['role.'+g]['value'].update(mode='absent',season=False,stems=[],roots=[],main_roots=[])
    p.facts['role.인성']['value'].update(mode='hidden_only',season=True,roots=['월주'],main_roots=['월주'])
    assert portrait(p).secondary is None
    assert decisions.select(p) is None

def test_followup_changes_with_pair_and_stays_in_correct_concern(charts):
    from engine.paid_pair_followup import ROWS
    assert set(ROWS)==set(decisions.DECISIONS)
    for concern in ('money','love'):
        texts=[]
        for pair,f in charts.items():
            p=analyze(f,'pungun',concern);item=decisions.select(p)
            assert item['followup']==ROWS[pair][0 if concern=='money' else 1]
            assert item['followup'] in decisions.render(p)
            texts.append(item['followup'])
        assert len(set(texts))==20
        if concern=='love':
            assert all(not any(word in text for word in ('견적','지급','상품','고객')) for text in texts)
