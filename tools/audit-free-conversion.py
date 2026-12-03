"""Aggregate-only production audit. Never print identities or payment keys."""
from pathlib import Path
import json,subprocess,shlex,os
out=Path(os.environ['LOCALAPPDATA'])/'sajudang-conversion-review-20261007'
out.mkdir(exist_ok=True)
code='''import sys,json
sys.path.insert(0,'/app/services/api')
import analytics,store
from datetime import datetime,timedelta,timezone
from collections import Counter
now=datetime.now(timezone.utc)
def at(v):
 try:
  d=datetime.fromisoformat(v.replace('Z','+00:00'));return d.replace(tzinfo=timezone.utc) if d.tzinfo is None else d
 except:return None
rows=[e for e in analytics._rows() if at(e.get('at','')) and now-timedelta(days=30)<=at(e['at'])<=now]
qa={e['sid'] for e in rows if e['name']=='visit_context' and e.get('yes')==1}
rows=[e for e in rows if e['sid'] not in qa]
seen={}
for e in rows:
 if e['screen']=='d0' and e['name']=='screen':seen[e['sid']]=min(at(e['at']),seen.get(e['sid'],at(e['at'])))
mature={s:t for s,t in seen.items() if t<=now-timedelta(days=7)}
orders=[o for _,o in store.scan('order:',limit=100000) if o]
buyers=set();paid=0;linked=0
for o in orders:
 t=at(o.get('paid_at',''))
 if not t or not now-timedelta(days=30)<=t<=now or o.get('renewal') or o.get('status') not in ('paid','refunded','canceled'):continue
 paid+=1;sid=o.get('analytics_sid');linked+=bool(sid)
 if sid in mature and mature[sid]<=t<=mature[sid]+timedelta(days=7):buyers.add(sid)
names=['price_click','price_view','pay_start','checkout_request','pay_fail','checkout_blocked','payment_approved']
print(json.dumps({'window_days':30,'non_qa_events':len(rows),'free_d0_browsers':len(seen),'mature_7d_free_browsers':len(mature),'buyers_within_7d':len(buyers),'conversion':len(buyers)/len(mature) if mature else None,'event_browsers':{n:len({e['sid'] for e in rows if e['name']==n}) for n in names},'paid_orders_30d':paid,'paid_orders_with_analytics_link':linked,'orders_scan_capped':len(orders)>=100000,'scope':'Descriptive baseline, d0 screen proxy, QA-tagged browsers excluded; not a causal lift estimate.'}))
'''
r=subprocess.run(['fly.exe','ssh','console','--app','sajudang-api','-C','python -c '+shlex.quote(code)],capture_output=True,text=True,encoding='utf-8',timeout=60,creationflags=subprocess.CREATE_NO_WINDOW)
assert r.returncode==0,r.stderr
data=next(json.loads(x) for x in r.stdout.splitlines() if x.startswith('{'))
import httpx
with httpx.Client(timeout=30) as client:
 status=client.get('https://saju.megaload.co.kr/api/sales-status');status.raise_for_status();data['sales_status']=status.json()
(out/'baseline.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(data))
