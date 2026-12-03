"""Reading-specific cohorts. Exposure/arrival is not comprehension or satisfaction."""
from collections import Counter
from datetime import datetime,timedelta,timezone
VERSION=26101902
EVENTS={'reading_open','reading_value','reading_choice','reading_feedback','reading_request','reading_price','reading_entry'}

def valid(row):
 if row.get('n')!=VERSION:return False
 name,screen,stage,yes=row.get('name'),row.get('screen'),row.get('stage'),row.get('yes')
 if name=='reading_entry':return screen in ('a1','a5','a5b','a3','a4','a4b','a6','a7')
 if name=='reading_open':return screen in ('a7','d0') and stage in (0,1,2) and yes in (0,1)
 if name=='reading_value':return (screen=='a7' and stage in (1,2,3,4,5,6)) or (screen=='d0' and stage in (2,3,4,5,6))
 if name=='reading_choice':return screen=='d0' and stage in (1,2,3,4,5,6) and yes in (0,1)
 if name=='reading_feedback':return screen=='d0' and ((stage==1 and yes in range(4)) or (stage==2 and yes in range(3)))
 if name=='reading_request':return screen in ('a7','d0') and stage in (0,1,2) and (stage==0 or isinstance(row.get('ms'),int) and 0<=row['ms']<=120000)
 if name=='reading_price':return (screen=='d0' and stage==0) or (screen=='d1' and stage in (1,2))
 return False

def summary(rows,now=None,orders=(),scan_capped=False):
 now=now or datetime.now(timezone.utc);cutoff=now-timedelta(days=30)
 qa={r.get('sid') for r in rows if r.get('name')=='visit_context' and r.get('yes')==1}
 events=[];contexts=[];commercial=[]
 for row in rows:
  if not row.get('sid') or row.get('sid') in qa:continue
  try:
   at=datetime.fromisoformat(str(row.get('at','')).replace('Z','+00:00'))
   if at.tzinfo is None:at=at.replace(tzinfo=timezone.utc)
  except (ValueError,TypeError):continue
  if cutoff<=at<=now:
   if row.get('name') in EVENTS and valid(row):events.append((at,row))
   if row.get('name')=='entry_context' and row.get('stage') in (0,1,2,3):contexts.append((at,row))
   if row.get('name') in ('pay_start','checkout_blocked','payment_approved','checkout_stage','checkout_request','pay_cancel','pay_fail'):commercial.append((at,row))
 events.sort(key=lambda pair:pair[0])
 def firsts(predicate):
  result={}
  for at,r in events:
   if predicate(r):result.setdefault(r['sid'],at)
  return result
 first=firsts(lambda r:r['name']=='reading_open' and r['screen']=='a7')
 free=firsts(lambda r:r['name']=='reading_open' and r['screen']=='d0')
 offers=firsts(lambda r:r['name']=='reading_value' and r['stage']==4)
 price=firsts(lambda r:r['name']=='reading_price' and r['stage']==1)
 def transition(key,entries,predicate):
  reached=set();mature={sid for sid,at in entries.items() if now-at>=timedelta(days=7)}
  for at,r in events:
   sid=r['sid']
   if sid in entries and entries[sid]<=at<=entries[sid]+timedelta(days=7) and predicate(r):reached.add(sid)
  n=len(mature);yes=len(mature&reached)
  return dict(key=key,entered=len(entries),mature=n,pending=len(entries)-n,reached_observed=len(reached),mature_reached=yes,nonarrival=n-yes,nonarrival_percent=round(100*(n-yes)/n,2) if n else None)
 transitions=[transition('first_to_free',first,lambda r:r['name']=='reading_open' and r['screen']=='d0'),
  transition('free_to_value',free,lambda r:r['name']=='reading_value' and r['stage'] in (2,3,5)),
  transition('offer_to_price',offers,lambda r:r['name']=='reading_price' and r['stage']==1)]
 # Ordered, versioned arrivals. Optional answers are never mandatory gates.
 journey_transitions=[]
 entry_steps=['a1','a5','a5b','a3','a4','a7']
 for left,right in zip(entry_steps,entry_steps[1:]):
  entries=firsts(lambda r:r['name']=='reading_entry' and r['screen']==left)
  journey_transitions.append(transition(left+'_to_'+right,entries,lambda r:r['name']=='reading_entry' and r['screen']==right))
 for key,left_screen,left_stage,right_screen,right_stage in [('card1_to_card2','a7',1,'a7',2),('card2_to_card3','a7',2,'a7',3),('free_end_to_offer','d0',6,'d0',4)]:
  entries=firsts(lambda r:r['name']=='reading_value' and r['screen']==left_screen and r['stage']==left_stage)
  journey_transitions.append(transition(key,entries,lambda r:r['name']=='reading_value' and r['screen']==right_screen and r['stage']==right_stage))
 journey_transitions.append(transition('offer_to_price_click',offers,lambda r:r['name']=='reading_price' and r['screen']=='d0' and r['stage']==0))
 journey_transitions.append(transition('price_to_terms',price,lambda r:r['name']=='reading_price' and r['screen']=='d1' and r['stage']==2))
 checkout_diagnostics={}
 for at,r in commercial:
  sid=r['sid']
  if sid in price and price[sid]<=at<=price[sid]+timedelta(days=7):checkout_diagnostics.setdefault(r['name']+':'+str(r.get('stage','')),set()).add(sid)
 # Feedback is optional: retain the first response per question and browser.
 feedback={1:{},2:{}};choices={};latency=[];requests=Counter()
 for at,r in events:
  sid=r['sid']
  if sid not in free or not free[sid]<=at<=free[sid]+timedelta(days=7):continue
  if r['name']=='reading_feedback':feedback[r['stage']].setdefault(sid,r['yes'])
  if r['name']=='reading_choice':choices.setdefault((r['stage'],r['yes']),set()).add(sid)
  if r['name']=='reading_request':
   requests[r['stage']]+=1
   if r['stage']==1:latency.append(r['ms'])
 latency.sort()
 groups=[]
 for dimension,field in [('device','stage'),('returning','yes')]:
  for value in sorted({r[field] for _,r in events if r['name']=='reading_open' and r['screen']=='a7'}):
   # Use the first entry's values, not later devices/visits.
   members={r['sid'] for at,r in events if r['name']=='reading_open' and r['screen']=='a7' and first.get(r['sid'])==at and r[field]==value}
   group=transition('first_to_free',{sid:at for sid,at in first.items() if sid in members},lambda r:r['name']=='reading_open' and r['screen']=='d0')
   groups.append(dict(dimension=dimension,value=value,**group))
 source={sid:4 for sid in first}
 for at,r in sorted(contexts,key=lambda pair:pair[0]):
  sid=r['sid']
  if sid in first and first[sid]-timedelta(days=1)<=at<=first[sid]:source[sid]=r['stage']
 for value in sorted(set(source.values())):
  group=transition('first_to_free',{sid:at for sid,at in first.items() if source[sid]==value},lambda r:r['name']=='reading_open' and r['screen']=='d0')
  groups.append(dict(dimension='source',value=value,**group))
 price_mature={sid for sid,at in price.items() if now-at>=timedelta(days=7)}
 after_price={k:set() for k in ('pay_start','checkout_blocked','payment_approved')}
 for at,r in commercial:
  sid=r['sid']
  if sid in price_mature and price[sid]<=at<=price[sid]+timedelta(days=7):
   if r['name'] in after_price:after_price[r['name']].add(sid)
 # Server order approval only. Browser events are not purchase evidence.
 mature_free={sid:at for sid,at in free.items() if now-at>=timedelta(days=7)}
 buyers=set();refund_buyers=set();seen_orders=set();gross=refunds=0
 for order in orders:
  sid=order.get('analytics_sid')
  if sid not in mature_free or order.get('renewal') or order.get('product_id'):continue
  if not (order.get('tier')=='all' or (order.get('tier')=='one' and order.get('lens_id')=='pungun')):continue
  if order.get('status') not in ('paid','refunded','canceled'):continue
  try:
   paid=datetime.fromisoformat(str(order.get('paid_at','')).replace('Z','+00:00'))
   if paid.tzinfo is None:paid=paid.replace(tzinfo=timezone.utc)
  except (ValueError,TypeError):continue
  if not mature_free[sid]<=paid<=mature_free[sid]+timedelta(days=7):continue
  order_id=order.get('order_id') or order.get('id')
  if order_id and order_id in seen_orders:continue
  if order_id:seen_orders.add(order_id)
  buyers.add(sid);amount=max(0,int(order.get('amount') or 0));gross+=amount
  if order.get('status') in ('refunded','canceled'):refund_buyers.add(sid);refunds+=amount
 n=len(mature_free)
 attributed=dict(mature_free_readers=n,pending=len(free)-n,buyers=len(buyers),conversion=len(buyers)/n if n else None,
  refund_buyers=len(refund_buyers),gross=gross,refunds=refunds,net=gross-refunds,scan_capped=scan_capped,
  scope='server_approved_pungun_one_or_all_within_7_days_of_versioned_free_entry')
 return dict(version=VERSION,lookback_days=30,window_days=7,unit='anonymous_browser',qa_excluded=len(qa),transitions=transitions,journey_transitions=journey_transitions,checkout_diagnostics={k:len(v) for k,v in checkout_diagnostics.items()},groups=groups,
  requests_by_screen={screen:dict(Counter(str(r['stage']) for _,r in events if r['name']=='reading_request' and r['screen']==screen)) for screen in ('a7','d0')},
  attributed_commerce=attributed,
  exposures={f'{screen}:{stage}':len({r['sid'] for _,r in events if r['name']=='reading_value' and r['screen']==screen and r['stage']==stage}) for screen,stage in [('a7',1),('a7',2),('a7',3),('a7',4),('a7',5),('a7',6),('d0',2),('d0',3),('d0',5),('d0',6)]},
  feedback={str(k):dict(respondents=len(v),counts=[sum(x==i for x in v.values()) for i in range(4 if k==1 else 3)]) for k,v in feedback.items()},
  choices=[dict(stage=k[0],unknown=k[1],browsers=len(v)) for k,v in sorted(choices.items())],
  requests=dict(started=requests[0],succeeded=requests[1],failed=requests[2],p95_ms=latency[min(len(latency)-1,int(len(latency)*.95))] if latency else None),
  commerce=dict(mature_price_viewers=len(price_mature),**{k:len(v) for k,v in after_price.items()},scope='sitewide_after_price_not_product_attribution'),
  reading_complete_measured=False,causal_effect_established=False,
  note='노출은 활성 탭에서 작은 시작·끝 표식이 화면에 도달한 신호이며 읽기 완료가 아닙니다. 미도달은 7일 관찰이 끝난 브라우저만 계산합니다. 저장·추적 제한 방문은 관찰할 수 없습니다. 직접 무료 진입도 별도로 포함하며 선택 질문·모름·미결제는 이탈로 간주하지 않습니다. 자발적 설문은 전체 독자를 대표하지 않습니다.')
