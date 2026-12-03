from dataclasses import replace
from datetime import date

import pytest
from engine.calendar import build_chart
from engine.features import build_features
from engine import rule_reading as rules
from engine import free_reading_brief as brief
from engine.rule_consultation import core


@pytest.fixture(scope='module')
def chart():
    return build_features(build_chart(1993, 11, 25, None, None, 'F', False), as_of=date(2026, 10, 12))


@pytest.mark.parametrize('concern', rules.NAMES)
@pytest.mark.parametrize('decision', tuple(rules.OPERATIONS))
def test_brief_compares_conditions_without_inventing_known_birth_time(chart, concern, decision):
    p = replace(rules.analyze(chart, 'pungun', concern), decision=decision)
    html = brief.render(p)
    assert '시주' not in html
    if decision == 'withdrawn':
        assert not brief.comparison(p)
        assert 'brief-action' not in html
    else:
        assert len(brief.comparison(p)) == 2
        assert '지금 확인할 한 가지' in html
        assert '이 설명이 맞지 않는 경우' in html


@pytest.mark.parametrize('topic', [{'choice5': 'pause'}, {'choice4': 'overloaded'}])
def test_resting_reader_gets_no_comparison_or_assignment(chart, topic):
    p = rules.analyze(chart, 'pungun', 'work', topic)
    assert brief.comparison(p) == []
    assert 'brief-action' not in brief.render(p)
    assert '지금 실행할 과제는 없습니다' in brief.render(p)


def test_personal_reading_starts_with_current_problem_without_duplicate_generic_brief(chart):
    html = core(rules.analyze(chart, 'pungun', 'money', {'choice': 'pay', 'choice3': 'earn'}))
    assert 'data-personal-portrait' in html
    assert html.index('free-reading-choice') < html.index('<details')
    assert 'data-free-decision-brief' not in html


def test_generated_markup_escapes_frame_content(chart, monkeypatch):
    from engine import rule_consultation as consultation
    original = consultation.frame
    monkeypatch.setattr(consultation, 'frame', lambda p: replace(original(p), document='<script>alert(1)</script>'))
    p = rules.analyze(chart, 'pungun', 'work')
    html = brief.render(p)
    assert '<script>' not in html
    assert '&lt;script&gt;' in html


@pytest.mark.parametrize('concern,topic', [
    ('money', {'choice': 'pay', 'choice3': 'earn'}),
    ('money', {'choice3': 'keep'}),
    ('work', {'choice': 'exam'}),
    ('love', {}),
])
def test_generic_brief_example_is_explicit_and_not_repeated(chart, concern, topic):
    from html import escape
    from engine.free_reading_cases import choose
    p = rules.analyze(chart, 'pungun', concern, topic)
    html = brief.render(p)
    scene = escape(choose(p).scene)
    assert html.count(scene) == 1
    assert html.index('data-free-decision-brief') < html.index(scene)
    assert '내 경험과 비교해 볼 예시' in html


@pytest.mark.parametrize('concern', rules.NAMES)
def test_paid_continuation_question_is_answered_in_actual_paid_body(chart, concern):
    from html import unescape
    from engine.report import build_report
    p = rules.analyze(chart, 'pungun', concern)
    report = build_report(chart, 'synthetic-continuation', 'pungun', 'free', concern)
    paid = report['free_journey']['paid']
    assert paid['chapter_id'] == 'concern_pattern'
    # Self-reading chapters are replaced at report assembly; check what buyers
    # actually receive rather than the legacy generic comparison renderer.
    from engine.self_current_problem import general
    assert paid['question'] == general(p)['question']
    entitled = build_report(chart, 'synthetic-continuation', 'pungun', 'one', concern)
    body = next(c['reader_html'] for c in entitled['cuts'] if c['id']==paid['chapter_id'])
    assert paid['question'] in unescape(body)
    assert all(point in unescape(body) for point in paid['answer_points'])
    assert len(paid['answer_points']) == 3


def test_resting_reader_has_no_recognition_scene_or_sales_continuation(chart):
    from engine.report import build_report
    p = rules.analyze(chart, 'pungun', 'work', {'choice5': 'pause'})
    assert brief.recognition(p) == ''
    report = build_report(chart, 'synthetic-rest', 'pungun', 'free', 'work', extras={'topic': {'choice5': 'pause'}})
    assert report['free_journey']['paid'] is None
