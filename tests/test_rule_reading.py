"""Decision sensitivity and provenance tests, not prose diversity scores."""
from datetime import date
from dataclasses import replace
from collections import Counter
from html import unescape
import re
import pytest
from engine.calendar import build_chart
from engine.features import build_features
from engine import rule_reading as r
from engine.evidence_packet import LENS_AXES,build as packet
from engine.reading_context import CONCERN_GROUP
from engine.report import build_report
from engine.summary_current import build as summary
from engine.first_reading_teaser import segment
from engine.fortune_reading import period_row,calculate


def features(y=1993,m=11,d=25,h=None):
    return build_features(build_chart(y,m,d,h,0 if h is not None else None,'F',h is not None),as_of=date(2026,10,4))

@pytest.fixture(scope='module')
def f():return features()

@pytest.mark.parametrize('concern',CONCERN_GROUP)
@pytest.mark.parametrize('lens_id',LENS_AXES)
def test_all_characters_have_one_supported_conclusion_and_no_duplicate_core(f,lens_id,concern):
    p=r.analyze(f,lens_id,concern)
    assert sum(x['selected'] for x in p.alternatives)==1
    assert next(x for x in p.alternatives if x['selected'])['matched']
    assert all(x in p.facts for x in p.evidence_ids)
    assert r.analyze(f,lens_id,concern).packet==p.packet
    report=build_report(f,'id',lens_id,'free',concern)
    cut=next(x for x in report['cuts'] if x['id']=='spine_depth')
    paragraphs=re.findall(r'<p[^>]*>(.*?)</p>',cut['html'])
    assert len(set(paragraphs))==len(paragraphs)
    assert report['reading_basis']['interpretation']['selected_rule']==p.decision
    assert report['reading_basis']['interpretation']['fingerprint']==p.packet['fingerprint']
    assert report['reading_basis']['input_answers']==[]
    assert not any('시주' in x['id'] for x in p.packet['facts'])


@pytest.mark.parametrize('concern',CONCERN_GROUP)
def test_fixed_question_different_charts_can_change_the_selected_rule(concern):
    plans=[r.analyze(features(1975+i,1+i%12,1+i%26),'pungun',concern) for i in range(36)]
    # Compare the decision, not names, hashes, quotes or appended evidence.
    assert len({p.decision for p in plans})>=3
    assert len({r.conclusion(p) for p in plans})>=3


def test_decision_uses_placement_not_a_birth_identifier(f,monkeypatch):
    import engine.evidence_packet as evidence
    original=evidence.role_evidence
    actual=original(f)
    primary=r.analyze(f,'pungun','money').target
    variants=[]
    for stems,roots,expected in [((),(),'supply_without_target'),(('월주',),(),'visible_unrooted'),((),('월주',),'hidden_unexpressed')]:
        def changed(chart):
            rows=original(chart)
            rows[primary]=replace(rows[primary],stems=stems,roots=roots,main_roots=(),season=False)
            return rows
        monkeypatch.setattr(evidence,'role_evidence',changed)
        p=r.analyze(f,'pungun','money')
        assert p.decision==expected
        variants.append(r.conclusion(p))
    assert len(set(variants))==3


def test_unknown_hour_never_manufactures_the_missing_pillar(f):
    p=packet(f,'pungun','money')
    assert p['boundaries'].count('unknown_birth_time')==1
    bad=replace(f,pillars=f.pillars+[dict(label='시주',gan='甲',ji='子',gz='甲子')])
    with pytest.raises(ValueError):packet(bad,'pungun','money')


def test_unvalidated_answers_are_not_evidence(f):
    a=packet(f,'pungun','money',{'choice':'<script>','choice3':'invented','choice5':'pause'})
    assert a['user_disclosure_ids']==['input.choice5']
    assert 'user_requests_rest' in a['boundaries']
    assert '<script>' not in str(a)


def test_goal_changes_the_analytical_target(f):
    plans={goal:r.analyze(f,'pungun','money',{'choice3':goal}) for goal in ('earn','debt','decision')}
    assert len({p.target for p in plans.values()})==3
    assert len({r.conclusion(p) for p in plans.values()})==3


def test_summary_and_report_use_the_same_plan(f):
    topic={'choice3':'debt'}
    a=build_report(f,'id','paeseon','free','money',extras={'topic':topic})
    b=summary(None,f,'money',lens_id='paeseon',topic=topic)
    assert a['reading_basis']['interpretation']==b['interpretation']
    assert b['headline'] in unescape(next(x['html'] for x in a['cuts'] if x['id']=='spine_depth'))


def test_paid_bodies_and_rule_traces_never_leak_in_locked_rows(f):
    free=build_report(f,'id','pungun','free','money')
    paid=build_report(f,'id','pungun','all','money')
    by_id={x['id']:x for x in paid['cuts']}
    assert free['locked']
    for row in free['locked']:
        assert not {'html','reader_html','interpretation','facts'} & row.keys()
        assert row['id'] in by_id
        assert row['teaser']!=by_id[row['id']]['html']
    assert not build_report(f,'id','dongja','free','money')['locked']


def test_first_answer_is_readable_without_a_mask(f):
    ctx=r.RuleContext(f,'pungun','money',{'choice3':'earn'})
    p=r.analyze(f,'pungun','money',ctx.topic)
    for stage in ('portrait','0','2'):
        html=segment(ctx,stage)['html']
        assert 'teaser-mask' not in html
        assert 'data-complete-first-reading' in html
        assert p.decision not in html
        assert 'data-answer' not in html


def test_refusal_and_no_contact_are_not_overridden_by_a_chart(f):
    ctx=r.RuleContext(f,'yeondam','love',{'choice5':'e'})
    ctx.revise()
    p=r.analyze(f,'yeondam','love',ctx.topic,revised=True)
    assert p.decision=='withdrawn'
    assert '추가 연락을 멈춥니다' in r.application(p)
    assert '추가 연락을 멈춥니다' in segment(ctx,'2')['html']
    report=build_report(f,'id','pungun','free','money',extras={'topic':{'choice5':'pause'}})
    assert not report['practice']['suggestion_available']
    assert not report['free_journey']['paid']


def test_period_depends_on_both_incoming_and_natal_chart(f):
    ctx=r.RuleContext(f,'sigye','dir')
    a=period_row(ctx,'甲子');b=period_row(ctx,'庚午')
    c=period_row(r.RuleContext(features(1988,4,3,12),'sigye','dir'),'甲子')
    assert a['reading']!=b['reading']
    assert a['explanation']!=c['explanation']
    assert a['interpretation']['fingerprint']!=c['interpretation']['fingerprint']


def test_compatibility_uses_both_charts(f):
    a=calculate(f,'couple_compatibility',2026,partner=features(1988,4,3,12))
    b=calculate(f,'couple_compatibility',2026,partner=features(2000,7,19,22))
    assert a['rows']!=b['rows']
    assert len(a['rows'])==7


def test_twenty_views_compare_different_evidence_without_changing_the_chart(f):
    plans=[r.analyze(f,l,'money') for l in LENS_AXES]
    assert len({r.character(p) for p in plans})==20
    assert len({str(p.facts['chart.elements']) for p in plans})==1
    assert len({str(p.facts['chart.strength']) for p in plans})==1


def test_public_reading_routes_do_not_call_legacy_answer_generators(f,monkeypatch):
    from engine import report,bank,first_reading,personal_reading,extras
    from engine.daily import build_daily
    from engine.concern_reading import present_hook_segments
    def forbidden(*args,**kwargs):raise AssertionError('Legacy answer generator was called')
    for module,key in ((report,'_all_cuts'),(bank,'build_hook'),(first_reading,'build_first_reading'),
                       (personal_reading,'build_paid'),(personal_reading,'build_depth'),(extras,'build')):
        monkeypatch.setattr(module,key,forbidden)
    for concern in CONCERN_GROUP:
        report.build_report(f,'id','pungun','all',concern)
        summary(None,f,concern)
        present_hook_segments(r.RuleContext(f,'pungun',concern),[])
        build_daily(f,date(2026,10,4),concern)
    calculate(f,'daeun_deep',2026)
    calculate(f,'annual_flow',2026)
