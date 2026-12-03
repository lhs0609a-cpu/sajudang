from html import unescape
import pytest
from test_paid_signature import charts
from engine.rule_reading import analyze,RuleContext
from engine.self_knowledge import build
from engine.self_decision_cases import build as cases,CASES
from engine.self_recognition import VERSION
from engine.self_knowledge_narrative import answer
from engine.report import build_report
from engine.first_reading_teaser import segment
from engine.guard import scan

@pytest.mark.parametrize('key,concern,topic',[
 ('money','money',{'choice':'pay'}),('biz','money',{'choice':'biz'}),
 ('saving','money',{'choice3':'keep'}),('invest','money',{'choice':'invest'}),
 ('work','work',{}),('exam','work',{'choice':'exam'}),('love','love',{}),
 ('people','people',{}),('dir','dir',{}),('health','health',{}),('real_estate','real_estate',{})])
def test_promised_choices_scripts_and_stop_signals_are_delivered(charts,key,concern,topic):
 f=next(iter(charts.values()));p=analyze(f,'pungun',concern,topic);item=build(p)
 raw=dict(id=item['id'],answer='yes',choice='b',recognition=dict(version=VERSION,reason='b',outcome='persists'))
 p.packet['self_response']=raw
 case=cases(p,item,answer(p,item))
 assert case['scene']==CASES[key][0]
 extra={'topic':topic,'self_knowledge':raw}
 free=build_report(f,'case','pungun','free',concern,extras=extra)
 full=build_report(f,'case','pungun','all',concern,extras=extra)
 body=unescape(next(c['html'] for c in full['cuts'] if c['id']=='concern_pattern'))
 cut=next(c for c in free['locked'] if c['id']=='concern_pattern')
 assert all(point in body for point in free['free_journey']['paid']['answer_points'])
 assert CASES[key][5] in body and CASES[key][10] in body
 assert '선택 A' in body and '선택 B' in body
 assert unescape(cut['teaser']) in body
 assert CASES[key][5] not in str(free)
 assert not scan(full) and not scan(free)

def test_same_case_changes_decision_focus_with_experience(charts):
 p=analyze(next(iter(charts.values())),'pungun','work',{'choice':'exam'});item=build(p)
 results=[]
 for outcome in ('eases','persists'):
  raw=dict(choice='a',recognition=dict(version=VERSION,reason='a',outcome=outcome))
  results.append(cases(p,item,raw)['panels'][0][1][1])
 assert results[0]!=results[1]

def test_first_reading_keeps_explanation_free_but_focuses_initial_view(charts):
 f=next(iter(charts.values()));ctx=RuleContext(f,'pungun','money')
 for stage in ('portrait','0','2'):
  html=segment(ctx,stage)['html']
  assert 'first-reading-depth' in html and 'teaser-mask' not in html
  assert '· 무료' in html
