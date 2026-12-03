import json
from html import unescape
import pytest
from test_paid_signature import charts
from engine.rule_reading import analyze
from engine.self_knowledge import build
from engine.self_recognition import SCENES,VERSION,clean,selected
from engine.self_knowledge_narrative import answer
from engine.self_knowledge_paid import sections
from engine.report import build_report
from engine.guard import scan


def response(item,choice='a',outcome='eases'):
    return dict(id=item['id'],answer='yes',choice=choice,recognition=dict(version=VERSION,reason=choice,outcome=outcome))


@pytest.mark.parametrize('choice',['a','b'])
def test_every_pair_uses_observation_to_change_interpretation(charts,choice):
    assert set(SCENES)==set(charts)
    for pair,f in charts.items():
        p=analyze(f,'pungun','work',{'choice':'exam'});item=build(p)
        data=item['recognition']
        assert SCENES[pair][0] in data['question']
        results=data['branches'][choice]
        assert len({r['insight'] for r in results.values()})==4
        assert len({r['action'] for r in results.values()})==4
        for outcome in ('eases','persists','mixed'):
            p.packet['self_response']=response(item,choice,outcome)
            confirmed=answer(p,item)
            observed=selected(item,confirmed)
            assert observed==results[outcome]
            direct,panels,points=sections(p,item,confirmed)
            assert direct!=observed['insight']
            from engine.self_personal_protocol import SELF_DIRECTED
            assert SELF_DIRECTED[pair][1] in str(panels)
            assert observed['insight'] not in str(panels)
            assert all(x in [title for title,_ in panels] for x in points)
            assert item['application'][choice]['reason'] in str(panels)
        # The experience changes the explanation, not just a heading.
        for key in ('value','loop','relationship','strength'):
            assert results['eases']['chapters'][key]!=results['persists']['chapters'][key]


@pytest.mark.parametrize('outcome',['eases','persists','mixed','unknown'])
def test_report_offer_preview_and_paid_chapters_keep_observed_response(charts,outcome):
    f=charts[('식상','인성')];p=analyze(f,'pungun','money');item=build(p)
    extras={'self_knowledge':response(item,'a',outcome)}
    free=build_report(f,'observed','pungun','free','money',extras=extras)
    full=build_report(f,'observed','pungun','all','money',axis4='INFP',extras=extras)
    offer=free['free_journey']['paid'];cut=next(c for c in free['locked'] if c['id']=='concern_pattern')
    body=next(c['html'] for c in full['cuts'] if c['id']=='concern_pattern')
    observed=item['recognition']['branches']['a'][outcome]
    free_body=next(c['html'] for c in free['cuts'] if c['id']=='spine_depth')
    assert f'data-observed-reading="{outcome}"' in free_body
    assert observed['insight'] in unescape(free_body)
    assert offer['question']==cut['reader_question']==observed['question']
    assert observed['summary']==offer['free_answer']
    assert unescape(cut['teaser']) in unescape(body)
    assert all(point in unescape(body) for point in offer['answer_points'])
    if outcome!='unknown':
        assert observed['insight'] not in unescape(body)
        assert item['application']['a']['reason'] in unescape(body)
        for cid in ('axis','hindsight','counter'):
            html=next(c['html'] for c in full['cuts'] if c['id']==cid)
            assert f'data-self-observed="{outcome}"' in html
    assert not scan(free) and not scan(full)
    assert '지금 알게 된 사실을 과거의 나도' not in json.dumps(free,ensure_ascii=False)


@pytest.mark.parametrize('corruption',['reason','version','outcome','list','rejection','id'])
def test_unrelated_old_or_malformed_checks_are_never_used(charts,corruption):
    f=next(iter(charts.values()));p=analyze(f,'pungun','money');item=build(p)
    raw=response(item)
    if corruption=='list':raw['recognition']=[]
    elif corruption=='rejection':raw['answer']='no'
    elif corruption=='id':raw['id']='0'*20
    else:raw['recognition'][corruption]='invalid'
    p.packet['self_response']=raw
    assert selected(item,answer(p,item)) is None


def test_no_confirmation_does_not_synthesize_a_life_event(charts):
    p=analyze(next(iter(charts.values())),'pungun','money');item=build(p)
    assert answer(p,item) is None
    assert selected(item,None) is None
    assert clean({'reason':'b','outcome':'eases','version':VERSION},'a') is None


def test_situational_scope_survives_observed_free_and_paid_rendering(charts):
    f=next(iter(charts.values()));p=analyze(f,'pungun','love');item=build(p)
    raw=response(item,'b','mixed');raw.update(answer='sometimes',context='close')
    from engine.self_knowledge_narrative import SCOPE
    for tier in ('free','all'):
        report=build_report(f,'scope','pungun',tier,'love',extras={'self_knowledge':raw})
        body=next(c['html'] for c in report['cuts'] if c['id']==('spine_depth' if tier=='free' else 'concern_pattern'))
        assert SCOPE['close'] in unescape(body)
