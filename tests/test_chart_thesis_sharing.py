from datetime import date
from copy import deepcopy
import json
import pytest
from engine.calendar import build_chart
from engine.features import build_features
from engine.rule_reading import analyze
from engine.report import build_report
from engine.paid_chart_thesis import select,render
from engine.share_card import preview,payload
from engine.guard import SAFE_FALLBACK

def test_sharing_metrics_require_order_and_deduplicate():
 from analytics import sharing_funnel
 rows=[('a','referral_reading'),('a','share_land'),('a','share_land'),
       ('a','referral_start'),('a','referral_start'),('a','referral_reading'),
       ('a','share_created'),('b','share_created'),('b','share_land'),
       ('c','share_native_complete'),('c','share_cancel')]
 result=sharing_funnel([(i,{'sid':sid,'name':name}) for i,(sid,name) in enumerate(rows)])
 assert result['recipients']==2 and result['started']==result['read']==result['reshared']==1
 assert result['creators']==2 and result['reading_rate']==50
 assert result['share_sheet_completions']==1
 assert sharing_funnel([])['reading_rate'] is None

@pytest.fixture(scope='module')
def f():return build_features(build_chart(1993,11,25,None,None,'F',False),as_of=date(2026,10,12))

def test_paid_synthesis_grounded_and_not_in_free(f):
 p=analyze(f,'pungun','money',{'choice':'pay'});item=select(p)
 assert set(item['evidence_ids'])<=p.facts.keys()
 assert item['key']=='inner_result' and '윗줄에도 있어' in item['insight']
 assert '태어난 달의 중심' in item['priority']
 free=build_report(f,'thesis','pungun','free','money',extras={'topic':{'choice':'pay'}})
 paid=build_report(f,'thesis','pungun','one','money',extras={'topic':{'choice':'pay'}})
 assert 'paid-chart-thesis' not in str(free['cuts'])
 assert 'paid-chart-thesis' in str(paid['cuts']) and SAFE_FALLBACK not in str(paid)

def test_changed_natal_condition_changes_claim_and_alternative(f):
 p=analyze(f,'pungun','money',{'choice':'pay'});q=deepcopy(p)
 q.role['mode']='expressed_only';q.role['roots']=[]
 assert select(p)['key']!=select(q)['key']
 assert select(p)['test']!=select(q)['test']
 assert select(p)['alternative']!=select(q)['alternative']

def test_rest_has_no_assignment(f):
 assert render(analyze(f,'pungun','money',{'choice5':'pause'}))==''

@pytest.mark.parametrize('card_id',['outer_inner','motive','boundary'])
def test_public_card_is_selected_preview_without_private_or_paid_data(f,card_id):
 options=preview(f);chosen=next(c for c in options['cards'] if c['id']==card_id)
 card=payload(f,'pungun',card_id)
 assert card['headline']==chosen['headline'] and card['three_lines']==[chosen['detail']]
 assert set(card)=={'reveal','reading_version','card_version','headline','three_lines','card_label','name','from_name','caveats','prompt'}
 assert card['name'] is None and card['from_name'] is None
 assert SAFE_FALLBACK not in json.dumps(card,ensure_ascii=False)

def test_invalid_selection_rejected(f):
 with pytest.raises(ValueError):payload(f,'pungun','injected text')

def test_server_persists_only_previewed_sentence(f,monkeypatch):
 from routers import share
 saved={}
 monkeypatch.setattr(share,'_features_and_chart',lambda _:f)
 monkeypatch.setattr(share.store,'set_json',lambda key,value,ttl:saved.update({key:value}))
 req=share.ShareRequest(chart_id='private-chart',concern='love',name='PRIVATE',from_name='PRIVATE',topic={'choice':'reunion'},reveal='sentence',card_id='motive')
 response=share.post_share(req);data=saved['share:'+response['token']]
 assert 'PRIVATE' not in str(data) and 'reunion' not in str(data)
 assert data['headline']==preview(f)['cards'][1]['headline']
 assert response['path'].startswith('/s/')

@pytest.mark.parametrize('birth',[(1978,7,31),(1984,4,5),(2001,2,17)])
def test_share_options_change_with_natal_evidence(f,birth):
 other=build_features(build_chart(*birth,None,None,'F',False),as_of=date(2026,10,12))
 assert preview(f)['cards']!=preview(other)['cards']
