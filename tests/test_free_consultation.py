"""Regression coverage for the replacement of fixed situation/goal paragraphs."""
from datetime import date
import pytest
from engine.calendar import build_chart
from engine.features import build_features
from engine.rule_reading import RuleContext,analyze,conclusion
from engine.free_consultation import build
from engine.free_answers import answer
from engine.free_journey import build as journey
from engine.topic import ask_spec
from engine.reading_context import CONCERN_GROUP
from engine.report import build_report
from schemas.api import ReportResponse

@pytest.fixture(scope='module')
def f():return build_features(build_chart(1993,11,25,None,None,'F',False),as_of=date(2026,10,4))

@pytest.mark.parametrize('concern',CONCERN_GROUP)
def test_each_situation_is_a_disclosure_not_a_pre_authored_biography(f,concern):
    for option in ask_spec(concern)['options']:
        ctx=RuleContext(f,'pungun',concern,{'choice':option['id']})
        p=analyze(f,'pungun',concern,ctx.topic)
        assert option['label'] in build(ctx)
        assert answer(ctx)==conclusion(p)
        assert p.facts['input.choice']['kind']=='user_disclosure'
        assert p.evidence_ids and all(p.facts[k]['kind']=='calculation' for k in p.evidence_ids)

def test_independent_answers_and_refusal_survive(f):
    ctx=RuleContext(f,'pungun','health',{'choice':'invented','choice3':'earn','choice5':'pause'})
    assert ctx.topic=={'choice5':'pause'}
    assert 'invented' not in build(ctx)
    ctx.revise()
    assert '보류' in build(ctx)
    assert journey(ctx,[],True) is None

def test_rest_free_only_and_care_have_no_paid_recommendation(f):
    fake=[dict(id='concern_pattern',title='비교',teaser='일부')]
    for topic in ({'choice5':'pause'},{'choice4':'overloaded'}):
        ctx=RuleContext(f,'pungun','work',topic)
        assert journey(ctx,fake,True)['paid'] is None
        assert '실행할 과제로 두지 않습니다' in build(ctx)
    assert journey(RuleContext(f,'dongja','work'),fake,False)['paid'] is None
    assert journey(RuleContext(f,'pungun','health',{'choice3':'care'}),fake,True)['paid'] is None

def test_goal_selects_a_complementary_calculated_view(f):
    fake=[dict(id='concern_pattern',title='연결',teaser='일부'),dict(id='daeun_now',title='대운과 원국 비교',teaser='일부')]
    results=[journey(RuleContext(f,'pungun','money',{'choice3':goal}),fake,True) for goal in ('earn','keep')]
    assert results[0]['characters'][0]['lens_id']!=results[1]['characters'][0]['lens_id']
    assert results[0]['conclusion']!=results[1]['conclusion']
    compared=journey(RuleContext(f,'pungun','money',{'choice5':'compare'}),fake,True)
    assert compared['paid']['chapter_id']=='daeun_now'

def test_continuation_links_only_real_locked_chapters(f):
    report=ReportResponse(**build_report(f,'id','pungun','free','money',extras={'topic':{'choice3':'earn'}})).model_dump()
    flow=report['free_journey']
    assert all(c['lens_id']!='pungun' for c in flow['characters'])
    assert flow['paid']['chapter_id'] in {c['id'] for c in report['locked']}
    assert all(c['reason'] and c['question'] for c in flow['characters'])

def test_first_decade_not_yet_started_is_not_current():
    from engine.free_narrative import period
    f=build_features(build_chart(2026,9,1,12,0,'F',True),as_of=date(2026,10,4))
    assert not f.daeun_started
    html=period(RuleContext(f,'pungun','work'))
    assert '첫 대운 시작 전' in html and '현재 대운 ·' not in html
