"""Personalisation must come from natal evidence, not input labels or prose noise."""
from collections import defaultdict
from copy import deepcopy
from datetime import date
import re
import pytest
from engine.calendar import build_chart
from engine.features import build_features
from engine.rule_reading import analyze, core, RuleContext
from engine.report import build_report
from engine.first_reading_teaser import segment
from engine import personal_portrait as portrait
from engine import portrait_library as library


@pytest.fixture(scope='module')
def charts():
    return [build_features(build_chart(y,m,d,h,0 if h is not None else None,'F',h is not None),as_of=date(2026,10,6))
            for y in (1984,1993,2001) for m in (1,4,7,10) for d,h in ((5,None),(19,13))]


def test_same_old_rule_still_produces_different_natal_readings(charts):
    grouped=defaultdict(set)
    for f in charts:
        p=analyze(f,'pungun','money')
        grouped[p.decision].add(portrait.select(p).pattern_key)
    assert any(len(patterns)>=3 for patterns in grouped.values()),grouped
    assert len(set(portrait.heading(analyze(f,'pungun','money')) for f in charts))>=6


def test_changing_concern_does_not_invent_a_different_personality(charts):
    for f in charts:
        qs=[portrait.select(analyze(f,'pungun',c)) for c in library.APPLICATIONS]
        assert all(q==qs[0] for q in qs)
        applications=[portrait.application(analyze(f,'pungun',c)).action for c in library.APPLICATIONS]
        assert len(set(applications))==7


def test_user_answers_change_application_not_natal_traits(charts):
    for f in charts:
        earn=analyze(f,'pungun','money',{'choice':'pay','choice3':'earn'})
        keep=analyze(f,'pungun','money',{'choice':'pay','choice3':'keep'})
        invest=analyze(f,'pungun','money',{'choice':'invest'})
        assert portrait.select(earn)==portrait.select(keep)==portrait.select(invest)
        assert portrait.application(earn).handle!=portrait.application(keep).handle
        assert portrait.application(keep).action!=portrait.application(invest).action


def test_no_absent_role_or_user_disclosure_can_support_a_natal_claim(charts):
    for f in charts:
        p=analyze(f,'pungun','love',{'choice3':'talk'})
        q=portrait.select(p);audit=portrait.audit(p,q)
        assert q.pattern_key in library.PATTERNS
        assert all(p.facts['role.'+g]['value']['mode']!='absent' for g in q.pattern_key)
        assert all(i in p.facts and not i.startswith(('input.','period.')) for i in audit['evidence_ids'])
        if q.counter:assert p.facts['role.'+q.counter]['value']['mode']!='absent' and q.counter not in q.pattern_key
        if not f.hour_known:
            assert not any('시주' in i for i in audit['evidence_ids'])
            assert '시주의' not in portrait.readable_basis(p,q)


def test_minor_hidden_component_does_not_become_second_central_trait(charts):
    p=deepcopy(analyze(charts[0],'pungun','money'))
    for g in library.PLACEMENTS:
        p.facts['role.'+g]['value'].update(mode='hidden_only',stems=[],roots=['일주'],main_roots=[],season=False)
    p.facts['role.관성']['value'].update(mode='expressed_rooted',stems=['월주'],main_roots=['월주'],season=True)
    q=portrait.select(p)
    assert q.pattern_key==('관성',) and q.secondary is None


def test_tied_secondary_roles_are_disclosed(charts):
    p=deepcopy(analyze(charts[0],'pungun','money'))
    for g in library.PLACEMENTS:
        p.facts['role.'+g]['value'].update(mode='expressed_rooted',stems=['년주'],roots=['년주'],main_roots=['년주'],season=False)
    p.facts['role.관성']['value']['season']=True
    q=portrait.select(p)
    assert len(q.secondary_ties)==4
    assert '비교값은 같습니다' in portrait.readable_basis(p,q)
    reversed_facts=dict(reversed(list(p.facts.items())))
    p.facts=reversed_facts
    assert portrait.select(p)==q


@pytest.mark.parametrize('concern',library.APPLICATIONS)
def test_free_report_answers_personal_teaser_and_exposes_audit(charts,concern):
    f=charts[0];p=analyze(f,'pungun',concern)
    from engine.teaser_story import story
    from engine.rule_speech import render
    report=build_report(f,'personal-test','pungun','free',concern)
    cut=next(c for c in report['cuts'] if c['id']=='spine_depth')
    assert 'data-personal-portrait' in cut['html']
    assert render(story(p,'portrait').sentence,'pungun') in cut['html']
    assert report['reading_basis']['interpretation']['personal_portrait']['primary']==portrait.select(p).primary
    assert report['practice']['action']==render(portrait.application(p).action,'pungun')
    main=cut['html'].split('<details')[0]
    # The free reading now gives the lived scene, cost and usable words openly.
    assert '바꾼 뒤에는 이 차이를 보세요' in main
    assert '다음번에는 이 말을 먼저 꺼내 보세요' in main
    assert '<details class="portrait-other-positions">' in cut['html']
    assert 'data-lived-reading' in main
    assert all(term not in main for term in ('천간','지장간','신약','신강','본기','연결 조건의 확보'))


def test_rejected_and_resting_readers_receive_no_new_personal_tasks(charts):
    f=charts[0]
    rejected=analyze(f,'pungun','money',revised=True)
    assert 'personal-portrait' not in core(rejected)
    resting=analyze(f,'pungun','money',{'choice5':'pause'})
    assert portrait.application(resting).action not in core(resting)
    assert 'data-free-casebook' not in core(resting)
    assert '쉬겠다는 선택을 우선' in core(resting)
    ctx=RuleContext(f,'pungun','money');ctx.revise()
    assert 'teaser-mask' not in segment(ctx,'portrait')['html']


def test_authored_library_covers_every_eligible_role_and_concern():
    from itertools import combinations
    groups=tuple(library.PLACEMENTS)
    assert set(library.PATTERNS)=={(g,) for g in groups}|set(combinations(groups,2))
    for concern,rows in library.APPLICATIONS.items():
        assert set(rows)==set(groups),concern
        assert len({a.action for a in rows.values()})==5
    for g,rows in library.PLACEMENTS.items():
        assert set(rows)=={'hidden_only','expressed_only','expressed_rooted'}
        assert len({x[0] for x in rows.values()})==3
    assert len(library.GOD_DETAILS)==10


def test_same_natal_chart_keeps_portrait_when_reading_year_changes():
    natal=build_chart(1993,11,25,13,0,'F',True)
    old=analyze(build_features(natal,as_of=date(2024,10,6)),'pungun','money')
    new=analyze(build_features(natal,as_of=date(2034,10,6)),'pungun','money')
    assert portrait.select(old)==portrait.select(new)
    assert portrait.render(old)==portrait.render(new)


def test_known_hour_can_change_real_natal_interpretation():
    unknown=build_features(build_chart(1993,11,25,None,None,'F',False),as_of=date(2026,10,6))
    baseline=portrait.select(analyze(unknown,'pungun','money'))
    hours=[portrait.select(analyze(build_features(build_chart(1993,11,25,h,0,'F',True),as_of=date(2026,10,6)),
                                 'pungun','money')) for h in range(0,24,2)]
    assert any((q.pattern_key,q.mode,q.counter,q.gods)!=(baseline.pattern_key,baseline.mode,baseline.counter,baseline.gods) for q in hours)


@pytest.mark.parametrize('group',library.PLACEMENTS)
def test_every_single_axis_has_an_applicable_reading(charts,group):
    p=deepcopy(analyze(charts[0],'pungun','money'))
    for g in library.PLACEMENTS:
        p.facts['role.'+g]['value'].update(mode='absent',stems=[],roots=[],main_roots=[],season=False)
    p.facts['role.'+group]['value'].update(mode='hidden_only',roots=['월주'],main_roots=['월주'],season=True)
    q=portrait.select(p)
    assert q.pattern_key==(group,) and q.counter is None
    assert library.PATTERNS[(group,)].headline in portrait.render(p)


def test_visible_reward_overrides_claim_of_always_missing_the_price_conversation(charts):
    p=deepcopy(analyze(charts[0],'pungun','money'))
    for g in library.PLACEMENTS:
        p.facts['role.'+g]['value'].update(mode='absent',stems=[],roots=[],main_roots=[],season=False)
    p.facts['role.식상']['value'].update(mode='expressed_rooted',stems=['월주'],roots=['월주'],main_roots=['월주'],season=True)
    p.facts['role.재성']['value'].update(mode='hidden_only',roots=['일주'],main_roots=['일주'])
    before=portrait.select(p)
    assert before.variant=='base'
    p.facts['role.재성']['value'].update(mode='expressed_rooted',stems=['시주'])
    after=portrait.select(p)
    assert after.variant=='both_grounded'
    assert after.pattern.headline!=before.pattern.headline
    assert '제값을 말할 순간을 놓칩니다' not in portrait.render(p)
