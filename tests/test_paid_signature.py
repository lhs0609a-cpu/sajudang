from copy import deepcopy
from datetime import date
from itertools import permutations
import json
import pytest
from engine.calendar import build_chart
from engine.features import build_features
from engine.rule_reading import analyze,GROUPS
from engine.personal_portrait import select as portrait
from engine.paid_signature import build,render,PATTERNS,SALARY
from engine.salary_context import applies as salary
from engine.paid_pair_decisions import select as application
from engine.report import build_report
from engine.guard import check,SAFE_FALLBACK

@pytest.fixture(scope='module')
def charts():
 rows={}
 for year in range(1970,2000):
  for month in (1,4,7,10):
   f=build_features(build_chart(year,month,14,None,None,'F',False),as_of=date(2026,10,12))
   q=portrait(analyze(f,'pungun','love'))
   if q.secondary:rows.setdefault((q.primary,q.secondary),f)
 assert len(rows)==20
 return rows

def test_every_ordered_pair_has_its_own_mechanism():
 assert set(PATTERNS)==set(permutations(GROUPS,2))
 for index in range(4):assert len({row[index] for row in PATTERNS.values()})==20
 for pair in PATTERNS:assert PATTERNS[pair]!=PATTERNS[pair[::-1]]
 assert set(SALARY)==set(PATTERNS) and len(set(SALARY.values()))==20

@pytest.mark.parametrize('concern,topic',[
 ('money',{}),('money',{'choice':'pay'}),('money',{'choice3':'keep'}),
 ('money',{'choice':'invest'}),('money',{'choice':'estate'}),
 ('work',{}),('work',{'choice':'exam'}),('love',{}),('people',{}),('dir',{}),('health',{})])
def test_real_charts_produce_different_paid_mechanisms_and_exact_context(charts,concern,topic):
 seen=set()
 for pair,f in charts.items():
  p=analyze(f,'pungun',concern,topic);item=build(p);app=application(p)
  assert tuple(item['pair'])==pair
  assert item['application']==(SALARY[pair] if salary(p) else app['decision']) and item['alternative']==app['check']
  assert set(item['evidence_ids'])<=p.facts.keys()
  assert check(json.dumps(item,ensure_ascii=False))[0]
  assert '시주' not in render(p)
  free=build_report(f,'signature-qa','pungun','free',concern,extras={'topic':topic})
  paid=build_report(f,'signature-qa','pungun','one',concern,extras={'topic':topic})
  assert free['decision_workbench'] is None
  assert all('data-paid-signature' not in c['html'] for c in free['cuts'])
  from engine.self_knowledge import build as self_reading
  assert self_reading(p)['story']['a']['loop'] in str(free)
  assert free['free_workbench'] is None
  assert SAFE_FALLBACK not in str(free['cuts'])
  assert paid['decision_workbench']['signature']==item
  assert 'data-paid-signature' in str(paid['cuts']) and SAFE_FALLBACK not in str(paid['cuts'])
  seen.add(item['loop'])
 assert len(seen)==20

def test_questionnaire_does_not_manufacture_the_signature(charts):
 f=next(iter(charts.values()))
 a=build(analyze(f,'pungun','work',{'choice4':'ready'}))
 b=build(analyze(f,'pungun','love',{'choice4':'unclear'}))
 for key in ('pair','title','gift','loop','turn'):assert a[key]==b[key]
 assert a['application']!=b['application']

def test_one_observed_role_never_fabricates_a_pair(charts):
 p=deepcopy(analyze(next(iter(charts.values())),'pungun','love'))
 for g in GROUPS:p.facts['role.'+g]['value'].update(mode='absent',season=False,stems=[],roots=[],main_roots=[])
 p.facts['role.인성']['value'].update(mode='hidden_only',season=True,roots=['월주'],main_roots=['월주'])
 assert build(p) is None and render(p)==''

def test_rest_and_rejection_are_not_another_task(charts):
 f=next(iter(charts.values()))
 for p in (analyze(f,'pungun','love',{'choice5':'pause'}),analyze(f,'pungun','love',{'choice4':'overloaded'}),analyze(f,'pungun','love',revised=True)):
  assert build(p) is None and render(p)==''

def test_real_placement_is_reflected_in_application(charts):
 p=analyze(next(iter(charts.values())),'pungun','love');q=portrait(p)
 results=[]
 for mode in ('hidden_only','expressed_only','expressed_rooted'):
  changed=deepcopy(p);changed.facts['role.'+q.secondary]['value']['mode']=mode
  results.append(build(changed)['placement'])
 assert len(set(results))==3
