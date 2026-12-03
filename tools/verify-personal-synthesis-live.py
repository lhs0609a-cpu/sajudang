"""Verify the deployed runtime and all 100 synthetic first/free readings."""
from concurrent.futures import ThreadPoolExecutor,as_completed
from pathlib import Path
from urllib.request import Request,urlopen
from html import unescape
from datetime import datetime,timezone
import json,re,shlex,subprocess,time
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'output/personal-synthesis-20261014'
m=json.loads((OUT/'release-manifest.json').read_text(encoding='utf-8'))
rows=json.loads((OUT/'samples.json').read_text(encoding='utf-8'))
BASE='https://saju.megaload.co.kr'
code="import sys,json;sys.path.insert(0,'/app/services/api');from quality_revision import source_fingerprint;from engine.first_reading_teaser import VERSION;print(json.dumps({'fingerprint':source_fingerprint(),'first_version':VERSION}))"
r=subprocess.run(['fly.exe','ssh','console','--app','sajudang-api','-C','python -c '+shlex.quote(code)],capture_output=True,text=True,encoding='utf-8',timeout=60,creationflags=subprocess.CREATE_NO_WINDOW)
assert r.returncode==0,r.stderr
runtime=next(json.loads(x) for x in r.stdout.splitlines() if x.startswith('{'))
assert runtime['fingerprint']==m['fingerprint'],runtime
assert runtime['first_version']=='rule-teaser-v21-personal-synthesis'
def call(path,body):
    for i in range(3):
        try:
            with urlopen(Request(BASE+'/api/backend/v1/'+path,data=json.dumps(body).encode(),headers={'Content-Type':'application/json','Origin':BASE}),timeout=60) as response:return json.load(response)
        except Exception:
            if i==2:raise
            time.sleep(i+1)
def plain(s):return ' '.join(unescape(re.sub('<[^>]+>',' ',s)).split())
def check(row):
    args=dict(chart_id=row['chart_id'],lens_id='pungun',concern=row['concern'],axis4=row['mbti'])
    hook=call('hook',dict(args,topic=row['topic']))
    assert [plain(s['reader_html']) for s in hook['segments']]==row['first'],row['id']+' first'
    # self identity is stable across this release: the birth evidence and question did not change.
    core=hook['segments'][0]['reader_html']
    ident=unescape(re.search(r'data-self-id="([^"]+)"',core).group(1))
    report=call('report',dict(args,tier='free',extras={'topic':row['topic'],'self_knowledge':dict(id=ident,answer='yes',choice=row['choice'])}))
    assert report['reading_basis']['version']=='rule-reading-v28-personal-synthesis'
    raw=next(c['reader_html'] for c in report['cuts'] if c['id']=='spine_depth')
    reading=json.loads(unescape(re.search(r'data-self-reading="([^"]+)"',raw).group(1)))
    assert reading==row['reading'],row['id']+' free'
    assert report['free_journey']['paid']['answer_points']==row['paid_offer']['answer_points']
    assert all('html' not in c and 'reader_html' not in c for c in report['locked'])
    return dict(id=row['id'],first_exact=True,free_exact=True,offer_exact=True,paid_content_unlocked=False)
checks=[]
with ThreadPoolExecutor(max_workers=3) as pool:
    futures=[pool.submit(check,row) for row in rows]
    for f in as_completed(futures):
        checks.append(f.result())
        if len(checks)%20==0:print(f'{len(checks)}/100 production matches',flush=True)
result=dict(verified_at=datetime.now(timezone.utc).isoformat(),origin=BASE,runtime=runtime,cases=sorted(checks,key=lambda x:x['id']),actual_payment_executed=False)
(OUT/'production-verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print('PASS: deployed fingerprint and all 100 first/free/paid-offer outputs match the audited candidate.')
