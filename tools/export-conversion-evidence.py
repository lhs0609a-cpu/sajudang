"""Read-only production aggregates. Never export IDs, birth data, or credentials."""
import base64
import json
from pathlib import Path
import shlex
import subprocess

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/conversion-design-20260929'
REMOTE=r'''
import sys,json,os,sqlite3,time,math
sys.path.insert(0,'/app/services/api')
from datetime import datetime,timedelta,timezone
from collections import Counter,defaultdict
import analytics,payments,experiments
now=datetime.now(timezone.utc)
raw=analytics._rows()
def dt(value):
    try:
        v=datetime.fromisoformat(str(value).replace('Z','+00:00'))
        return v.replace(tzinfo=timezone.utc) if v.tzinfo is None else v
    except (ValueError,TypeError): return None
rows=sorted([(dt(r.get('at')),r) for r in raw if dt(r.get('at')) and now-timedelta(days=30)<=dt(r.get('at'))<=now],key=lambda x:x[0])
def unique(rs,name=None,screen=None):
    return len({r['sid'] for _,r in rs if (name is None or r['name']==name) and (screen is None or r['screen']==screen)})
first={}
for r in raw:
    at=dt(r.get('at'))
    if at and at<=now and r['name']=='flow_started' and r.get('n')==2:
        first[r['sid']]=min(at,first.get(r['sid'],at))
cohort={s:t for s,t in first.items() if now-timedelta(days=30)<=t<=now}
mature={s:t for s,t in cohort.items() if t<=now-timedelta(days=7)}
def cohort_rows(members):
    return [(t,r) for t,r in rows if r['sid'] in members and members[r['sid']]<=t<=members[r['sid']]+timedelta(days=7)]
def stages(members):
    rs=cohort_rows(members)
    progress={s:0 for s in members}; sets=[set() for _ in analytics.FUNNEL]
    for t,r in rs:
        s=r['sid']; i=progress[s]
        if i>=len(sets): continue
        screen=analytics.FUNNEL[i][0]
        match=(r['name']=='flow_started' and r.get('n')==2 if i==0 else r['name']=='payment_approved' if screen=='d3' else r['name']=='chart_completed' if screen=='a6' else r['name']=='screen' and r['screen']==screen)
        if match: sets[i].add(s); progress[s]+=1
    result=[]
    for i,(screen,label) in enumerate(analytics.FUNNEL):
        result.append({'screen':screen,'label':label,'reached':len(sets[i]),'not_observed_at_next':len(sets[i]-sets[i+1]) if i+1<len(sets) else None})
    names=sorted({r['name'] for _,r in rs})
    event_users={n:unique(rs,n) for n in names}
    return {'browsers':len(members),'steps':result,'event_browsers':event_users,
            'screen_browsers':{s:unique(rs,'screen',s) for s in sorted(analytics.SCREENS)}}
orders=[]; retained={}; path=os.getenv('STORE_PATH','/data/store.sqlite')
if os.path.isfile(path):
    conn=sqlite3.connect('file:'+path+'?mode=ro',uri=True)
    for value,exp in conn.execute("SELECT v, exp FROM kv WHERE k LIKE 'order:%'"):
        try: order=json.loads(value)
        except (TypeError,ValueError): continue
        if exp and exp<time.time(): continue
        orders.append(order)
    conn.close()
recent_orders=[o for o in orders if dt(o.get('paid_at') or o.get('created_at')) and now-timedelta(days=30)<=dt(o.get('paid_at') or o.get('created_at'))<=now]
paid=[o for o in recent_orders if o.get('status') in ('paid','canceled','refunded') and o.get('paid_at')]
diagnostics={}
for n in ['hook_shown','hook_answer','hook_skip','checkout_blocked','pay_fail','price_view','reading_mismatch','reading_expand','inline_offer_view','inline_offer_click']:
    buckets=defaultdict(set)
    for _,r in rows:
        if r['name']==n: buckets[(r['screen'],r.get('stage'),r.get('n'),r.get('yes'))].add(r['sid'])
    diagnostics[n]=[{'screen':k[0],'stage':k[1],'n':k[2],'yes':k[3],'browsers':len(v)} for k,v in buckets.items()]
days=defaultdict(list)
for t,r in rows: days[t.date().isoformat()].append((t,r))
out={'collected_at':now.isoformat(),'window_days':30,'existing_funnel':analytics.funnel(),
     'mature_cohort':stages(mature),'all_cohort':stages(cohort),
     'event_date_range':[rows[0][0].isoformat(),rows[-1][0].isoformat()] if rows else [],
     'all_recorded_browsers_30d':unique(rows),
     'daily':[{'utc_date':d,'events':len(rs),'browsers':unique(rs),'starts':unique(rs,'flow_started'),'approved_browsers':unique(rs,'payment_approved')} for d,rs in days.items()],
     'diagnostics':diagnostics,
     'payment_configuration':{'enabled':payments.ENABLED,'live':payments.LIVE,'disabled_reason':payments.DISABLED_REASON},
     'retained_orders_30d':{'status_counts':dict(Counter(o.get('status') for o in recent_orders)),
                          'approved_orders':len(paid),'approved_browsers_with_analytics_id':len({o['analytics_sid'] for o in paid if o.get('analytics_sid')}),
                          'approved_without_analytics_id':sum(not o.get('analytics_sid') for o in paid),
                          'note':'Retained records only; pending order TTL is one day. Not PG settlement reconciliation.'},
     'experiments':experiments.summary(raw,orders,now)}
print('AGGREGATE_JSON_START')
print(json.dumps(out,ensure_ascii=False))
print('AGGREGATE_JSON_END')
'''

def main():
    payload=base64.b64encode(REMOTE.encode()).decode()
    code="import base64;exec(base64.b64decode('"+payload+"'))"
    command='python -c '+shlex.quote(code)
    result=subprocess.run(['flyctl','ssh','console','-a','sajudang-api','--pty=false','-C',command],input='',capture_output=True,text=True,encoding='utf-8',timeout=120)
    if 'AGGREGATE_JSON_END' not in result.stdout:
        raise RuntimeError('Read-only aggregate command failed: '+result.stderr[-1200:]+' Aggregate bytes: '+str(len(result.stdout))+' Tail: '+result.stdout[-500:])
    data=json.loads(result.stdout.split('AGGREGATE_JSON_START',1)[1].split('AGGREGATE_JSON_END',1)[0])
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/'observed.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({k:data[k] for k in ['collected_at','mature_cohort','all_cohort','payment_configuration','retained_orders_30d']},ensure_ascii=False))

if __name__=='__main__': main()
