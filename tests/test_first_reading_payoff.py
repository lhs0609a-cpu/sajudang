"""First answers are complete and continue into real free explanations."""
from datetime import date
import pytest
from engine.calendar import build_chart
from engine.features import build_features
from engine.rule_reading import RuleContext,analyze,conclusion,proof
from engine.first_reading_teaser import segment
from engine.concern_reading import present_hook_segments
from engine.reading_context import FOCUS,CONCERN_GROUP
from engine.report import build_report
from engine.rule_speech import render
from engine.rule_consultation import frame, focus
from engine.teaser_story import story

@pytest.fixture(scope='module')
def f():return build_features(build_chart(1993,11,25,None,None,'F',False),as_of=date(2026,10,4))

@pytest.mark.parametrize('concern',CONCERN_GROUP)
@pytest.mark.parametrize('lens',FOCUS)
def test_all_preview_promises_are_paid_off_without_payment(f,lens,concern):
    ctx=RuleContext(f,lens,concern)
    p=analyze(f,lens,concern)
    preview=present_hook_segments(ctx,[])
    report=build_report(f,'id',lens,'free',concern)
    rows={c['id']:c['html'] for c in report['cuts']}
    if lens=='pungun':
        assert all('data-complete-first-reading' in x['html'] for x in preview)
        assert 'data-self-story="whole-v1"' in rows['spine_depth']
        assert all('teaser-mask' not in x['html'] for x in preview)
        return
    assert 'data-free-decision-brief="complete"' in rows['spine_depth']
    assert render(proof(p),lens) in rows['spine_depth']
    assert str(f.year_num) in rows['spine_scene']
    assert p.term(p.lens_group) in rows['lens_bridge']
    assert all('teaser-mask' not in x['html'] for x in preview)
    assert all(p.decision not in x['html'] for x in preview)
    assert all(x['html']==x['reader_html'] for x in preview)
    assert all('이 해석을 고른 근거' in x['html'] for x in preview)
    assert all('계산된 배치를 비교해' not in x['html'] for x in preview)
    # The decisive condition has a real free payoff, including the secondary lens.
    assert render(focus(p),lens) in ''.join(rows.values())
    assert render(frame(p,p.lens_group).cost,lens) in rows['lens_bridge']
    for stage,cut,anchor in [('portrait','spine_depth','free-core'),('0','spine_scene','free-period'),('2','lens_bridge','free-perspective')]:
        s=story(p,stage)
        assert render(s.sentence,lens) in rows[cut]
        raw=segment(ctx,stage)['html']
        from html import unescape
        assert s.sentence in unescape(raw)
        assert f'href="/pay?step=d0#{anchor}"' in raw

def test_refusal_and_rest_never_create_urgency(f):
    ctx=RuleContext(f,'pungun','money',{'choice5':'pause'})
    assert '실행 과제를 붙이지 않습니다' in segment(ctx,'2')['html']
    ctx.revise()
    assert '앞선 결론을 보류' in segment(ctx,'2')['html']
