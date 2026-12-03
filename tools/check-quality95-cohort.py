"""100,000 synthetic browser cohorts: aggregation correctness, not load or users."""
from datetime import datetime,timedelta,timezone
import json
from pathlib import Path
import sys
import time
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'services/api'))
import analytics


def main():
    n=100000
    started=datetime.now(timezone.utc)-timedelta(days=10)
    rows=[]
    expected=[0]*len(analytics.FUNNEL)
    for i in range(n):
        sid=f'synthetic-browser-{i:08d}'
        depth=1+i%len(expected)
        for step in range(depth):
            screen=analytics.FUNNEL[step][0]
            name='flow_started' if step==0 else 'chart_completed' if screen=='a6' else 'payment_approved' if screen=='d3' else 'screen'
            event={'sid':sid,'name':name,'screen':screen,'at':(started+timedelta(seconds=step)).isoformat()}
            if step==0:event['n']=3
            rows.append(event);expected[step]+=1
        # A normal transition cleanup must not become another confirmed exit.
        rows.append({'sid':sid,'name':'drop_guess','screen':'a1','ms':1200,'at':(started+timedelta(milliseconds=500)).isoformat()})
    tick=time.perf_counter()
    with patch.object(analytics,'_rows',return_value=rows):
        report=analytics.funnel()
    actual=[r['sessions'] for r in report['steps']]
    assert actual==expected,(actual,expected)
    result={'kind':'synthetic aggregation correctness; not production load, real people, or observed conversion',
            'synthetic_browsers':n,'events':len(rows),'expected':expected,'actual':actual,
            'passed':True,'seconds':round(time.perf_counter()-tick,2)}
    (ROOT/'output/quality-95-review/cohort-100000.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result))


if __name__=='__main__':main()
