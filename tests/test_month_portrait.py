from copy import deepcopy
from datetime import date
from itertools import product
import pytest
from engine.calendar import build_chart
from engine.features import build_features
from engine.rule_reading import analyze
from engine import personal_portrait as portrait,portrait_month_library as lib,period_questions
from engine.rule_journey import paid_pitch
from engine.rule_chapters import render as chapter
from engine.report import build_report


def features(year=1970,month=1,day=14):
    return build_features(build_chart(year,month,day,7,0,'F',True),as_of=date(2026,10,6))


def test_all_hundred_cells_are_authored_without_truncated_rows():
    assert set(lib.ROWS)==set(lib.GODS)
    assert all(len(row)==10 for row in lib.ROWS.values())
    assert set(lib.READINGS)==set(product(lib.GODS,repeat=2))
    assert len({row.headline for row in lib.READINGS.values()})==100
    assert len({row.scene for row in lib.READINGS.values()})==100
    assert len({row.action for row in lib.READINGS.values()})==100


def test_previously_identical_real_births_now_have_distinct_reason_and_action():
    p=analyze(features(),'pungun','money')
    other=analyze(features(1978,7,31),'pungun','money')
    assert portrait.select(p).pattern_key==portrait.select(other).pattern_key
    assert lib.select(p)['key']!=lib.select(other)['key']
    assert portrait.heading(p)!=portrait.heading(other)
    assert portrait.interpretation(p).core!=portrait.interpretation(other).core
    assert lib.select(p)['reading'].action!=lib.select(other)['reading'].action


def test_month_selection_uses_exact_position_not_survey_or_year():
    baseline=None
    for concern in period_questions.ROWS:
        p=analyze(features(),'pungun',concern)
        selected=lib.select(p)
        baseline=baseline or selected
        assert selected==baseline
        assert selected['evidence_ids']==['natal.월주.stem_role','natal.월주.hidden']
        assert portrait.audit(p)['month_combination']['outer']==selected['key'][0]
        # Even changing a period fact cannot select natal personality prose.
        changed=deepcopy(p)
        changed.facts['period.annual']['value']['year']=2040
        assert lib.select(changed)==selected


@pytest.mark.parametrize('concern,group',period_questions.QUESTIONS)
def test_every_paid_question_has_an_actual_answer_and_evidence(concern,group):
    f=features();p=deepcopy(analyze(f,'pungun',concern))
    p.facts['period.current_decade']['value']['group']=group
    selected=period_questions.offer(p)
    assert all(ident in p.facts for ident in selected['evidence_ids'])
    assert paid_pitch(p,'daeun_now')[0]==selected['question']
    body=chapter('daeun_now',f,p)
    assert selected['question'] in body
    assert selected['answer'] in body


def test_no_current_period_does_not_invent_a_paid_period_answer():
    p=deepcopy(analyze(features(),'pungun','money'))
    p.facts.pop('period.current_decade',None)
    assert period_questions.offer(p) is None
    assert period_questions.render(p)==''


def test_rest_does_not_turn_into_tasks_or_a_new_paid_pitch():
    f=features();p=analyze(f,'pungun','money',{'choice5':'pause'})
    assert period_questions.offer(p)['answer'] not in period_questions.render(p)
    report=build_report(f,'rest-month','pungun','free','money',extras={'topic':{'choice5':'pause'}})
    assert report['free_journey']['paid'] is None


def test_free_locked_preview_does_not_leak_paid_answer():
    f=features();p=analyze(f,'pungun','money')
    report=build_report(f,'month-lock','pungun','free','money')
    locked=next(c for c in report['locked'] if c['id']=='daeun_now')
    item=period_questions.offer(p)
    assert locked['reader_question']==item['question']
    assert item['answer'] not in str(locked)
    assert not any(c['id']=='daeun_now' for c in report['cuts'])


def test_year_and_hour_readings_are_supported_and_unknown_time_is_excluded():
    from engine import portrait_position_library as positions
    f=features();p=analyze(f,'pungun','money')
    result=positions.select(p)
    assert {row['position'] for row in result}=={'년주','시주'}
    for row in result:
        evidence=p.facts[row['evidence_ids'][0]]['value']
        assert row['god']==max(evidence,key=lambda v:v['weight'])['ten_god']
        assert row['text'] in portrait.render(p)
    unknown=build_features(build_chart(1970,1,14,None,None,'F',False),as_of=date(2026,10,6))
    assert [row['position'] for row in positions.select(analyze(unknown,'pungun','money'))]==['년주']
