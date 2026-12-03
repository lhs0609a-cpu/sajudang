from copy import deepcopy
from datetime import date
import re
import pytest
from engine.calendar import build_chart
from engine.features import build_features
from engine.rule_reading import analyze
from engine.report import build_report
from engine import personal_portrait as portrait, portrait_lived_reading as lived

def context(concern='money',topic=None):
    f=build_features(build_chart(1993,11,25,None,None,'F',False),as_of=date(2026,10,7))
    return f,analyze(f,'pungun',concern,topic)

def test_all_concern_scenes_are_distinct_and_complete():
    assert len(lived.SCENES)==7
    rows=[row for group in lived.SCENES.values() for row in group.values()]
    assert len(rows)==35 and len({row[0] for row in rows})==35
    assert all(len(row)==5 and all(len(p)>20 for p in row) for row in rows)
    assert set(lived.MOTIVES)==set(lived.OUTER)

@pytest.mark.parametrize('concern',lived.SCENES)
def test_free_reader_sees_scene_and_words_without_expanding(concern):
    f,p=context(concern);q=portrait.select(p)
    html=portrait.render(p)
    visible=html.split('<details')[0]
    assert lived.select(p,q)['scene'][2] in visible
    assert '다음번에는 이 말을 먼저 꺼내 보세요' in visible
    # Completeness, not repetition, defines the open first section.
    from html import unescape
    plain=unescape(re.sub('<[^>]+>','',visible))
    assert all(part in plain for part in lived.select(p,q)['scene'])
    report=build_report(f,'lived-test','pungun','free',concern)
    core=next(c['html'] for c in report['cuts'] if c['id']=='spine_depth')
    assert 'data-free-casebook="complete"' in core
    assert 'class="portrait-practice"' not in core

def test_motive_requires_exact_month_evidence_and_ignores_survey():
    _,p=context();q=portrait.select(p)
    initial=lived.select(p,q)
    changed=deepcopy(p)
    changed.facts['natal.월주.hidden']['value'][0]['ten_god']='정인'
    # Change the actual main component, not a name or arbitrary birth id.
    main=max(changed.facts['natal.월주.hidden']['value'],key=lambda v:v['weight'])
    main['ten_god']='정인' if initial['month']['key'][1]!='정인' else '편관'
    selected=lived.select(changed,portrait.select(changed))
    assert selected['month']['key']!=initial['month']['key']
    assert lived.render(changed,portrait.select(changed))!=lived.render(p,q)
    for concern in lived.SCENES:
        _,other=context(concern)
        assert lived.select(other,portrait.select(other))['month']==initial['month']

@pytest.mark.parametrize('topic',[{'choice5':'pause'},{'choice4':'overloaded','choice5':'pause'}])
def test_rest_does_not_receive_more_tasks(topic):
    _,p=context(topic=topic)
    assert lived.render(p,portrait.select(p))==''

@pytest.mark.parametrize('concern,topic',[('money',{'choice':'invest'}),('work',{'choice':'exam'}),('money',{'choice':'estate'})])
def test_specific_question_does_not_receive_unrelated_salary_scene(concern,topic):
    _,p=context(concern,topic);q=portrait.select(p)
    scene=lived.select(p,q)['scene']
    assert '보상은 누가 언제 결정' not in ''.join(scene)
    if topic['choice']=='estate':assert lived.select(p,q)['concern']=='real_estate'
