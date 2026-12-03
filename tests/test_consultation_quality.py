"""Acceptance tests for the reader-facing argument, including negative controls."""
from datetime import date
from dataclasses import replace
from copy import deepcopy
from pathlib import Path
import sys
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from consultation_quality import evaluate,paragraphs
from engine.calendar import build_chart
from engine.features import build_features
from engine import rule_reading as r,rule_consultation as c
from engine.report import build_report
from engine.rule_speech import render
from engine.evidence_packet import LENS_AXES
from engine.topic import CONCERNS

@pytest.fixture(scope='module')
def f():return build_features(build_chart(1993,11,25,None,None,'F',False),as_of=date(2026,10,5))

def report(f,concern='money',lens='pungun',topic=None):
    return build_report(f,'quality',lens,'free',concern,extras={'topic':topic or {}})

@pytest.mark.parametrize('concern',CONCERNS)
@pytest.mark.parametrize('lid',LENS_AXES)
def test_rendered_report_meets_each_design_contract(f,concern,lid):
    p=r.analyze(f,lid,concern)
    result=evaluate(report(f,concern,lid),p)
    assert result['passed'],result

def test_missing_scene_action_and_counter_cannot_receive_a_passing_score(f):
    p=r.analyze(f,'pungun','money');out=report(f)
    row=next(x for x in out['cuts'] if x['id']=='spine_depth')
    for key in ('html','reader_html'):
        for text in (c.scene(p),c.action(p),c.counter(p)):
            row[key]=row[key].replace(render(text,'pungun'),'')
    score=evaluate(out,p)
    assert not score['passed']
    assert {'scene','action','counter'}<=set(score['failed'])

def test_unchanged_counts_different_placement_changes_advice_not_just_evidence(f,monkeypatch):
    import engine.evidence_packet as ep
    original=ep.role_evidence
    results=[]
    for stems,roots in [(('월주',),()),((),('월주',))]:
        def altered(chart):
            rows=original(chart);rows['재성']=replace(rows['재성'],stems=stems,roots=roots,main_roots=(),season=False)
            return rows
        monkeypatch.setattr(ep,'role_evidence',altered)
        p=r.analyze(f,'pungun','money',{'choice3':'earn'})
        results.append((p.decision,c.action(p),c.scene(p),c.counter(p)))
    assert results[0][0]=='visible_unrooted' and results[1][0]=='hidden_unexpressed'
    assert all(results[0][i]!=results[1][i] for i in (1,2,3))
    assert '누가, 언제' in results[0][1] and '한 줄로' in results[1][1]

def test_money_source_changes_the_real_object_not_only_quoted_answer(f):
    a=r.analyze(f,'pungun','money',{'choice':'pay','choice3':'earn'})
    b=r.analyze(f,'pungun','money',{'choice':'biz','choice3':'earn'})
    assert a.decision==b.decision
    assert '급여' in c.action(a) and '견적' in c.action(b)
    assert c.scene(a)!=c.scene(b)
    assert a.facts['role.재성']==b.facts['role.재성']

def test_user_reported_constraint_changes_application_without_becoming_chart_fact(f):
    a=r.analyze(f,'pungun','money',{'choice2':'people'})
    b=r.analyze(f,'pungun','money',{'choice2':'stay'})
    assert c.constraint(a)!=c.constraint(b)
    assert '다른 사람' in c.constraint(a) and '반복 지출' in c.constraint(b)
    assert a.facts['input.choice2']['kind']=='user_disclosure'
    assert a.evidence_ids==b.evidence_ids

def test_same_incoming_role_is_not_three_identical_paragraphs(f):
    p=r.analyze(f,'pungun','money')
    roles=[p.facts[k]['value']['group'] for k in p.packet['period_ids']]
    assert len(set(roles))==1  # This fixture exposed the production repetition.
    prose=paragraphs(c.periods(p))
    assert len(prose)==len(set(prose))
    assert '2017년부터 2026년' in c.periods(p) and '2027년부터 2036년' in c.periods(p)
    assert '충' in c.periods(p) and '합' in c.periods(p)

@pytest.mark.parametrize('topic',[{'choice5':'pause'},{'choice4':'overloaded'}])
def test_rest_removes_scene_exercise_and_paid_recommendation(f,topic):
    p=r.analyze(f,'pungun','money',topic)
    kinds={x['kind'] for x in c.nodes(p)}
    assert not kinds & {'scene','action','counter'}
    out=report(f,topic=topic)
    assert not out['practice']['suggestion_available'] and out['free_journey']['paid'] is None
    assert evaluate(out,p)['passed']

def test_rejected_interpretation_is_not_smuggled_back_as_a_scene(f):
    p=r.analyze(f,'pungun','money',revised=True)
    rows=c.nodes(p)
    assert not {'scene','action','counter'} & {x['kind'] for x in rows}
    assert '보류' in c.headline(p)
    assert '한 줄로 적어' not in c.core(p)

def test_case_and_honorific_grammar_preserves_quotes(f):
    assert r.particle('지급일',('으로','로'))=='지급일로'
    assert r.particle('금액',('으로','로'))=='금액으로'
    original='“읽습니다”는 선택지입니다. 이렇게 읽습니다. 한 줄로 적으십시오.'
    text=render(original,'pungun')
    assert '“읽습니다”' in text and '읽소.' in text and '적으시오.' in text

def test_http_response_is_the_same_reading_that_was_audited():
    from fastapi.testclient import TestClient
    from main import app
    from engine.features import Features
    with TestClient(app) as client:
        chart=client.post('/v1/chart',json=dict(year=1993,month=11,day=25,hour=None,minute=None,sex='F',hour_known=False,birth_city='서울')).json()
        f=Features(**chart['features'])
        for concern in CONCERNS:
            payload=dict(chart_id=chart['chart_id'],lens_id='pungun',concern=concern,tier='free')
            response=client.post('/v1/report',json=payload)
            assert response.status_code==200
            result=evaluate(response.json(),r.analyze(f,'pungun',concern))
            assert result['passed'],result

def test_all_five_answers_stay_verbatim_without_one_long_sentence(f):
    topic={'choice':'pay','choice2':'people','choice3':'earn','choice4':'ready','choice5':'compare'}
    p=r.analyze(f,'pungun','money',topic)
    result=evaluate(report(f,topic=topic),p)
    assert result['passed'],result
    assert result['max_sentence']<=90
    text=c.disclosure(p)
    assert all(p.facts[k]['value']['answer'] in text for k in p.packet['user_disclosure_ids'])
