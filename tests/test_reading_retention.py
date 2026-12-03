from datetime import datetime,timedelta,timezone
import pytest
from reading_retention import summary,VERSION
from test_analytics import an

NOW=datetime(2026,10,16,tzinfo=timezone.utc)
def ev(sid,name,days,screen='d0',stage=0,yes=None,n=VERSION,ms=None):
 return dict(sid=sid*20,name=name,at=(NOW-timedelta(days=days)).isoformat(),screen=screen,stage=stage,yes=yes,n=n,ms=ms)
def test_arrival_cohorts_do_not_require_optional_answers_or_first_exposure():
 rows=[ev('a','reading_open',10,'a7',0,0),ev('a','reading_open',9,stage=0,yes=1),
       ev('a','reading_value',9,stage=2),ev('a','reading_choice',8,stage=2,yes=1),
       ev('b','reading_open',10,'a7',2,0),ev('c','reading_open',1,'a7',0,0),
       ev('d','reading_open',10,stage=0,yes=0),ev('d','reading_value',9,stage=3)]
 result=summary(rows,NOW);first,free,_=result['transitions']
 assert (first['mature'],first['mature_reached'],first['pending'],first['nonarrival_percent'])==(2,1,1,50)
 assert (free['mature'],free['mature_reached'])==(2,2)
 assert result['reading_complete_measured'] is False
 assert result['choices']==[dict(stage=2,unknown=1,browsers=1)]

def test_order_window_qa_and_release_are_respected():
 rows=[ev('a','reading_open',10,'a7',0,0),ev('a','reading_open',11,stage=0,yes=0),
       ev('a','reading_open',2,stage=0,yes=1), # eight days after first: outside window
       ev('b','reading_open',10,'a7',0,0),ev('b','visit_context',9,yes=1),
       ev('c','reading_open',10,'a7',0,0,n=VERSION-1)]
 result=summary(rows,NOW)
 assert result['transitions'][0]['mature']==1
 assert result['transitions'][0]['mature_reached']==0
 assert result['qa_excluded']==1

def test_optional_feedback_deduplicates_and_satisfaction_is_not_exit():
 rows=[ev('a','reading_open',10,stage=0,yes=0),ev('a','reading_feedback',9,stage=2,yes=0),
       ev('a','reading_feedback',8,stage=2,yes=1),ev('b','reading_feedback',9,stage=1,yes=0),
       ev('a','reading_request',9,stage=1,ms=200),ev('a','reading_request',8,stage=2,ms=1000)]
 result=summary(rows,NOW)
 assert result['feedback']['2']==dict(respondents=1,counts=[1,0,0])
 assert result['feedback']['1']['respondents']==0
 assert result['requests']['p95_ms']==200 and result['requests']['failed']==1

@pytest.mark.parametrize('name,stage,yes,screen,ms',[
 ('reading_choice',99,0,'d0',None),('reading_feedback',1,9,'d0',None),
 ('reading_value',9,None,'a7',None),('reading_open',0,None,'d0',None),
 ('reading_request',1,None,'d0',-1),('reading_request',1,None,'d0',999999),
 ('reading_price',1,None,'d0',None)])
def test_invalid_retention_events_are_dropped(an,name,stage,yes,screen,ms):
 assert an.record([ev('a',name,1,screen,stage,yes,ms=ms)])==0

def test_event_payload_never_contains_reading_content(an):
 raw=ev('a','reading_choice',1,stage=2,yes=0)
 raw.update(chart_id='private-chart',reason='private-reason',birth='private-birth',note='private-note')
 assert an.record([raw])==1
 stored=an.EVENT_LOG_PATH.read_text(encoding='utf-8')
 assert 'private' not in stored

def test_missing_latency_is_invalid():
 from reading_retention import valid
 assert not valid(ev('a','reading_request',1,stage=1,ms=None))

def test_source_and_commerce_are_ordered_and_windowed():
 rows=[ev('a','entry_context',11,stage=2),ev('a','reading_open',10,'a7',0,0),
       ev('a','reading_price',9,'d1',1),ev('a','pay_start',10),
       ev('a','payment_approved',8),ev('a','checkout_blocked',1),
       ev('b','reading_price',1,'d1',1),ev('b','payment_approved',0)]
 result=summary(rows,NOW)
 source=next(g for g in result['groups'] if g['dimension']=='source')
 assert source['value']==2 and source['mature']==1
 assert result['commerce']==dict(mature_price_viewers=1,pay_start=0,checkout_blocked=0,payment_approved=1,scope='sitewide_after_price_not_product_attribution')

def test_versioned_readers_join_only_approved_relevant_orders():
 rows=[ev('a','reading_open',10,stage=0,yes=0),ev('b','reading_open',10,stage=0,yes=0),
       ev('c','reading_open',1,stage=0,yes=0),ev('d','reading_open',10,stage=0,yes=0,n=VERSION-1)]
 def order(id,sid='a',**kw):
  return dict(order_id=id,analytics_sid=sid*20,paid_at=(NOW-timedelta(days=8)).isoformat(),
              **dict(dict(tier='one',lens_id='pungun',status='paid',amount=19900),**kw))
 paid=order('valid')
 orders=[paid,paid,order('other',lens_id='other'),order('pending',status='pending'),
  order('renew',renewal=True),order('sku',product_id='addon'),order('immature','c'),order('old','d'),
  order('refund','b',status='refunded'),{**order('late'),'paid_at':NOW.isoformat()}]
 result=summary(rows,NOW,orders=orders)['attributed_commerce']
 assert result['mature_free_readers']==2 and result['pending']==1
 assert result['buyers']==2 and result['conversion']==1
 assert result['gross']==39800 and result['refunds']==19900 and result['net']==19900

def test_readonly_comparison_and_end_exposure_are_separate_signals(an):
 assert an.record([ev('a','reading_choice',1,stage=6,yes=0),ev('a','reading_value',1,stage=5),
                   ev('a','reading_value',1,stage=6),ev('a','reading_value',1,'a7',6)])==4

def test_new_markers_and_entry_events_are_accepted_but_old_version_is_not(an):
 assert an.record([ev('a','reading_entry',1,'a5'),ev('a','reading_value',1,'a7',2),ev('a','reading_value',1,'a7',3),ev('a','reading_price',1,'d1',2)])==4
 assert an.record([ev('a','reading_value',1,'a7',2,n=VERSION-1)])==0

def test_detailed_arrivals_order_events_and_exclude_qa():
 rows=[ev('a','reading_entry',10,'a1'),ev('a','reading_entry',9,'a5'),
       ev('a','reading_value',9,stage=6),ev('a','reading_value',8,stage=4),
       ev('a','reading_price',8,'d0',0),ev('a','reading_price',8,'d1',1),ev('a','reading_price',7,'d1',2),
       ev('a','pay_fail',7,'d1',1),ev('b','reading_entry',10,'a1'),ev('b','reading_entry',11,'a5'),
       ev('q','reading_entry',10,'a1'),ev('q','visit_context',10,yes=1)]
 result=summary(rows,NOW);steps={r['key']:r for r in result['journey_transitions']}
 assert steps['a1_to_a5']['mature']==2 and steps['a1_to_a5']['mature_reached']==1
 assert steps['free_end_to_offer']['mature_reached']==1
 assert steps['offer_to_price_click']['mature_reached']==1
 assert steps['price_to_terms']['mature_reached']==1
 assert result['checkout_diagnostics']['pay_fail:1']==1
