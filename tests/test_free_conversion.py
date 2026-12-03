from datetime import timedelta
import free_conversion as c
import analytics

def sid(arm):return next('browser-'+str(i).zfill(16) for i in range(100) if c.variant('browser-'+str(i).zfill(16))==arm)
def ev(s,name='free_reading_exposed',days=1,**extra):
 return dict(sid=s,name=name,screen='d0',n=2,at=(c.START+timedelta(days=days)).isoformat(),**extra)
def order(s,days=2,**extra):
 return dict(analytics_sid=s,paid_at=(c.START+timedelta(days=days)).isoformat(),status='paid',amount=9900,tier='one',lens_id='pungun',**extra)

def test_cleaner_overwrites_assignment_and_drops_personal_fields():
 s=sid(1);row=analytics._clean(dict(ev(s),stage=0,birth='1990',chart_id='private'))
 assert row['stage']==1 and 'birth' not in row and 'chart_id' not in row
 assert analytics._clean(dict(ev(s),screen='a1')) is None
 assert analytics._clean(dict(ev(s),n=1)) is None
 assert analytics._clean(ev(s,'free_specificity',yes=4)) is None
 assert analytics._clean(ev(s,'free_purchase_intent',yes=3)) is None

def test_first_exposure_dedup_and_maturation():
 s=sid(0);events=[ev(s),ev(s,days=3)]
 early=c.summary(events,[order(s)],c.START+timedelta(days=4))['groups'][0]
 assert early['exposed']==1 and early['mature']==0 and early['buyers']==0 and early['conversion'] is None
 ready=c.summary(events,[order(s)],c.START+timedelta(days=9))['groups'][0]
 assert ready['mature']==1 and ready['buyers']==1

def test_client_success_cannot_become_a_purchase():
 s=sid(1)
 r=c.summary([ev(s),ev(s,'pay_done',days=2)],[],c.START+timedelta(days=10))
 assert r['groups'][1]['buyers']==0

def test_order_attribution_window_product_and_renewals():
 s=sid(0)
 bad=[order(s,days=0),order(s,days=9),order(s,renewal=True),order(s,product_id='other')]
 other=order(s);other['lens_id']='wolha';bad.append(other)
 pending=order(s);pending['status']='pending';bad.append(pending)
 r=c.summary([ev(s)],bad,c.START+timedelta(days=10))['groups'][0]
 assert r['buyers']==0
 all_order=order(s);all_order.update(tier='all',lens_id='wolha')
 assert c.summary([ev(s)],[all_order],c.START+timedelta(days=10))['groups'][0]['buyers']==1

def test_refund_keeps_purchase_but_reduces_net():
 s=sid(0);o=order(s);o['status']='refunded'
 r=c.summary([ev(s)],[o],c.START+timedelta(days=10))['groups'][0]
 assert r['buyers']==1 and r['refund_buyers']==1 and r['net']==0 and r['refunds']==9900

def test_qa_and_out_of_recruitment_are_excluded():
 a,b=sid(0),sid(1)
 r=c.summary([ev(a),ev(a,'visit_context',yes=1),ev(b,days=29)],[order(a)],c.START+timedelta(days=40))
 assert all(g['exposed']==0 for g in r['groups'])

def test_feedback_uses_first_answer_and_chronological_events():
 s=sid(1)
 events=[ev(s),ev(s,'free_specificity',days=0,yes=3),ev(s,'free_specificity',days=2,yes=0),ev(s,'free_specificity',days=3,yes=3),ev(s,'free_offer_click',days=2)]
 g=c.summary(events,[],c.START+timedelta(days=10))['groups'][1]
 assert g['feedback']['free_specificity']==[1,0,0,0]
 assert g['steps']['free_offer_click']==1

def test_no_winner_before_horizon_or_without_sample(monkeypatch):
 a,b=sid(0),sid(1);events=[ev(a),ev(b)]
 assert c.summary(events,[],c.START+timedelta(days=10))['decision']=='collecting'
 assert c.summary(events,[],c.START+timedelta(days=36))['decision']=='not_evaluable'
 monkeypatch.setattr(c,'TARGET',1)
 assert c.summary(events,[],c.START+timedelta(days=36))['decision']=='not_evaluable'
 monkeypatch.setattr(c,'STOPPED_REASON',None)
 result=c.summary(events,[],c.START+timedelta(days=36))
 assert result['decision']=='ready_for_review' and result['winner'] is None
 assert c.summary(events,[],c.START+timedelta(days=36),scan_capped=True)['decision']=='not_evaluable'

def test_summary_contains_no_browser_or_order_identity():
 import json
 s=sid(1);data=json.dumps(c.summary([ev(s)],[order(s)],c.START+timedelta(days=10)))
 assert s not in data and 'analytics_sid' not in data
