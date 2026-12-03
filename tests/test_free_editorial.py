"""A shorter first reading must still deliver its answer and preserve evidence."""
from datetime import date
from html.parser import HTMLParser

import pytest

from engine.calendar import build_chart
from engine.features import build_features
from engine.report import build_report
from engine.evidence_packet import LENS_AXES
from engine import rule_reading as r
from engine.rule_speech import render as speak


class Reading(HTMLParser):
    def __init__(self):
        super().__init__()
        self.depth = 0
        self.visible = []
        self.sections = {}
        self.part = None

    def handle_starttag(self, tag, attrs):
        if tag == 'details':
            self.depth += 1
        if tag == 'section' and 'data-reading-part' in dict(attrs):
            self.part = dict(attrs)['data-reading-part']
            self.sections[self.part] = []

    def handle_endtag(self, tag):
        if tag == 'details':
            self.depth -= 1
        if tag == 'section':
            self.part = None

    def handle_data(self, text):
        if not self.depth:
            self.visible.append(text)
            if self.part:
                self.sections[self.part].append(text)


@pytest.fixture(scope='module')
def chart():
    return build_features(build_chart(1993, 11, 25, None, None, 'F', False), as_of=date(2026, 10, 12))


@pytest.mark.parametrize('concern', r.NAMES)
@pytest.mark.parametrize('lid', LENS_AXES)
def test_first_answer_is_complete_before_optional_analysis(chart, concern, lid):
    rep = build_report(chart, 'editorial-test', lid, 'free', concern)
    body = next(c['reader_html'] for c in rep['cuts'] if c['id'] == 'spine_depth')
    read = Reading(); read.feed(body)
    first = ' '.join(read.visible)
    # Generous ceiling: guards against accidentally reopening entire workbooks.
    assert 200 < len(first) < 2400
    if lid == 'pungun':
        assert all(read.sections.get(k) for k in ('scene', 'cost', 'say', 'check'))
    else:
        assert all(s in first for s in ('이 순서로 읽은 이유', '한 번에 바꿀 것은 하나', '이 설명이 맞지 않는 경우'))
    assert 'data-free-casebook="complete"' in body
    assert 'data-free-analysis="complete"' in body
    assert 'data-free-decision-depth=' in body
    assert 'data-free-casebook' not in first
    assert '힘”를' not in body


def test_sentence_register_preserves_quotes_headings_and_calculations():
    source = '<h3>바꾼 뒤에는 이 차이를 보세요</h3><p data-id="role.식상">확인했습니다. 설명과 다릅니다. 기록을 남기세요. “기록을 남기세요.” <q>확인했습니다.</q> <code>role.식상</code> 2026년 3개.</p>'
    out = speak(source, 'pungun')
    assert '확인했소. 설명과 다르오. 기록을 남기시오.' in out
    assert '“기록을 남기세요.”' in out
    assert '<q>확인했습니다.</q>' in out
    assert '<h3>바꾼 뒤에는 이 차이를 보세요</h3>' in out
    assert '<code>role.식상</code> 2026년 3개.' in out
    assert 'data-id="role.식상"' in out
    assert speak(source, 'sigye') == source
    assert speak('<h2>쓸 수 있는 결과입니다.</h2>', 'pungun') == '<h2>쓸 수 있는 결과요.</h2>'
