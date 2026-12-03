"""Contradictory and partial answers must win over an appealing chart story."""
from datetime import date
import pytest
from engine.calendar import build_chart
from engine.features import build_features
from engine.reading_context import ReadingContext
from engine.reading_insight import insight
from engine.character_consultation import INTERVIEWS
from engine.consultation_decisions import READINGS, ACTIONS
from engine.report import build_report
from engine.concern_reading import questions,question,action
from engine.plain_reading import text


@pytest.fixture(scope='module')
def f():
    return build_features(build_chart(1993,11,25,None,None,'F',False),as_of=date(2026,9,30))


@pytest.mark.parametrize('lens',INTERVIEWS)
def test_every_valid_interview_answer_changes_the_opening_not_only_the_last_action(f,lens):
    headlines=set()
    for option in questions(lens,'work')['options4']:
        ctx=ReadingContext(f,lens,'work',{'choice4':option['id']})
        expected=question(ctx)
        assert ctx.summary()==expected
        headlines.add(ctx.summary())
        assert insight(ctx)['scene_source']=='answers'
        assert option['label'] in insight(ctx)['scene']
        assert '사주로 알아낸 사실이 아니라' in insight(ctx)['scene']
    assert len(headlines)==4


def test_equal_workload_is_not_rewritten_as_being_the_only_victim(f):
    alone=ReadingContext(f,'pungun','work',{'choice4':'shared','choice5':'compare'})
    balanced=ReadingContext(f,'pungun','work',{'choice4':'ready','choice5':'compare'})
    assert '서로 다르게 생각' in alone.summary()
    assert '이미 확인한 조건' in balanced.summary()
    assert '나눌 사람이 없는' not in balanced.summary()
    assert alone.summary()!=balanced.summary()
    assert alone.action==balanced.action  # q5 is unchanged; no fake variation.


@pytest.mark.parametrize('lens',INTERVIEWS)
def test_fifth_answer_alone_preserves_its_boundary_without_inventing_fourth(f,lens):
    for option in INTERVIEWS[lens][4]:
        ctx=ReadingContext(f,lens,'work',{'choice5':option['id']})
        assert ctx.answer_reading is None
        if lens in ('yeondam','dongja','yakcho'):
            assert ctx.action==ACTIONS[lens][ord(option['id'])-97][0]
        else:
            assert ctx.action==action(ctx)[0]
        assert option['label'] in insight(ctx)['scene']
        assert ctx.action_source=='answers'
        assert all(a['slot']!=4 for a in ctx.answers)


def test_rest_answer_does_not_require_accepting_a_task(f):
    ctx=ReadingContext(f,'dongja','health',{'choice4':'c'})
    assert '쉬어도' in ctx.action
    assert ctx.action_source=='answers'


def test_disagreement_still_retracts_an_answer_based_opening(f):
    ctx=ReadingContext(f,'pungun','work',{'choice4':'a','choice5':'a'})
    before=ctx.summary();ctx.revise()
    assert ctx.summary()!=before
    assert '처음 결론을 보류' in ctx.summary()
    assert insight(ctx)['scene_source']=='feedback'


def test_partial_answer_action_matches_full_report_and_source(f):
    topic={'choice5':'e'}
    ctx=ReadingContext(f,'yeondam','love',topic)
    report=build_report(f,'fit-check','yeondam','free','love',extras={'topic':topic})
    assert report['reading_basis']['action_source']=='직접 고른 상황'
    assert report['practice']['source_kind']=='selected_answers'
    assert ctx.action and '연락' in report['practice']['action']


def test_evidence_accordion_does_not_reintroduce_unverified_biography(f):
    report=build_report(f,'fit-check','pungun','all','work')
    for cut in report['cuts']:
        if cut['id'] not in ('spine_depth','spine_scene'):continue
        evidence=cut['reader_html'].split('<details class="reading-calculation">',1)[1]
        assert '실제 성격이나 경험을 측정한 값이 아니오' in evidence
        assert '회사를 자주 옮기오' not in evidence
        assert '몇 해를 기억하오' not in evidence
        assert cut['html']  # Source edition remains stored, not destroyed.


@pytest.mark.parametrize('topic', [{'choice4': 'c'}, {'choice5': 'e'}])
def test_partial_answers_are_acknowledged_in_the_followup_scene(f, topic):
    from engine.personal_reading import build_scene
    ctx = ReadingContext(f, 'yeondam', 'love', topic)
    body = build_scene(f, 'yeondam', 'love', topic, ctx)
    assert all(answer['label'] in body for answer in ctx.answers)
    assert '아직 세부 상황을 듣지 못했으므로' not in body
    assert ctx.action in body


def test_rejected_answer_reading_stays_withdrawn_in_scene_and_practice(f):
    from engine import probe
    from engine.personal_reading import build_scene
    topic = {'choice4': 'a', 'choice5': 'e'}
    ctx = ReadingContext(f, 'yeondam', 'love', topic)
    original = ctx.summary()
    ctx.revise()
    body = build_scene(f, 'yeondam', 'love', topic, ctx)
    assert original not in body
    assert ctx.summary() in body
    assert ctx.action in body
    payload = {'answers': {
        sid: str(next(i for i in range(len(p['opts'])) if i not in p.get('hit', [])))
        for sid, p in zip(probe.SPINE_IDS, probe._spine_probes(f))
    }}
    assert probe.turn_key(f, payload)
    report = build_report(f, 'rejected-answers', 'yeondam', 'all', 'love',
                          extras={'topic': topic, 'probe': payload})
    practice = report['practice']
    assert '처음 결론을 보류' in practice['decision']
    assert practice['specialist_verdict'] == practice['decision']
    assert practice['action'] == practice['specialist_action']
    assert practice['source_kind'] == 'selected_answers'


@pytest.mark.parametrize('lens', INTERVIEWS)
def test_full_answers_use_the_same_action_in_all_practice_fields(f, lens):
    report = build_report(f, 'practice-answers', lens, 'free', 'work',
                          extras={'topic': {'choice4': 'a', 'choice5': 'a'}})
    practice = report['practice']
    assert practice['action'] == practice['specialist_action'] == practice['example']
    assert practice['scene'] == practice['decision'] == practice['specialist_verdict']
    assert practice['source_kind'] == 'selected_answers'
