from datetime import date, datetime, timedelta
import re
from pathlib import Path
import pytest
from engine.calendar import build_chart
from engine.features import build_features
from engine.reading_context import ReadingContext
from engine.reading_insight import CASES, insight, opening, question_for
from engine.specialist_reading import PROFILES
from engine.guard import scan, SAFE_FALLBACK
from engine.fortune_reading import calculate
from engine.report import build_report


@pytest.fixture
def f():
    return build_features(build_chart(1993,11,25,None,None,'F',False),as_of=date(2026,9,30))


def test_fortune_denies_unpaid_before_loading_birth_data(monkeypatch):
    from routers import fortune
    from fastapi import HTTPException
    monkeypatch.setattr(fortune,'_entitled',lambda *_: False)
    monkeypatch.setattr(fortune,'_features',lambda *_: pytest.fail('Unpaid data was loaded'))
    with pytest.raises(HTTPException) as exc:
        fortune.calculate(fortune.CalculateRequest(session_id='qa',chart_id='qa',product_id='compatibility'))
    assert exc.value.status_code==403


def test_partner_input_is_transient_and_invalid_dates_are_rejected(monkeypatch,f):
    from routers import fortune
    from fastapi import HTTPException
    monkeypatch.setattr(fortune,'_entitled',lambda *_: True)
    monkeypatch.setattr(fortune,'_features',lambda *_: f)
    monkeypatch.setattr(fortune.store,'set_json',lambda *_args,**_kwargs: pytest.fail('Partner was persisted'))
    payload=dict(session_id='qa',chart_id='qa',product_id='compatibility',
                 partner=dict(year=1994,month=6,day=1,sex='M',hour_known=False))
    result=fortune.calculate(fortune.CalculateRequest(**payload))
    assert result['version']=='fortune-reading-v2' and result['rows']
    payload['partner']['month']=2
    payload['partner']['day']=30
    with pytest.raises(HTTPException) as exc:
        fortune.calculate(fortune.CalculateRequest(**payload))
    assert exc.value.status_code==422


def test_sixty_hypotheses_are_distinct_and_not_invented_biographies():
    assert set(CASES)==set(PROFILES)
    headlines=[headline for rows in CASES.values() for headline,scene in rows]
    assert len(headlines)==len(set(headlines))==60
    assert all(scene.startswith('예를 들어') for rows in CASES.values() for _,scene in rows)
    assert not scan(CASES)


@pytest.mark.parametrize('lens',CASES)
def test_every_character_carries_example_reason_and_disconfirmation(f,lens):
    ctx=ReadingContext(f,lens,'work')
    row=insight(ctx)
    from engine.reading_intent import orientation,meaning
    assert orientation(ctx)==row['headline']
    assert meaning(ctx)==row['scene']
    assert row['proof'] and row['mechanism'] and ctx.review in opening(ctx)
    r=build_report(f,'quality-test',lens,'free','work')
    core=next(c for c in r['cuts'] if c['id']=='spine_depth')
    assert core['reader_scene'] and core['reader_mechanism']
    assert SAFE_FALLBACK not in core['reader_html']
    for locked in r['locked']:
        if question_for(ctx,locked['id']):
            assert locked['reader_question'] and locked['reader_deliverable']
        assert 'reader_html' not in locked and 'html' not in locked


def test_disagreement_retracts_the_new_headline_and_scene(f):
    ctx=ReadingContext(f,'haengsu','money')
    original=insight(ctx)
    ctx.revise()
    updated=insight(ctx)
    assert original['headline']!=updated['headline']
    assert original['scene'] not in opening(ctx)
    assert ctx.action in opening(ctx)


@pytest.mark.parametrize('year',[1900,2026,2100])
def test_months_use_exact_term_boundaries_and_existing_calendar(f,year):
    r=calculate(f,'monthly_calendar',year)
    assert len(r['rows'])==12
    assert {x['month'] for x in r['rows']}==set(range(1,13))
    for row in r['rows']:
        instant=datetime.fromisoformat(row['start'])+timedelta(minutes=1)
        # This calendar displays published astronomical term instants, not a
        # birthplace longitude-adjusted birth-chart boundary.
        chart=build_chart(instant.year,instant.month,instant.day,instant.hour,instant.minute,'F',True,jieqi_basis='standard')
        assert row['gz']==next(p.gz for p in chart.pillars if p.label=='월주')
        assert row['end'] and row['basis']
        assert 'score' not in row
    assert not scan(r)


def test_extra_products_respond_to_birth_and_request_period(f):
    other=build_features(build_chart(1984,6,3,9,30,'M',True),as_of=date(2026,9,30))
    for product in ['annual_flow','monthly_calendar','daeun_deep']:
        a=calculate(f,product,2026); b=calculate(other,product,2026)
        assert [r['explanation'] for r in a['rows']] != [r['explanation'] for r in b['rows']]
        assert not scan(a) and not scan(b)
    assert len(calculate(f,'annual_flow',2099)['rows'])==2
    assert len({r['reading'] for r in calculate(f,'annual_flow',2026)['rows']})>1


def test_dates_have_real_relations_not_weekday_scores(f):
    r=calculate(f,'taekil',2026,dates=['2026-10-01','2026-10-08'])
    assert [x['date'] for x in r['rows']]==['2026-10-01','2026-10-08']
    assert r['rows'][0]['gz']!=r['rows'][1]['gz']
    assert all('score' not in x and x['basis'] for x in r['rows'])
    for dates in [[],['2026-02-30'],['2101-01-01']]:
        with pytest.raises(ValueError):calculate(f,'taekil',2026,dates=dates)


def test_couple_product_has_real_extra_scope_and_checks_partner(f):
    with pytest.raises(ValueError):calculate(f,'compatibility',2026)
    basic=calculate(f,'compatibility',2026,partner=f)
    deep=calculate(f,'couple_compatibility',2026,partner=f)
    assert len(deep['rows'])>len(basic['rows'])
    assert '같은 글자' in basic['rows'][1]['reading']
    assert '제외' in basic['note']


def test_every_customer_screen_has_explanation():
    root=Path(__file__).resolve().parents[1]
    screens=set()
    for p in (root/'apps/web/app').rglob('*.tsx'):
        if 'admin' in p.parts:continue
        screens.update(re.findall(r'<Shell\s+screen="([a-z0-9]+)"',p.read_text('utf-8')))
    copy=(root/'apps/web/lib/screen-explanations.ts').read_text('utf-8')
    declared=set(re.findall(r'^\s*(\w+):\{title:',copy,re.M))
    assert not screens-declared, sorted(screens-declared)
