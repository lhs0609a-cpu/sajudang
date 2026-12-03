"""Check useful free payoffs, selection fidelity and boundaries."""
from datetime import date
import pytest
from engine.calendar import build_chart
from engine.features import build_features
from engine.rule_reading import analyze, RuleContext
from engine.first_reading_teaser import segment
from engine.teaser_story import story
from engine import free_reading_cases as cases


@pytest.fixture(scope='module')
def features():
    return build_features(build_chart(1993,11,25,None,None,'F',False),as_of=date(2026,10,6))


def test_salary_saving_and_exam_receive_different_concrete_cases(features):
    earn=analyze(features,'pungun','money',{'choice':'pay','choice3':'earn'})
    keep=analyze(features,'pungun','money',{'choice':'pay','choice3':'keep'})
    exam=analyze(features,'pungun','work',{'choice':'exam'})
    assert cases.choose(earn)==cases.PAY
    assert cases.choose(keep)==cases.KEEP
    assert cases.choose(exam)==cases.EXAM
    assert story(earn,'portrait').answer!=story(keep,'portrait').answer
    assert '시험' in story(exam,'portrait').title
    assert all(text in cases.render(keep) for text in ('300만 원','240만 원','60만 원','20만 원','40만 원'))


@pytest.mark.parametrize('concern',cases.CASES)
def test_free_case_has_scene_dialogue_alternative_and_review(features,concern):
    p=analyze(features,'pungun',concern)
    text=cases.render(p)
    case=cases.choose(p)
    assert all(value in text for value in (case.scene,case.missed,case.say,case.next,case.result))
    assert '가상의 사례' in text
    assert '다음 선택에서 남길 세 줄' in text
    assert cases.plain_truth(p)


def test_rest_is_not_turned_into_new_work(features):
    p=analyze(features,'pungun','money',{'choice5':'pause'})
    assert cases.render(p)==cases.plain_truth(p)==''
    for stage in ('portrait','0','2'):
        assert story(p,stage).answer=='쉬겠다고 정한 내 선택'


def test_rejected_reading_is_not_repeated_as_a_teaser(features):
    ctx=RuleContext(features,'pungun','money');ctx.revise()
    for stage in ('portrait','0','2'):
        body=segment(ctx,stage)['html']
        assert '앞선 결론을 보류' in body
        assert 'teaser-mask' not in body
