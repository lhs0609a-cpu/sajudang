from datetime import date
from itertools import product
import json
import pytest
from engine.calendar import build_chart
from engine.features import build_features
from engine.rule_reading import analyze
from engine.report import build_report
from engine.decision_workbench import build,QUESTIONS
from engine.guard import SAFE_FALLBACK
from schemas.api import ReportResponse

@pytest.fixture(scope='module')
def f():return build_features(build_chart(1993,11,25,None,None,'F',False),as_of=date(2026,10,12))

def outcome(data,answers):
 return next((r['outcome'] for r in data['rules'] if all(answers.get(k)==v for k,v in r['when'].items())),'unknown')

def test_all_answer_combinations_keep_unknown_unknown(f):
 data=build(analyze(f,'pungun','money',{'choice':'pay'}))
 for a,b,c in product(['yes','no','unknown',None],repeat=3):
  expected='clarify' if a=='no' else 'conditions' if a=='yes' and b=='no' else 'try' if a==b=='yes' and c=='no' else 'review' if a==b==c=='yes' else 'unknown'
  assert outcome(data,dict(criteria=a,capacity=b,result=c))==expected

@pytest.mark.parametrize('concern,topic,key',[
 ('money',{},'money'),('money',{'choice':'pay'},'salary'),('money',{'choice3':'keep'},'saving'),
 ('money',{'choice':'invest'},'invest'),('money',{'choice':'estate'},'real_estate'),
 ('work',{},'work'),('work',{'choice':'exam'},'exam'),('love',{},'love'),
 ('people',{},'people'),('dir',{},'dir'),('health',{},'health')])
def test_domain_specific_questions_and_grounding(f,concern,topic,key):
 p=analyze(f,'pungun',concern,topic);data=build(p)
 assert [q['text'] for q in data['questions'][:2]]==list(QUESTIONS[key])
 assert all(e['evidence_id'] in p.facts for e in data['evidence'])
 assert set(data['outcomes'])=={'clarify','conditions','try','review','unknown'}
 assert all(all(o[k] for k in ('title','action','cost','switch','say')) for o in data['outcomes'].values())
 assert SAFE_FALLBACK not in json.dumps(data,ensure_ascii=False)

def test_only_entitled_chapter_has_structured_paid_answers(f):
 for tier in ('free','one','all'):
  rep=build_report(f,'workbench','pungun',tier,'money',extras={'topic':{'choice':'pay'}})
  parsed=ReportResponse(**rep).model_dump()
  assert bool(parsed['decision_workbench'])==(tier!='free')
  assert all('decision_workbench' not in row and 'outcomes' not in row for row in rep['locked'])

@pytest.mark.parametrize('topic',[{'choice5':'pause'},{'choice4':'overloaded'}])
def test_rest_does_not_add_tasks(f,topic):
 assert build(analyze(f,'pungun','money',topic)) is None

def test_withdrawn_interpretation_has_no_workbench(f):
 assert build(analyze(f,'pungun','money',{},revised=True)) is None

def test_identity_changes_with_real_context_and_chart(f):
 a=build(analyze(f,'pungun','work',{}));b=build(analyze(f,'pungun','work',{'choice':'exam'}))
 other=build_features(build_chart(1978,7,31,None,None,'F',False),as_of=date(2026,10,12))
 c=build(analyze(other,'pungun','work',{}))
 assert a['id']!=b['id']!=c['id'] and a['interpretation']!=c['interpretation']
