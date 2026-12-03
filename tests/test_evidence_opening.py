from copy import deepcopy
from hashlib import sha256
from html import unescape
from test_paid_signature import charts
from engine.rule_reading import analyze,RuleContext
from engine.self_knowledge import build
from engine.self_first_reading import render
from engine.personal_portrait import select
from engine.portrait_month_library import READINGS,select as month
from engine.self_opening import build as opening
from engine.free_portrait_reading import render as free
from engine.self_current_problem import clean
from engine.guard import scan
from test_complete_first_reading import visible

def test_selected_scene_action_and_basis_share_actual_month_evidence(charts):
 for f in charts.values():
  p=analyze(f,'pungun','work',{});item=build(p);m=month(p);o=item['opening']
  assert o['headline']==m['reading'].headline
  assert o['scene']==m['reading'].scene and o['action']==m['reading'].action
  assert o['evidence_ids']==m['evidence_ids']
  assert all(i in p.facts for i in o['evidence_ids'])
  texts=[visible(render(p,s)['html']) for s in ('portrait','0','2')]
  assert o['scene'] in texts[0] and o['action'] in texts[2]
  assert item['inner'] not in texts[0] # retired pair motive must not be glued onto new headline
  assert o['scene'] in visible(free(p))
  assert all(not scan(s) for s in texts)

def test_all_authored_month_cells_are_covered_without_using_user_answers(charts):
 p=analyze(next(iter(charts.values())),'pungun','work',{});q=select(p)
 outputs=set()
 for (outer,inner),reading in READINGS.items():
  changed=deepcopy(p)
  changed.facts['natal.월주.stem_role']['value']['ten_god']=outer
  hidden=changed.facts['natal.월주.hidden']['value']
  max(hidden,key=lambda x:x['weight'])['ten_god']=inner
  result=opening(changed,q,{})
  assert result['headline']==reading.headline and result['scene']==reading.scene
  assert outer in result['basis'] and inner in result['basis']
  assert not scan(result)
  outputs.add(result['headline'])
 assert len(outputs)==100

def test_missing_month_or_secondary_does_not_fabricate_detail(charts):
 from dataclasses import replace
 p=analyze(next(iter(charts.values())),'pungun','work',{});q=select(p)
 assert opening(p,replace(q,secondary=None),{}) is None
 del p.facts['natal.월주.hidden']
 assert opening(p,q,{}) is None

def test_old_fit_identity_cannot_confirm_the_new_opening(charts):
 p=analyze(next(iter(charts.values())),'pungun','work',{});item=build(p)
 old=sha256(('self-v1|'+item['basis']+'|'+item['headline']).encode()).hexdigest()[:20]
 assert old!=item['id']
 p.packet['self_response']={'id':old,'answer':'yes','problem':{'version':'problem-v1','topic':'work','situation':'load','reason':'b'}}
 assert clean(p,item) is None

def test_rejected_opening_does_not_return_in_free_export(charts):
 p=analyze(next(iter(charts.values())),'pungun','work',{});item=build(p)
 p.packet['self_response']={'id':item['id'],'answer':'no'}
 text=visible(free(p))
 assert '제외' in text
 assert item['opening']['scene'] not in text and item['inner'] not in text
