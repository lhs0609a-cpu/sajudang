"""Verify new contexts against the frozen source without executing a payment."""
import json
import sys
import subprocess
import shlex
from pathlib import Path
from urllib.request import Request,urlopen

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/(sys.argv[1] if len(sys.argv)>1 else 'output/paid-overhaul-20261012')
manifest=json.loads((OUT/'release-manifest.json').read_text(encoding='utf-8'))
sys.path.insert(0,str(Path(manifest['release'])/'services/api'))
from engine.features import Features
from engine.report import build_report
from engine.rule_reading import VERSION
BASE='https://saju.megaload.co.kr'
def api(path,body):
 with urlopen(Request(BASE+'/api/backend'+path,data=json.dumps(body).encode(),headers={'Content-Type':'application/json','Origin':BASE}),timeout=60) as response:
  return json.load(response)
checks=[]
cases=[('money',{'choice':'pay','choice3':'earn'}),
       ('money',{'choice':'pay','choice4':'ready'}),
       ('money',{'choice':'pay','choice3':'keep'}),
       ('work',{'choice':'exam','choice4':'unclear'}),
       ('work',{'choice':'exam','choice4':'ready'}),
       ('love',{'choice':'broke','choice2':'trust'}),
       ('love',{'choice4':'ready'}),
       ('people',{'choice3':'distance'}),
       ('dir',{'choice3':'money','choice5':'ask'})]
for birth in [(1993,11,25),(1978,7,31),(1984,4,5)]:
 chart=api('/v1/chart',dict(zip(('year','month','day'),birth),hour=None,minute=None,sex='F',hour_known=False,birth_city='서울'))
 for concern,topic in cases:
  live=api('/v1/report',dict(chart_id=chart['chart_id'],lens_id='pungun',tier='free',concern=concern,extras={'topic':topic}))
  expected=build_report(Features(**chart['features']),chart['chart_id'],'pungun','free',concern,extras={'topic':topic})
  assert live['reading_basis']['version']==VERSION
  assert live['free_journey']==expected['free_journey'],(birth,concern,topic,'offer')
  assert [c['reader_html'] for c in live['cuts']]==[c['reader_html'] for c in expected['cuts']],(birth,concern,topic,'body')
  assert all('reader_html' not in c and 'html' not in c for c in live['locked'])
  checks.append(dict(birth=birth,concern=concern,topic=topic,exact_match=True))
 print('Matched contexts for',birth,flush=True)
code="import sys;sys.path.insert(0,'/app/services/api');from quality_revision import source_fingerprint;print(source_fingerprint('/app'))"
remote=subprocess.run(['fly.exe','ssh','console','--app','sajudang-api','-C','python -c '+shlex.quote(code)],capture_output=True,text=True,creationflags=subprocess.CREATE_NO_WINDOW,timeout=90)
assert remote.returncode==0,remote.stderr
assert manifest['fingerprint'] in remote.stdout,remote.stdout
result=dict(version=VERSION,fingerprint=manifest['fingerprint'],server_fingerprint_verified=True,
            contexts=checks,actual_payment_executed=False,paid_source='Frozen engine source, verified against the running server fingerprint')
(OUT/'production-context-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print('Production context and source fingerprint checks passed.')
