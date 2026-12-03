"""Editorial regressions from the v12 production purchase-value audit."""
from datetime import date
from itertools import combinations
from html.parser import HTMLParser
import re
import pytest
from engine.calendar import build_chart
from engine.features import build_features
from engine.rule_reading import analyze
from engine.report import build_report
from engine.resolution_plan import select,render
from engine.rule_speech import render as speech
from engine.guard import check,SAFE_FALLBACK
from engine import resolution_variants as variants

class Visible(HTMLParser):
 def __init__(self):super().__init__();self.depth=0;self.text=[]
 def handle_starttag(self,tag,attrs):
  if tag=='details':self.depth+=1
 def handle_endtag(self,tag):
  if tag=='details':self.depth-=1
 def handle_data(self,data):
  if not self.depth:self.text.append(data)
def visible(html):
 v=Visible();v.feed(html);return ' '.join(v.text)

@pytest.fixture(scope='module')
def charts():
 return [build_features(build_chart(*b,None,None,'F',False),as_of=date(2026,10,12)) for b in [(1993,11,25),(1978,7,31),(1984,4,5)]]

@pytest.mark.parametrize('concern,topic', [('money',{'choice':'pay'}),('money',{'choice3':'keep'}),('work',{'choice':'exam'}),('dir',{})])
def test_prior_high_overlap_pairs_have_distinct_problems_and_actions(charts,concern,topic):
 plans=[analyze(f,'pungun',concern,topic) for f in charts]
 cases=[select(p)['case'] for p in plans]
 for field in ('question','evidence','action','switch','next_action'):
  assert len({getattr(c,field) for c in cases})==3,field
 paragraphs=[set(re.findall(r'<p>(.*?)</p>',render(p).split('<details')[0])) for p in plans]
 for a,b in combinations(paragraphs,2):assert len(a&b)<min(len(a),len(b))/2

@pytest.mark.parametrize('stage',[None,'ready','unclear','shared'])
def test_exam_is_about_learning_and_scoring_not_employer_negotiation(charts,stage):
 for f in charts:
  topic={'choice':'exam'}
  if stage:topic['choice4']=stage
  report=build_report(f,'exam-context','pungun','one','work',extras={'topic':topic})
  body=' '.join(visible(c['reader_html']) for c in report['cuts'] if c['id'] in ('spine_depth','daeun_now','counter','concern_pattern'))
  assert SAFE_FALLBACK not in str(report)
  for wrong in ('서로 확인한 약속','줄일 업무나 추가 권한','응시 준비 비용표에서 실제로 합의한 의무','시험 안내문에서 혼자 알고 있던','상대의 답이나 직접 적용','상대·역할·반복 비용','일을 그만두거나 관계·거래','알고 있는 기준과 상대에게 실제로 전한 기준'):
   assert wrong not in body,wrong

def test_salary_paid_resolution_goes_beyond_free_contribution_records(charts):
 c=select(analyze(charts[0],'pungun','money',{'choice':'pay'}))['case']
 assert '보상 결정만' in c.question and '결정권자' in c.evidence
 assert '성과 설명을 다시 늘리지' in c.action and '시점이 다시 미뤄지면' in c.next_action

def test_new_cases_pass_guard():
 for c in (variants.SALARY_AUTHORITY,variants.SAVING_REBOUND,variants.EXAM_RETENTION,variants.EXAM_SCORING,variants.DIR_ENTRY):
  assert check(str(c))[0],check(str(c))

def test_particle_error_is_absent_even_inside_free_details(charts):
 for f in charts:
  report=build_report(f,'particle','pungun','one','money',extras={'topic':{'choice':'pay'}})
  assert '성과과' not in str(report)

def test_character_inflection_preserves_quotes_and_headings():
 s='<h3>멈춥니다</h3><p>멈춥니다. 바꿉니다. 좁힙니다. 알립니다. 살핍니다. “바꿉니다.”</p>'
 result=speech(s,'pungun')
 assert '<h3>멈춥니다</h3>' in result and '“바꿉니다.”' in result
 assert '멈추오. 바꾸오. 좁히오. 알리오. 살피오.' in result
 assert speech('가중치가 0입니다. 값은 2입니다.','pungun')=='가중치가 0이오. 값은 2요.'
