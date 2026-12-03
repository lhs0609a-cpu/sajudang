from html import unescape
import json
import re
from test_paid_signature import charts
from test_current_problem import TOPICS
from engine.rule_reading import analyze
from engine.self_knowledge import build
from engine.self_current_problem import CASES,free,paid,render_free,render_paid
from engine.self_problem_editorial import REASONS
from engine.self_problem_depth import constraint_step
from engine.report import build_report
from engine.guard import scan

def test_every_reason_and_constraint_has_a_real_continuation(charts):
 f=next(iter(charts.values()));scenes=set();titles=set();offers=set();count=0
 assert set(REASONS)=={(topic,case) for topic,cases in CASES.items() for case in cases}
 for topic,cases in CASES.items():
  concern,choice=TOPICS[topic]
  for situation,c in cases.items():
   for reason in ('a','b'):
    for constraint in (None,'resource','facts','others','unknown'):
     p=analyze(f,'pungun',concern,choice);item=build(p)
     p.packet['self_response']=dict(id=item['id'],problem=dict(version='problem-v1',topic=topic,situation=situation,reason=reason,detail_reason=reason,constraint=constraint))
     result=free(p,item);plan=paid(p,item)
     public=unescape(render_free(p,item));full=unescape(render_paid(p,item))
     assert result['depth']['scene'] in public
     assert all(title in full for title in plan['points'])
     assert plan['preview'] in full
     assert c['reasons'][0 if reason=='a' else 1]['step'] in full
     assert c['reasons'][1 if reason=='a' else 0]['step'] not in full
     assert not scan(public) and not scan(full)
     if constraint:
      assert constraint_step(topic,constraint) in full
      assert constraint_step(topic,constraint) not in json.dumps(item['problem'],ensure_ascii=False)
      assert public.count(result['constraint']['action'])==1
     else:
      scenes.add(result['depth']['scene']);titles.add(plan['points'][1])
     offers.add(plan['next_reason']);count+=1
 assert count==160 and len(scenes)==32 and len(titles)==32 and len(offers)==160

def test_all_natal_pairs_have_no_known_particle_errors(charts):
 for f in charts.values():
  item=build(analyze(f,'pungun','love',{}))
  public=json.dumps(item['problem'],ensure_ascii=False)
  assert not any(bad in public for bad in ('방식”를','방식”는','방식”가'))

def test_unanswered_current_problem_does_not_get_a_personal_paid_offer(charts):
 f=next(iter(charts.values()))
 report=build_report(f,'specific','pungun','free','work')
 assert report['free_journey']['paid'] is None
 body=unescape(re.sub(r'<[^>]+>','',next(c['html'] for c in report['cuts'] if c['id']=='spine_depth')))
 assert '고른 답은' not in body and '답했습니다' not in body

def test_first_reading_rejection_carries_into_current_problem(charts):
 from test_problem_depth import context
 p,item=context(next(iter(charts.values())))
 p.packet['self_response']['answer']='no'
 result=free(p,item)
 assert '제외' in result['depth']['perspective']
 assert '다른 숨은 성향을 대신 붙이지 않습니다' in result['depth']['comparison']
