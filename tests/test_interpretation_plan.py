"""Semantic contracts, including changed inputs and explicit counterexamples."""
from datetime import date
from dataclasses import replace
import pytest
from engine.calendar import build_chart
from engine.features import build_features
from engine.reading_context import ReadingContext, FOCUS
from engine.interpretation_plan import build, catalog, overview, depth, timing
from engine.concern_reading import NAMES, insight, hook_segment
from engine.reading_journey import SITUATIONS

@pytest.fixture(scope='module')
def population():
    return [build_features(build_chart(y,m,17,12 if known else None,0 if known else None,'F',known),as_of=date(2026,10,2))
            for y in range(1960,2005,5) for m in (2,5,8,11) for known in (True,False)]

def test_real_chart_modes_have_different_meaning_and_no_fabricated_ability(population):
    modes={}
    for f in population:
        for concern in NAMES:
            ctx=ReadingContext(f,'pungun',concern);p=build(ctx);r=p['primary']
            modes[r['mode']]=r['meaning']
            assert r['evidence']==ctx.roles[ctx.primary].proof()
            assert p['unknown_hour']==(not f.hour_known)
            if not f.hour_known:assert '태어난 시간' not in r['evidence']
            if r['mode']=='absent':
                assert '장점을 정하지' in r['benefit']
                assert p['pair']['id'] is None
    assert len(modes)==4 and len(set(modes.values()))==4

@pytest.mark.parametrize('lens',FOCUS)
@pytest.mark.parametrize('concern',NAMES)
def test_all_characters_and_concerns_have_traceable_conditional_content(population,lens,concern):
    ctx=ReadingContext(population[0],lens,concern);p=build(ctx)
    assert set(p['unit_ids'])<={u['id'] for u in catalog()}
    assert p['primary']['benefit'] and p['primary']['cost'] and p['primary']['condition']
    assert NAMES[concern] in p['application'] and NAMES[concern] in p['perspective']
    assert p['state']=='conditional' and not p['answers']
    assert p['primary']['meaning'] in hook_segment(ctx,'0')['html']
    from engine.character_speech import render
    displayed=render(overview(ctx),lens,concern,ctx.f.sex)
    assert not any(bad in displayed for bad in ('하기한다','하기하는','하기할'))

def test_answers_change_application_without_erasing_chart_reason(population):
    for concern,options in SITUATIONS.items():
        for choice in options:
            ctx=ReadingContext(population[0],'pungun',concern,{'choice':choice})
            if not ctx.topic:continue  # legacy situations not in today's picker
            row=insight(ctx)
            assert row['interpretation']['primary']['meaning'] in row['mechanism']
            assert row['interpretation']['answers']==ctx.answers
            assert ctx.answers[0]['label'] in row['interpretation']['application']
            assert options[choice][2] not in row['interpretation']['application']

def test_character_changes_perspective_not_same_role_facts(population):
    plans=[build(ReadingContext(population[0],lens,'real_estate')) for lens in FOCUS]
    assert len({p['perspective'] for p in plans})==len(FOCUS)
    assert all(p['primary']==plans[0]['primary'] for p in plans)

def test_withdrawal_removes_initial_traits_and_keeps_rest(population):
    ctx=ReadingContext(population[0],'pungun','work',{'choice5':'pause'})
    before=build(ctx);ctx.revise();after=build(ctx)
    assert after['state']=='withdrawn'
    assert before['primary']['benefit'] not in overview(ctx)
    assert depth(ctx)=='' and '쉬어도' in ctx.action
    assert '보류' in insight(ctx)['mechanism']

def test_season_and_total_disagreement_is_not_silently_collapsed(population):
    rows=[build(ReadingContext(f,'pungun','work')) for f in population]
    conflicting=[p for p in rows if p['support']['conflicting']]
    assert conflicting
    assert all('결과가 다르므로' in p['support']['counter'] for p in conflicting)

def test_changed_placement_changes_interpretation_without_changing_count(population):
    ctx=ReadingContext(population[0],'pungun','money');before=build(ctx)
    row=ctx.roles[ctx.primary]
    ctx.roles[ctx.primary]=replace(row,stems=(),roots=(),main_roots=(),season=False)
    after=build(ctx)
    assert row.counted==ctx.roles[ctx.primary].counted
    assert before['primary']['mode']!='absent'
    assert before['primary']['meaning']!=after['primary']['meaning']
    assert after['pair']['id'] is None

def test_year_role_changes_reason_not_birth_interpretation(population):
    ctx=ReadingContext(population[0],'pungun','real_estate')
    original=build(ctx)['primary']
    assert timing(ctx,{'ten_god':'정인'})!=timing(ctx,{'ten_god':'정재'})
    assert original==build(ctx)['primary']

def test_paid_comparison_adds_reasoning_to_free_reading(population):
    ctx=ReadingContext(population[0],'pungun','real_estate')
    free=overview(ctx);paid=depth(ctx)
    assert '계절과 전체' in paid and paid not in free
    assert build(ctx)['support']['counter'] in paid

def test_new_interpretation_version_cannot_serve_old_cached_hook(monkeypatch):
    from routers import hook
    from schemas.api import HookRequest
    keys=[]
    monkeypatch.setattr(hook,'load_features',lambda _: {})
    monkeypatch.setattr(hook.store,'get_json',lambda key:keys.append(key) or [])
    req=HookRequest(chart_id='synthetic-version-check',concern='work',lens_id='pungun')
    assert hook.post_hook(req).cached
    monkeypatch.setattr(hook,'INTERPRETATION_VERSION','next-reviewed-interpretation')
    assert hook.post_hook(req).cached
    assert len(set(keys))==2
