from datetime import date
from collections import defaultdict
import re

import pytest
from engine.calendar import build_chart
from engine.features import build_features
from engine.reading_context import ReadingContext, role_evidence, FOCUS
from engine.reading_chapters import build, TITLES
from engine.report import build_report
from engine.topic import ask_spec
from engine.character_consultation import enrich_spec
from engine.guard import scan, SAFE_FALLBACK


@pytest.fixture(scope='module')
def population():
    rows=[]
    for year in range(1960,2005,3):
        for month in (2,5,8,11):
            for known in (True,False):
                rows.append(build_features(build_chart(year,month,17,12 if known else None,0 if known else None,'F',known),as_of=date(2026,9,30)))
    return rows


def test_count_and_hidden_component_are_different_evidence(population):
    hidden=[]
    for f in population:
        rows=role_evidence(f)
        assert sum(r.counted for r in rows.values())==(7 if f.hour_known else 5)
        assert sum(len(r.stems) for r in rows.values())==(3 if f.hour_known else 2)
        assert sum(len(r.main_roots) for r in rows.values())==len(f.pillars)
        for r in rows.values():
            assert set(r.main_roots)<=set(r.roots)
            if not f.hour_known:
                assert '시주' not in r.stems+r.roots+r.main_roots
            if not r.counted and r.roots:
                hidden.append(r)
                assert r.mode=='hidden_only'
                assert '아래 글자 속 위치: 없음' not in r.proof()
    assert hidden, 'Must exercise zero basic count with real hidden components'


def test_all_four_role_placements_occur_in_real_charts(population):
    assert {r.mode for f in population for r in role_evidence(f).values()}=={
        'absent','hidden_only','expressed_only','expressed_rooted'}


def test_same_counts_can_produce_different_interpretations(population):
    seen={}
    for f in population:
        ctx=ReadingContext(f,'haengsu','money')
        row=ctx.roles[ctx.primary]
        key=(row.counted,f.strength)
        if key in seen:
            previous=seen[key]
            if previous.roles[previous.primary].mode!=row.mode:
                from engine.interpretation_plan import depth
                assert depth(ctx)!=depth(previous)
                assert ctx.role_interpretation(ctx.primary)!=previous.role_interpretation(previous.primary)
                return
        seen[key]=ctx
    pytest.fail('No matched-count placement contrast found')


def test_first_answers_change_the_evidence_focus_not_just_the_label(population):
    f=population[0]
    org=ReadingContext(f,'hunjang','work',{'choice':'org'})
    exam=ReadingContext(f,'hunjang','work',{'choice':'exam'})
    assert org.primary=='관성' and exam.primary=='인성'
    assert org.summary()!=exam.summary()
    pay=ReadingContext(f,'hunjang','work',{'choice':'org','choice2':'pay'})
    assert pay.primary=='재성'
    assert pay.comparison()!=org.comparison()


@pytest.mark.parametrize('lens',FOCUS)
def test_chapters_are_grounded_nonempty_and_safe(population,lens):
    for f in population[::19]:
        ctx=ReadingContext(f,lens,'work')
        outputs={key:build(key,ctx) for key in TITLES}
        assert len(set(outputs.values()))==len(outputs)
        assert not scan(outputs)
        assert all(value and SAFE_FALLBACK not in value for value in outputs.values())
        assert not any(re.search(r'</h3>\s*(?:<h3>|</div>)',value) for value in outputs.values())
        assert not ctx.answers
        assert ctx.action_source=='chart'


def test_five_answers_and_no_contact_priority_reach_every_action_stage(population):
    from engine.voice import speak
    from engine.lens import view
    from engine.plain_reading import text
    lens='yeondam'; concern='love'
    spec=enrich_spec(ask_spec(concern),lens,concern)
    topic={('choice' if n==1 else f'choice{n}'):spec['options' if n==1 else f'options{n}'][0]['id'] for n in range(1,6)}
    topic['choice5']='e'
    ctx=ReadingContext(population[0],lens,concern,topic)
    assert len(ctx.answers)==5 and ctx.action_source=='answers'
    report=build_report(population[0],'journey',lens,'all',concern,extras={'topic':topic})
    assert len(report['reading_basis']['input_answers'])==5
    from engine.character_speech import render
    expected=render(ctx.action,lens,concern,population[0].sex)
    for key in ('spine_depth','spine_scene','week'):
        cut=next(c for c in report['cuts'] if c['id']==key)
        # Repeated authored advice remains available in reading-repeat details;
        # archived source calculations are a separate, excluded layer.
        visible=re.sub('<[^>]+>','',cut['reader_html'])
        assert expected in visible,key
    assert expected==report['practice']['action']


def test_full_preview_never_exposes_paid_body(population):
    f=population[0]
    free=build_report(f,'same','haengsu','free','money')
    full=build_report(f,'same','haengsu','all','money')
    by_id={c['id']:c for c in full['cuts']}
    for locked in free['locked']:
        assert 'html' not in locked and 'reader_html' not in locked
        if locked['id'] not in TITLES: continue
        teaser=re.sub('<[^>]+>','',locked['reader_teaser'])
        visible=re.sub('<[^>]+>','',by_id[locked['id']]['reader_html'].split('<details class="reading-calculation">')[0])
        assert len(teaser)<=100
        assert len(teaser)<=max(1,len(visible)//3)
        assert '<details' not in locked['reader_teaser']


def test_before_first_period_and_old_age_never_invent_a_current_decade():
    for birth in ((2026,9,29),(1900,1,20)):
        f=build_features(build_chart(*birth,None,None,'F',False),as_of=date(2026,9,30))
        ctx=ReadingContext(f,'sigye','work')
        body=build('daeun_map',ctx)
        assert body.count('· 현재')==int(f.daeun_started)
        assert '앞으로의 구간' in body
        assert 'None' not in body


def test_rejected_interpretation_is_not_reintroduced_by_reading_edition(population):
    from engine import probe
    f=population[0]
    probes=probe._spine_probes(f)
    picks={sid:str(next(i for i in range(len(p['opts'])) if i not in p.get('hit',[])))
           for sid,p in zip(probe.SPINE_IDS,probes)}
    payload={'answers':picks}
    assert probe.turn_key(f,payload)
    report=build_report(f,'rejected','haengsu','all','work',extras={'probe':payload})
    core=next(c for c in report['cuts'] if c['id']=='spine_depth')
    assert '처음 결론을 보류' in core['reader_summary']
    assert report['reading_basis']['action_source']=='앞선 해석과 다르다는 응답'
    assert '보류' in report['practice']['action']
    assert report['practice']['suggestion_available'] is False
    assert report['practice']['source_kind']=='user_feedback'
    assert '다르다는 응답' in report['practice']['source']


def test_valid_boundary_answer_survives_a_stale_concern_answer(population):
    ctx=ReadingContext(population[0],'yeondam','love',{'choice':'invalid-old-option','choice4':'d','choice5':'e'})
    assert len(ctx.answers)==2
    assert 'choice' not in ctx.topic
    assert ctx.action_source=='answers'
    assert '연락' in ctx.action
