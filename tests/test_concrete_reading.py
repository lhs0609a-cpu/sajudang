from types import SimpleNamespace
import pytest
from engine.concrete_reading import SCENES, concern_scene

@pytest.mark.parametrize('concern',SCENES)
@pytest.mark.parametrize('group',SCENES['work'])
def test_scene_uses_current_concern_and_counted_chart_role(concern,group):
    roles={g:SimpleNamespace(group=g,counted=3 if g==group else 1) for g in SCENES['work']}
    ctx=SimpleNamespace(concern=concern,roles=roles,revised=False)
    html=concern_scene(ctx)
    assert SCENES[concern][group] in html
    assert all(v not in html for g,v in SCENES[concern].items() if g!=group)
    ctx.revised=True
    assert concern_scene(ctx)==''

def test_tied_roles_are_read_together_instead_of_inventing_a_winner():
    ctx=SimpleNamespace(concern='real_estate',revised=False,roles={
        g:SimpleNamespace(group=g,counted=3 if g in ('비겁','재성') else 1) for g in SCENES['work']})
    html=concern_scene(ctx)
    assert SCENES['real_estate']['비겁'] in html
    assert SCENES['real_estate']['재성'] in html
