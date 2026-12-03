import re
from engine.paragraph_layout import split_prose, evidence_lines


def words(value):
    return re.sub(r'\s+', ' ', re.sub('<[^>]+>', ' ', value)).strip()


def test_long_prose_preserves_words_and_balanced_emphasis():
    paragraph = '<p class="body">' + ('A complete sentence with <b>important facts</b>. Another complete sentence. ' * 12).strip() + '</p>'
    actual = split_prose(paragraph)
    assert words(actual) == words(paragraph)
    assert actual.count('<p class="body">') > 1
    assert actual.count('<b>') == actual.count('</b>') == 12
    for body in re.findall(r'<p[^>]*>(.*?)</p>', actual):
        assert body.count('<b>') == body.count('</b>')
    assert 'reading-pause' in actual


def test_short_and_single_sentence_prose_is_not_cut_mid_sentence():
    short = '<p>A short <a href="/help">linked explanation</a>.</p>'
    assert split_prose(short) == short
    sentence = '<p>' + 'word ' * 80 + 'end.</p>'
    assert split_prose(sentence) == sentence


def test_evidence_breaks_only_top_level_separators():
    value = 'Fact 1 · Fact 2 <i class="gl">(meaning · context)</i> · Fact 3'
    actual = evidence_lines(value)
    assert actual.count('<br/>') == 2
    assert words(actual) == words(value)
    assert '(meaning · context)' in actual


def test_screen_scanner_reads_current_edition_and_preview(monkeypatch):
    from engine import report, screenscan
    def build(*args, **kwargs):
        return {'cuts': [{'id':'sample','source':'evidence','html':'old body',
                          'reader_html':'current body'}],
                'locked':[{'title':'old title','teaser':'old preview',
                           'reader_title':'current title','reader_teaser':'current preview'}]}
    monkeypatch.setattr(report, 'build_report', build)
    result = screenscan._engine_text()
    for screen in ('c2', 'd0'):
        assert 'current body' in result[screen]
        assert 'old body' not in result[screen]
    assert 'current title' in result['c4']
    assert 'current preview' in result['c4']
    assert 'old preview' not in result['c4']
