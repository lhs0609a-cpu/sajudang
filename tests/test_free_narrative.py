"""Free narrative routes must all resolve to the same chart-based engine."""
from datetime import date
import pytest
from engine.calendar import build_chart
from engine.features import build_features
from engine.rule_reading import RuleContext,analyze,core,periods,detail
from engine.free_narrative import build,period,perspective
from engine.reading_context import FOCUS,CONCERN_GROUP

@pytest.fixture(scope='module')
def f():return build_features(build_chart(1993,11,25,None,None,'F',False),as_of=date(2026,10,4))

@pytest.mark.parametrize('concern',CONCERN_GROUP)
@pytest.mark.parametrize('lens',FOCUS)
def test_every_character_has_one_consistent_engine_and_respects_rest(f,lens,concern):
    ctx=RuleContext(f,lens,concern,{'choice5':'pause'})
    p=analyze(f,lens,concern,ctx.topic)
    assert build(ctx)==core(p)
    assert period(ctx)==periods(p)
    assert perspective(ctx)==detail(p,'character')
    assert '실행할 과제로 두지 않습니다' in build(ctx)
    assert 'unknown_birth_time' in p.packet['boundaries']

def test_mismatch_withdraws_original_conclusion(f):
    ctx=RuleContext(f,'pungun','money')
    original=build(ctx)
    ctx.revise()
    assert '앞서 맞지 않는다고 답한 해석은 보류합니다' in build(ctx)
    assert original!=build(ctx)
