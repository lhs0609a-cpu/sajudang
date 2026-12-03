from copy import deepcopy
from engine.reading_layout import compact

def cut(id,html):
    return {'id':id,'title':id,'reader_title':id,'reader_html':html}

TEXT='<p>먼저 약속한 마감과 나중에 더해진 업무를 따로 적어 보세요.</p>'

def test_exact_repetition_is_available_but_not_reprinted():
    rows=compact([cut('one',TEXT),cut('two',TEXT)])
    assert rows[0]['reader_html']==TEXT
    assert '<details class="reading-repeat">' in rows[1]['reader_html']
    assert TEXT in rows[1]['reader_html']
    assert 'one' in rows[1]['reader_html']
    assert compact(deepcopy(rows))==rows

def test_new_condition_and_negation_are_never_folded_as_duplicate():
    altered=TEXT.replace('적어 보세요','적지 마세요')
    rows=compact([cut('one',TEXT),cut('two',altered)])
    assert rows[1]['reader_html']==altered

def test_hidden_nested_evidence_does_not_claim_reader_has_seen_it():
    hidden=f'<details><summary>근거</summary><details>{TEXT}</details>{TEXT}</details>'
    rows=compact([cut('one',hidden),cut('two',TEXT)])
    assert rows[0]['reader_html']==hidden
    assert rows[1]['reader_html']==TEXT

def test_free_response_cannot_reference_other_request_or_locked_chapter():
    compact([cut('paid',TEXT)])
    assert compact([cut('free',TEXT)])[0]['reader_html']==TEXT


def test_first_read_synthesis_keeps_the_action_visible_and_response_order():
    rows=compact([cut('old-bank-section',TEXT),cut('spine_depth',TEXT)])
    assert [r['id'] for r in rows]==['old-bank-section','spine_depth']
    assert rows[1]['reader_html']==TEXT
    assert '<details class="reading-repeat">' in rows[0]['reader_html']

def test_exact_solar_boundary_is_not_replaced_by_independent_approximation():
    from engine.calendar import build_chart
    before=build_chart(1958,8,8,10,49,'M',True)
    after=build_chart(1958,8,8,10,50,'M',True)
    assert before.month_pillar.gz=='己未'
    assert after.month_pillar.gz=='庚申'
