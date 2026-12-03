from datetime import date
from types import SimpleNamespace
import pytest
from engine.calendar import build_chart
from engine.features import build_features
from engine.reading_context import ReadingContext
from engine.reading_insight import insight
from engine.reading_scenarios import OBJECTS, GROUPS, comparison_scene
from engine.guard import scan
from engine.reading_insight import CASES


@pytest.mark.parametrize('concern', OBJECTS)
@pytest.mark.parametrize('group', GROUPS)
def test_scenes_change_with_disclosed_placement_and_remain_hypothetical(concern, group):
    scenes=[]
    for mode in ('expressed_rooted','expressed_only','hidden_only','absent'):
        ctx=SimpleNamespace(concern=concern,primary=group,
            secondary=next(g for g in GROUPS if g!=group),
            roles={group:SimpleNamespace(mode=mode)})
        text=comparison_scene(ctx)
        assert text.startswith('예를 들어')
        assert OBJECTS[concern][GROUPS.index(group)] in text
        assert len(text)<=200
        assert not scan(text)
        scenes.append(text)
    assert len(set(scenes))==4


def test_same_birth_changes_scene_when_concern_changes_and_retracts_on_mismatch():
    f=build_features(build_chart(1993,11,25,None,None,'F',False),as_of=date(2026,9,30))
    work=ReadingContext(f,'pungun','work')
    love=ReadingContext(f,'pungun','love')
    assert insight(work)['scene']!=insight(love)['scene']
    original=insight(love)['scene']
    love.revise()
    assert original not in insight(love)['scene']


def test_contact_refusal_boundary_is_not_replaced_by_generic_relationship_advice():
    f=build_features(build_chart(1993,11,25,None,None,'F',False),as_of=date(2026,9,30))
    for topic in (None,{'choice5':'e'}):
        ctx=ReadingContext(f,'yeondam','love',topic)
        assert '추가 연락을 멈추고' in insight(ctx)['scene']
        assert '연락' in ctx.action and ('멈추' in ctx.action or '멈춰' in ctx.action)


@pytest.mark.parametrize('lens', CASES)
@pytest.mark.parametrize('concern', OBJECTS)
def test_every_allowed_character_concern_combination_has_a_grounded_scene(lens,concern):
    f=build_features(build_chart(1984,6,3,9,30,'M',True),as_of=date(2026,9,30))
    ctx=ReadingContext(f,lens,concern)
    result=insight(ctx)
    assert result['proof'] and result['mechanism'] and result['counter']
    assert result['scene'].startswith('예를 들어')
    assert not scan(result)
