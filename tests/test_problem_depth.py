import json
from html import unescape
import pytest
from test_paid_signature import charts
from engine.rule_reading import analyze
from engine.self_knowledge import build
from engine.self_current_problem import free,paid,clean,render_free,render_paid
from engine.self_problem_depth import constraint_step
from engine.guard import scan

def context(f,reason='b',**details):
 p=analyze(f,'pungun','money',{'choice3':'keep'});item=build(p)
 p.packet['self_response']=dict(id=item['id'],answer='unsure',problem=dict(version='problem-v1',topic='saving',situation='support',reason=reason,**details))
 return p,item

def test_different_natal_roles_change_comparison_not_only_evidence(charts):
 readings=[free(*context(f)) for f in charts.values()]
 assert len({r['depth']['check'] for r in readings})==5
 assert len({r['depth']['comparison'] for r in readings})==20
 assert len({r['insight'] for r in readings})==1 # explicit reason remains authoritative
 for r in readings:
  assert r['depth']['scene'] and r['depth']['boundary']

@pytest.mark.parametrize('constraint',['resource','facts','others','unknown'])
def test_real_constraint_changes_action_and_actual_paid_preview(charts,constraint):
 p,item=context(next(iter(charts.values())),constraint=constraint,detail_reason='b')
 f=free(p,item);plan=paid(p,item)
 assert f['constraint']['id']==constraint
 assert constraint_step('saving',constraint) in unescape(render_paid(p,item))
 assert plan['preview'] in unescape(render_paid(p,item))
 assert f['constraint']['action'] in unescape(render_free(p,item))
 assert constraint_step('saving',constraint) not in json.dumps(item['problem'],ensure_ascii=False)
 assert not scan(render_free(p,item)) and not scan(render_paid(p,item))

def test_reason_change_invalidates_old_constraint_and_rejected_perspective(charts):
 p,item=context(next(iter(charts.values())),reason='a',constraint='resource',resonance='different',detail_reason='b')
 assert clean(p,item)['constraint'] is None and clean(p,item)['resonance'] is None
 assert free(p,item)['constraint'] is None

def test_rejected_natal_perspective_does_not_return(charts):
 p,item=context(next(iter(charts.values())),resonance='different',detail_reason='b')
 f=free(p,item)
 assert '제외' in f['depth']['perspective']
 assert '계산에서는' not in render_free(p,item)
 assert '다른 숨은 성향을 대신 붙이지 않습니다' in unescape(render_free(p,item))
 assert '사주 관점이 경험과 맞는다면' not in f['action']

def test_selected_reason_changes_question_and_chart_positions_change_action(charts):
 f=next(iter(charts.values()))
 assert free(*context(f,'a'))['question']!=free(*context(f,'b'))['question']
 readings=[free(*context(f)) for f in charts.values()]
 assert len({r['action'] for r in readings})>1
 assert all('사주 관점이 경험과 맞는다면' in r['action'] for r in readings)

def test_checkout_preview_uses_selected_context_without_exposing_paid_steps(charts):
 from engine.peek import build_peek
 from engine.report import build_report
 f=next(iter(charts.values()));results=[]
 for constraint in ('resource','others'):
  p,item=context(f,constraint=constraint,detail_reason='b')
  extras={'topic':{'choice3':'keep'},'self_knowledge':p.packet['self_response']}
  rows=build_peek(f,'depth-checkout','pungun'.split(),'money',extras=extras)
  full=build_report(f,'depth-checkout','pungun','one','money',extras=extras)
  body=unescape(' '.join(c['html'] for c in full['cuts']))
  assert constraint_step('saving',constraint) in body
  assert free(p,item)['constraint']['action'] in body
  serialized=json.dumps(rows,ensure_ascii=False)
  assert constraint_step('saving',constraint) not in serialized
  assert rows
  results.append(serialized)
 assert results[0]!=results[1]
