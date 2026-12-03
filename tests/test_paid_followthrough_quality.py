"""Behavioral regressions for context, real variation, continuation and access."""
from copy import deepcopy
from datetime import date
from html import unescape
import re
import pytest
from engine.calendar import build_chart
from engine.features import build_features
from engine.rule_reading import analyze
from engine.report import build_report
from engine.paid_decision_brief import select, render
from engine.paid_followup_cases import followup
from engine.guard import SAFE_FALLBACK


@pytest.fixture(scope='module')
def charts():
    return [build_features(build_chart(*birth,None,None,'F',False),as_of=date(2026,10,12))
            for birth in ((1993,11,25),(1978,7,31),(1984,4,5))]


@pytest.mark.parametrize('concern,topic',[
    ('money',{'choice':'pay'}),('money',{'choice3':'keep'}),('work',{'choice':'org'}),
    ('work',{'choice':'exam'}),('love',{}),('people',{}),('dir',{})])
def test_birth_changes_actual_followup_cases_and_actions(charts,concern,topic):
    cases=[select(analyze(f,'pungun',concern,topic))['case'] for f in charts]
    assert len({c.scene for c in cases})>=2
    assert len({c.a_when for c in cases})>=2
    assert len({c.b_when for c in cases})>=2
    assert len({c.question for c in cases})>=2


@pytest.mark.parametrize('tier',['free','one'])
def test_salary_never_becomes_client_pricing_in_full_report(charts,tier):
    for f in charts:
        report=build_report(f,'salary-context','pungun',tier,'money',extras={'topic':{'choice':'pay','choice3':'earn'}})
        text=' '.join(c['reader_html'] for c in report['cuts'])
        assert SAFE_FALLBACK not in text
        assert not any(word in text for word in ('견적','납품','고객','원래 가격','추가분','단가'))
        assert '평가' in text and '급여' in text


def test_reported_stage_changes_question_without_claiming_agreement(charts):
    f=charts[0]
    before=select(analyze(f,'pungun','money',{'choice':'pay','choice4':'unclear'}))
    after=select(analyze(f,'pungun','money',{'choice':'pay','choice4':'ready'}))
    assert before['case'].question!=after['case'].question
    assert 'input.choice4' in after['evidence_ids']
    assert '실제로 있었는지는 별도로 확인' in after['reason']


def test_disclosed_relationship_boundary_is_not_replaced_by_more_persuasion(charts):
    from engine.paid_followup_cases import disclosed_context
    p=analyze(charts[0],'pungun','love',{'choice':'broke','choice2':'trust'})
    body=disclosed_context(p,'love')
    assert '서로 대화할 의사가 있을 때만' in body
    assert '설득을 반복하지 않습니다' in body
    assert '확인된 사실을 단순한 표현 차이로 덮지' in body


def test_secondary_evidence_changes_next_action(charts):
    p=analyze(charts[0],'pungun','work')
    variants=[]
    for mode in ('hidden_only','expressed_only','expressed_rooted','absent'):
        other=deepcopy(p);other.facts['role.'+p.source]['value']['mode']=mode
        variants.append(followup(other,'work'))
    assert len(set(variants))==4


def test_switch_keeps_the_same_problem_instead_of_inventing_next_scene(charts):
    from engine.paid_followup_cases import adapt
    from engine.paid_decision_brief import CASES
    p=analyze(charts[0],'pungun','work',{'choice':'exam','choice4':'unclear'})
    case=adapt(p,'exam',CASES['exam'])
    assert '시간이 오래 걸린다면' in case.b_when
    assert '어느 단계가 오래 걸리는지' in case.result
    assert '새 자료' not in case.result
    p=analyze(charts[0],'pungun','love',{'choice4':'ready'})
    case=adapt(p,'love',CASES['love'])
    assert '연락을 원하지 않는다고' in case.b_when
    assert '추가 설득을 멈춥니다' in case.result
    assert '빈도' not in case.result


def test_thin_paid_chapters_explain_application_without_fabricated_contacts(charts):
    report=build_report(charts[0],'chapter-context','pungun','one','money',extras={'topic':{'choice':'pay'}})
    cuts={c['id']:c['html'] for c in report['cuts']}
    assert '실제 갈등이 없거나' in cuts['place']
    assert '생활 전체의 결함' in cuts['lack']
    assert '실제 결과가 달라졌는지' in cuts['yongsin']


def test_one_comparison_and_complete_preview_without_free_leak(charts):
    for f in charts:
        free=build_report(f,'continuation','pungun','free','work')
        paid=build_report(f,'continuation','pungun','one','work')
        cut=next(c for c in paid['cuts'] if c['id']=='concern_pattern')
        locked=next(c for c in free['locked'] if c['id']=='concern_pattern')
        assert cut['html'].count('data-current-problem="work"')==1
        assert 'paid-common-comparison' not in cut['html']
        visible=lambda html:unescape(re.sub('<[^>]*>','',html))
        assert visible(locked['reader_teaser']) in visible(cut['reader_html'])
        assert not any('data-paid-brief=' in c['html'] for c in free['cuts'])
        assert SAFE_FALLBACK not in str(paid)


@pytest.mark.parametrize('topic',[{'choice5':'pause'},{'choice4':'overloaded'}])
def test_rest_does_not_gain_followup_assignments(charts,topic):
    p=analyze(charts[0],'pungun','work',topic)
    assert select(p) is None and render(p)=='' and followup(p,'work')==''
