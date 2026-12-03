"""v11 audit regressions: nine identical paragraphs, repeat questions, particles."""
from copy import deepcopy
from datetime import date
from html import unescape
import re
import pytest
from engine.calendar import build_chart
from engine.features import build_features
from engine.rule_reading import analyze
from engine.report import build_report
from engine.paid_resolution import select,render
from engine.resolution_plan import supporting_action,limit_action
from engine.resolution_cases import CASES
from engine.guard import check,SAFE_FALLBACK

TOPICS=[('money',{'choice':'pay'}),('money',{'choice3':'keep'}),('work',{}),
 ('work',{'choice':'exam'}),('love',{}),('people',{}),('dir',{})]

@pytest.fixture(scope='module')
def charts():
 return [build_features(build_chart(*b,None,None,'F',False),as_of=date(2026,10,12))
         for b in [(1993,11,25),(1978,7,31),(1984,4,5)]]

@pytest.mark.parametrize('concern,topic',TOPICS)
def test_birth_changes_evidence_action_and_reversal_not_just_order(charts,concern,topic):
 plans=[select(analyze(f,'pungun',concern,topic)) for f in charts]
 for field in ('question','evidence','action','switch','next_action'):
  assert len({getattr(p['case'],field) for p in plans})>=2,field
 paragraphs=[]
 for f in charts:
  p=analyze(f,'pungun',concern,topic)
  item=select(p)
  assert set(item['evidence_ids'])<=p.facts.keys()
  body=render(p).split('<details')[0]
  paragraphs.append(set(re.findall(r'<p>(.*?)</p>',body)))
 assert len(set.intersection(*paragraphs))<min(map(len,paragraphs))/2

def test_direct_answers_can_override_chart_order_without_claiming_outcomes(charts):
 f=charts[0]
 before=select(analyze(f,'pungun','money',{'choice':'pay'}))
 after=select(analyze(f,'pungun','money',{'choice':'pay','choice4':'shared'}))
 assert before['route']=='record' and after['route']=='cost'
 assert before['case'].action!=after['case'].action
 assert 'input.choice4' in after['evidence_ids']
 assert '아직 해보지 않았다면' in render(analyze(f,'pungun','money',{'choice':'pay','choice4':'shared'}))

def test_support_and_limit_evidence_change_concrete_followup(charts):
 p=analyze(charts[0],'pungun','work')
 actions=[]
 for mode in ('absent','hidden_only','expressed_only','expressed_rooted'):
  other=deepcopy(p);other.facts['role.'+other.source]['value']['mode']=mode
  actions.append(supporting_action(other))
 assert len(set(actions))==4
 q=deepcopy(p);q.facts['role.'+q.controller]['value']['season']=False
 assert limit_action(q)!=limit_action(p)

@pytest.mark.parametrize('key',CASES)
def test_all_routes_change_real_work_and_pass_guard(key):
 cases=CASES[key]
 assert len(cases)==4
 for field in ('question','evidence','action','switch','next_action'):
  assert len({getattr(c,field) for c in cases})==4
 for c in cases:
  assert check(str(c))[0],(key,check(str(c)))

def test_career_after_action_review_does_not_repeat_enjoyment_or_fit(charts):
 cases=[select(analyze(f,'pungun','dir'))['case'] for f in charts]
 assert all('계속하고 싶' not in c.question for c in cases)
 assert any('본업' in c.question for c in cases)
 assert any('피드백' in c.question for c in cases)

def test_exam_review_tests_evidence_of_effect_not_just_which_practice(charts):
 cases=[select(analyze(f,'pungun','work',{'choice':'exam'}))['case'] for f in charts]
 assert all('어느 쪽에 시간' not in c.question for c in cases)
 assert any('비교할 자료' in c.question for c in cases)
 assert any('답안의 오류' in c.question for c in cases)

@pytest.mark.parametrize('concern,topic',TOPICS)
def test_known_particle_errors_are_absent_in_full_paid_report(charts,concern,topic):
 wrong=('기준와','항목와','역할와','겁재과','겁재을','목를','금를','토을','화을','수을')
 for f in charts:
  report=build_report(f,'particle-review','pungun','one',concern,extras={'topic':topic})
  body=' '.join(c['reader_html'] for c in report['cuts'])
  assert SAFE_FALLBACK not in body
  assert not any(s in body for s in wrong)
  free=build_report(f,'particle-review','pungun','free',concern,extras={'topic':topic})
  assert all('data-resolution-route' not in c['reader_html'] for c in free['cuts'])

def test_reported_breakup_never_becomes_a_request_for_repeated_contact(charts):
 p=analyze(charts[0],'pungun','love',{'choice':'broke'})
 item=select(p)
 assert '현재 확인된 의사' in item['case'].question
 assert '연락을 반복하는 과제로 만들지' in item['case'].action
 assert 'input.choice' in item['evidence_ids']

@pytest.mark.parametrize('topic',[{'choice5':'pause'},{'choice4':'overloaded'}])
def test_no_review_assignment_when_resting(charts,topic):
 p=analyze(charts[0],'pungun','work',topic)
 assert select(p) is None and 'paid-resolution' not in render(p)
