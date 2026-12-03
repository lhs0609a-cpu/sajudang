from datetime import date
import json
import pytest
from engine.calendar import build_chart
from engine.features import build_features
from engine.rule_reading import analyze
from engine.paid_natal_depth import build, placement
from engine.constants import TEN_GOD_GROUP
from engine.guard import check
from engine.report import build_report

CASES=[('money',{},'money'),('money',{'choice':'pay'},'salary'),
 ('money',{'choice3':'keep'},'saving'),('money',{'choice':'invest'},'invest'),
 ('money',{'choice':'estate'},'real_estate'),('work',{},'work'),
 ('work',{'choice':'exam'},'exam'),('love',{},'love'),('people',{},'people'),
 ('dir',{},'dir'),('health',{},'health')]

def features(birth=(1993,11,25),hour=None,year=2026):
 return build_features(build_chart(*birth,hour,0 if hour is not None else None,'F',hour is not None),as_of=date(year,10,12))

@pytest.mark.parametrize('birth',[(1993,11,25),(1978,7,31),(1984,4,5)])
@pytest.mark.parametrize('hour',[None,14])
@pytest.mark.parametrize('concern,topic,key',CASES)
def test_all_domains_trace_every_claim_and_respect_unknown_hour(birth,hour,concern,topic,key):
 p=analyze(features(birth,hour),'pungun',concern,topic);d=build(p)
 assert d['domain']==key
 assert check(json.dumps(d,ensure_ascii=False))[0]
 assert set(d['evidence_ids'])<=p.facts.keys()
 for section in d['sections']:assert set(section['evidence_ids'])<=p.facts.keys()
 for row in d['placements']:
  assert row['text']==placement(p,row['group'])
  if hour is None:assert '시주' not in row['text']
  # Every actual matching stem/hidden component must appear; no inferred letter.
  for ident,fact in p.facts.items():
   if ident.endswith('.stem_role'):
    v=fact['value']
    if TEN_GOD_GROUP[v['ten_god']]==row['group']:assert f'{v["stem"]}({v["ten_god"]})' in row['text']
   if ident.endswith('.hidden'):
    for v in fact['value']:
     if TEN_GOD_GROUP[v['ten_god']]==row['group']:assert f'{v["stem"]}({v["ten_god"]})' in row['text']

def test_current_year_changes_timing_not_natal_interpretation():
 a=build(analyze(features(year=2026),'pungun','money',{'choice':'pay'}))
 b=build(analyze(features(year=2027),'pungun','money',{'choice':'pay'}))
 assert a['placements']==b['placements'] and a['title']==b['title']
 assert a['sections'][:2]==b['sections'][:2]
 assert '2026년' in a['sections'][2]['text'] and '2027년' in b['sections'][2]['text']
 assert a['sections'][2]!=b['sections'][2]

def test_disclosure_changes_context_without_inventing_natal_evidence():
 f=features()
 a=build(analyze(f,'pungun','money',{'choice':'pay','choice4':'ready'}))
 b=build(analyze(f,'pungun','money',{'choice':'pay','choice4':'unclear'}))
 assert a==b
 c=build(analyze(f,'pungun','money',{'choice':'invest'}))
 assert a['meaning']!=c['meaning'] and a['check']!=c['check']

def test_paid_reading_reaches_structured_ui_and_body_but_not_free():
 f=features()
 for tier in ('free','one','all'):
  rep=build_report(f,'synthetic','pungun',tier,'money',extras={'topic':{'choice':'pay'}})
  if tier=='free':
   assert rep['decision_workbench'] is None
   assert 'data-depth=' not in str(rep['cuts'])
  else:
   reading=rep['decision_workbench']['reading']
   assert reading['domain']=='salary'
   assert 'data-depth=' in str(rep['cuts'])
  assert 'reader_html' not in str(rep['locked'])

@pytest.mark.parametrize('topic',[{'choice5':'pause'},{'choice4':'overloaded'}])
def test_rest_does_not_receive_extra_reading_assignments(topic):
 assert build(analyze(features(),'pungun','money',topic)) is None

def test_real_charts_exercise_all_modes_and_position_comparisons():
 seen=set();positions=set();periods=set()
 for month in range(1,13):
  p=analyze(features((1993,month,25)),'pungun','money')
  for concern,topic,_ in CASES:
   q=analyze(features((1993,month,25)),'pungun',concern,topic)
   d=build(q);seen.add(q.role['mode']);positions.add(d['sections'][1]['title'])
   if q.role['mode']=='absent':assert '모두 지장간' not in d['link']
   if q.facts['role.'+q.source]['value']['mode']=='absent':assert '힘이 충분한데' in d['link']
  ag=p.facts['period.annual']['value']['group'];periods.add(p.facts['role.'+ag]['value']['mode']=='absent')
 assert seen=={'absent','hidden_only','expressed_only','expressed_rooted'}
 assert len(positions)==2 and periods=={True,False}
