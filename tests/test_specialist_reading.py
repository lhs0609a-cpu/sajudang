"""Regression coverage for semantic diversity, not names/numbers/HTML changes."""
from collections import defaultdict
from dataclasses import replace
from datetime import date
import re

import pytest

from engine.calendar import build_chart
from engine.features import build_features
from engine.guard import scan
from engine.personal_reading import build_depth, build_scene, INTERVIEWS
from engine.specialist_reading import PROFILES, decide, evidence, render
from engine.report import build_report


@pytest.fixture(scope='module')
def charts():
    inputs=[(y,m,17,12) for y in range(1960,2005,3) for m in (2,5,8,11)]
    inputs += [(2026,9,20,None),(1993,11,25,None)]
    return [build_features(build_chart(y,m,d,h,0 if h is not None else None,'F',h is not None),
                           as_of=date(2026,9,30)) for y,m,d,h in inputs]


def prose(value):
    value=value.split('<details')[0]
    return re.sub(r'[\d一-龥\s]+','',re.sub('<[^>]+>','',value))


def test_every_profile_has_distinct_judgements_and_actions():
    assert set(PROFILES)==set(INTERVIEWS)
    for col in (0,1,2):
        rows=[row[col] for _,_,options in PROFILES.values() for row in options]
        assert len(set(rows))==60
    assert not scan(PROFILES)


@pytest.mark.parametrize('lens',PROFILES)
def test_real_charts_reach_all_three_semantic_branches(charts,lens):
    results=[decide(f,lens) for f in charts]
    assert {r['branch'] for r in results}=={0,1,2}, lens
    assert len({r['verdict'] for r in results})==3
    assert all(r['inputs'] and evidence(r) for r in results)


def test_same_chart_twenty_substantive_verdicts(charts):
    for f in charts[::10]:
        assert len({decide(f,lens)['verdict'] for lens in PROFILES})==20
        assert len({decide(f,lens)['action'] for lens in PROFILES})==20


def test_same_dominant_role_and_strength_can_change_the_conclusion(charts):
    pairs=defaultdict(list)
    for f in charts:
        pairs[(f.top_ten_god,f.strength)].append(f)
    changed=[]
    for lens in PROFILES:
        if any(len({decide(f,lens)['verdict'] for f in group})>1 for group in pairs.values()):
            changed.append(lens)
    assert len(changed)>=18, changed


def test_irrelevant_identity_and_year_labels_cannot_create_diversity(charts):
    f=charts[0]
    other=replace(f,birth_year=f.birth_year+1,year_num=f.year_num+1,age=f.age-1)
    for lens in PROFILES:
        assert decide(f,lens)==decide(other,lens)
        assert decide(f,lens)==decide(f,lens)


def test_year_branch_and_missing_hour_change_only_relevant_readings(charts):
    f=charts[0]
    from engine.constants import CHUNG
    clash=replace(f,year_gz=f.year_gz[0]+CHUNG[f.day_ji])
    repeated=replace(f,year_gz=f.year_gz[0]+f.day_ji)
    assert decide(clash,'yeondam')['branch']==0
    assert decide(repeated,'yeondam')['branch']==1
    unknown=charts[-1]
    assert decide(unknown,'ilgwan')['branch']==0
    for lens in PROFILES:
        assert '태어난 시간:' not in evidence(decide(unknown,lens))


@pytest.mark.parametrize('lens',PROFILES)
def test_visible_report_uses_chart_verdict_and_preserves_interview_priority(charts,lens):
    f=charts[0]
    from engine.reading_context import ReadingContext
    d=ReadingContext(f,lens,'work').specialist
    assert d['verdict'] in build_depth(f,lens,'work')
    assert d['action'] in build_depth(f,lens,'work')
    assert d['counter'] in build_scene(f,lens,'work')
    report=build_report(f,'specialist-regression',lens,'free','work')
    core=next(c for c in report['cuts'] if c['id']=='spine_depth')
    from engine.plain_reading import text
    ctx=ReadingContext(f,lens,'work')
    from engine.character_speech import render as character_render
    assert character_render(ctx.roles[ctx.primary].proof(),lens,'work',f.sex) in core['reader_html']
    assert report['reading_basis']['perspective']==d['focus']
    assert all('html' not in c and 'reader_html' not in c for c in report['locked'])
    assert not scan(render(d)+render(d,part='action'))


def test_selected_no_contact_answer_overrides_chart_suggestion(charts):
    from engine.personal_reading import selected
    from engine.topic import ask_spec
    from engine.character_consultation import enrich_spec
    lens='yeondam'
    spec=enrich_spec(ask_spec('love'),lens,'love')
    topic={('choice' if n==1 else f'choice{n}'):spec['options' if n==1 else f'options{n}'][0]['id'] for n in range(1,6)}
    topic['choice5']='e'  # Explicit rejection/blocking.
    report=build_report(charts[0],'answer-priority',lens,'all','love',extras={'topic':topic})
    from engine.reading_context import ReadingContext
    action=ReadingContext(charts[0],lens,'love',topic).action
    assert report['practice']['source_kind']=='selected_answers'
    assert '추가 연락' in action or '연락' in action
    assert '연락' in report['practice']['action']
    assert report['reading_basis']['answers'][-1]==INTERVIEWS[lens][4][-1]['label']
