from pathlib import Path
import os,json,subprocess,shlex,uuid
import httpx
out=Path(os.environ['LOCALAPPDATA'])/'sajudang-lived-reading-review-20261007'
manifest=json.loads((out/'release-manifest.json').read_text(encoding='utf-8'))
code="import sys,json;sys.path.insert(0,'/app/services/api');from quality_revision import source_fingerprint;from engine.personal_portrait import VERSION;print(json.dumps({'revision':source_fingerprint(),'portrait':VERSION}))"
r=subprocess.run(['fly.exe','ssh','console','--app','sajudang-api','-C','python -c '+shlex.quote(code)],capture_output=True,text=True,encoding='utf-8',timeout=60,creationflags=subprocess.CREATE_NO_WINDOW)
assert r.returncode==0,r.stderr
live=next(json.loads(x) for x in r.stdout.splitlines() if x.startswith('{'))
assert live['revision']==manifest['fingerprint'],live
assert live['portrait']=='personal-portrait-v4-lived-reading'
with httpx.Client(timeout=40,follow_redirects=True,headers={'Origin':'https://saju.megaload.co.kr'}) as client:
 assert client.get('https://sajudang-api.fly.dev/health').json()['ok']
 api='https://saju.megaload.co.kr/api/backend'
 response=client.post(api+'/v1/chart',json={'year':1993,'month':11,'day':25,'hour':None,'minute':None,'sex':'F','hour_known':False,'birth_city':'서울'})
 response.raise_for_status();chart=response.json()
 response=client.post(api+'/v1/report',json={'chart_id':chart['chart_id'],'lens_id':'pungun','tier':'free','session_id':str(uuid.uuid4()),'concern':'money','extras':{'topic':{'choice4':'ready','choice5':'compare'}}})
 response.raise_for_status();report=response.json()
 core=next(c['html'] for c in report['cuts'] if c['id']=='spine_depth')
 assert 'data-lived-reading="lived-reading-v1"' in core
 assert 'class="portrait-practice"' not in core and 'data-free-casebook="complete"' in core
 assert '작은 수정' in core and '다음번에는 이 말을 먼저 꺼내' in core
 assert 'daeun_now' not in [c['id'] for c in report['cuts']]
 live.update(url='https://saju.megaload.co.kr',web='dpl_4xRpHTQSp4zbUyttSPGDF6J2sCNy',health_ok=True,live_free_body=True,casebook_open=True,paid_chapter_locked=True)
for filename,key in [('app-browser-check.json','checks'),('journey-browser-check.json','copyChecks'),('personal-browser-check.json','personalChecks')]:
 result=json.loads((out/filename).read_text(encoding='utf-8'));assert not result['errors'];live[key]=len(result[key])
live['api_image']='registry.fly.io/sajudang-api:deployment-01M49WRV5FFBNJBZ34MPF8RME0'
live['tests']=237
live['content']=json.loads((out/'content-check.json').read_text(encoding='utf-8'))
live['scope']='Pungun free core: authored lived scenes and openly displayed casebook; no real payment, conversion or personal accuracy measurement.'
(out/'production-release.json').write_text(json.dumps(live,ensure_ascii=False,indent=2),encoding='utf-8')
assert (out/'free-reading-before-after.html').stat().st_size>10000
for w in (320,390,1366):assert (out/f'{w}-lived-reading.png').stat().st_size>10000
print(json.dumps(live,ensure_ascii=True))
