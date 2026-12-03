"""Behavioral contracts: distinct advice, truthful previews, preserved boundaries."""
from datetime import date
from html import unescape
import re

import pytest
from engine.lens import released
from engine.calendar import build_chart
from engine.features import build_features
from engine.report import build_report
from engine.rule_reading import analyze, RuleContext
from engine.first_reading_teaser import segment
from engine.counselor_focus import METHODS, select, free, paid
from engine.concern_reading import NAMES


@pytest.fixture(scope='module')
def chart():
    return build_features(build_chart(1993, 11, 25, None, None, 'F', False), as_of=date(2026, 10, 23))


def text(html):
    return re.sub(r'\s+', ' ', unescape(re.sub('<[^>]*>', ' ', html))).strip()


@pytest.mark.parametrize('concern', NAMES)
def test_distinct_methods_give_distinct_free_actions_and_next_decisions(chart, concern):
    items=[select(analyze(chart,lens,concern)) for lens in METHODS]
    for field in ('question','method_scene','answer','action','next_question','choices'):
        assert len({item[field] for item in items}) == 19, field
    for lens,item in zip(METHODS,items):
        first=text(segment(RuleContext(chart,lens,concern),'portrait')['html'])
        core=text(free(analyze(chart,lens,concern)))
        assert item['question'] in first and item['answer'] in first
        assert item['question'] in core and item['answer'] in core and item['action'] in core
        # Opening proves its value without serializing the whole paid comparison.
        assert item['b'] not in first and item['b'] not in core


@pytest.mark.parametrize('lens', METHODS)
def test_offer_preview_and_promised_choices_exist_in_entitled_body(chart,lens):
    report=build_report(chart,'synthetic-counselor',lens,'free','money')
    if not report['sells']:
        assert report['free_journey']['paid'] is None
        return
    unlocked=build_report(chart,'synthetic-counselor',lens,'one','money')
    offer=report['free_journey']['paid']
    cut=next(c for c in report['locked'] if c['id']==offer['chapter_id'])
    body=text(next(c['reader_html'] for c in unlocked['cuts'] if c['id']==offer['chapter_id']))
    assert text(cut['reader_teaser']) in body
    assert text(cut['reader_teaser']) != cut['title']
    # Journey is neutral Korean; paid prose may use character speech.
    raw=text(paid(analyze(chart,lens,'money')))
    assert offer['question'] in raw
    assert all(point in raw for point in offer['answer_points'])
    assert 'data-counselor-comparison' not in str(report['cuts'])


@pytest.mark.parametrize('topic', [{'choice5':'pause'},{'choice4':'overloaded'}])
def test_rest_or_no_contact_never_receives_a_counselor_assignment(chart,topic):
    for lens in METHODS:
        p=analyze(chart,lens,'love',topic)
        from engine.rule_reading import boundary_action
        if boundary_action(p):
            assert select(p) is None
            assert free(p)==paid(p)==''
        p=analyze(chart,lens,'love',topic,revised=True)
        assert select(p) is None


def test_explicit_no_contact_is_not_replaced_by_a_new_counselor_method(chart):
    p=analyze(chart,'yeondam','love',{'choice5':'e'})
    assert 'explicit_no_contact' in p.packet['boundaries']
    assert select(p) is None and free(p)==paid(p)==''
    opening=segment(RuleContext(chart,'yeondam','love',{'choice5':'e'}),'portrait')['html']
    assert '추가 연락' in opening
    assert METHODS['yeondam'].question not in opening


def test_context_is_escaped_and_unconfirmed_reasons_stay_conditional(chart,monkeypatch):
    from engine import rule_consultation
    from dataclasses import replace
    original=rule_consultation.frame
    monkeypatch.setattr(rule_consultation,'frame',lambda p,*args:replace(original(p,*args),finish='<script>bad</script>'))
    body=free(analyze(chart,'haengsu','work'))
    assert '<script>' not in body and '&lt;script&gt;' in body
    from engine.self_current_problem import general
    cases=[general(analyze(chart,'pungun',c)) for c in NAMES]
    assert len({x['question'] for x in cases})==len(NAMES)
    assert all(x['preview'].startswith('예를 들어') and '해당한다면' in x['preview'] for x in cases)


@pytest.mark.parametrize('person', released(), ids=lambda row: row['id'])
def test_free_catalogue_matches_every_single_purchase_chapter(chart, person):
    lens_id = person['id']
    def report(tier):
        return build_report(chart, 'catalogue-check', lens_id, tier, 'work', axis4='INFP')

    preview = report('free')
    if not person['price']:
        assert not preview['locked'] and preview['free_journey']['paid'] is None
        return
    single = {cut['id']: cut for cut in report('one')['cuts']}
    complete = {cut['id']: cut for cut in report('all')['cuts']}
    subscription = {cut['id'] for cut in report('sub')['cuts']}
    for cut in preview['locked']:
        chapter = cut['id']
        assert (cut['need_tier'] == 'one') == (chapter in single)
        assert cut['included_in_subscription'] == (chapter in subscription)
        excerpt = text(cut['reader_teaser'])
        assert excerpt and excerpt in text(complete[chapter]['reader_html'])
