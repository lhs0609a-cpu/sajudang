import json
import re
from html import unescape
import pytest
from test_paid_signature import charts
from engine.rule_reading import analyze
from engine.self_knowledge import build
from engine.self_knowledge_branches import FACETS, CRITERIA
from engine.self_knowledge_money_links import LINKS
from engine.self_knowledge_narrative import MECHANISMS, paid


@pytest.mark.parametrize('mbti', ['INFP', 'ESTJ', None])
def test_free_adds_new_paragraphs_and_never_reinstates_unselected_motive(charts, mbti):
    assert set(FACETS) == set(CRITERIA) == set(LINKS) == set(charts)
    for pair, f in charts.items():
        p = analyze(f, 'pungun', 'money', {'choice': 'pay'})
        p.packet['self_mbti'] = mbti
        item = build(p)
        first = ' '.join(' '.join(card) for card in item['narrative']['first'])
        for ix, key in enumerate(('a', 'b')):
            branch = item['narrative']['branches'][key]
            paragraphs = [paragraph for chapter in branch.values() for paragraph in chapter]
            assert not [paragraph for paragraph in paragraphs if paragraph in first], pair
            assert len(paragraphs) == len(set(paragraphs))
            body = ' '.join(paragraphs)
            assert all(paragraph not in body for paragraph in FACETS[pair][1-ix])
            # The v26 fault: generic pair mechanism overrode the explicitly chosen reason.
            assert all(paragraph not in body for paragraph in MECHANISMS[pair])
            assert all(paragraph in body for paragraph in FACETS[pair][ix])
            assert LINKS[pair][ix] in body and LINKS[pair][1-ix] not in body
            assert body.count(CRITERIA[pair][ix]) <= 5
            assert not any(bad in body for bad in ['이해은', '이해과', '여지을', '월급를'])


def test_reported_real_condition_is_not_overridden_by_fear(charts):
    f = charts[('식상', '인성')]
    p = analyze(f, 'pungun', 'work', {'choice': 'exam'})
    p.packet['self_mbti'] = 'INFP'
    item = build(p)
    body = ' '.join(sum(item['narrative']['branches']['a'].values(), []))
    assert '작업의 끝' in body and '구체적인 작업이 진행되는 시간' in body
    assert '평가받는 나보다 다듬어야 할 대상' in body
    assert '덜 준비된 모습을 보이고 싶지 않은 마음' not in body
    # A different topic/MBTI must not smuggle in the other answer's motive.
    for mt in ['ESTJ', None]:
        p.packet['self_mbti'] = mt
        changed = build(p)
        assert changed['narrative']['branches']['a']['value'][0] == item['narrative']['branches']['a']['value'][0]


@pytest.mark.parametrize('choice', ['a', 'b'])
def test_paid_adds_content_without_reprinting_free_chapters(charts, choice):
    for pair, f in charts.items():
        p = analyze(f, 'pungun', 'money', {'choice': 'pay'})
        item = build(p)
        p.packet['self_response'] = dict(id=item['id'], answer='yes', choice=choice)
        continuation = unescape(paid(p, item))
        paragraphs = re.findall(r'<p(?: [^>]*)?>(.*?)</p>', continuation)
        free = json.dumps(item['narrative']['branches'], ensure_ascii=False)
        assert len(paragraphs) >= 9
        assert all(paragraph not in free for paragraph in paragraphs)


def test_selected_inputs_are_synthesized_with_reason_not_only_listed(charts):
    f = charts[('식상', '인성')]
    for topic in [{'choice': 'pay', 'choice3': 'earn'}, {'choice': 'pay', 'choice3': 'debt'}]:
        p = analyze(f, 'pungun', 'money', topic)
        item = build(p)
        first = ' '.join(sum(item['narrative']['first'], []))
        assert all(disclosure['text'] not in first for disclosure in item['narrative']['disclosures'])
        for key in ('a', 'b'):
            application = item['narrative']['branches'][key]['value'][1]
            assert all(label in application for label in item['inputs'])
            synthesis = ' '.join(item['narrative']['branches'][key]['value'])
            assert item['depth']['options'][0 if key == 'a' else 1]['label'] in synthesis
            assert CRITERIA[('식상', '인성')][0 if key == 'a' else 1] in synthesis
