from pathlib import Path
import os,json,subprocess,shlex,uuid
import httpx
out=Path(os.environ['LOCALAPPDATA'])/'sajudang-free-depth-review-20261007'
manifest=json.loads((out/'release-manifest.json').read_text(encoding='utf-8'))
code="import sys,json;sys.path.insert(0,'/app/services/api');from quality_revision import source_fingerprint;from engine.free_decision_depth import VERSION;print(json.dumps({'revision':source_fingerprint(),'free_depth':VERSION}))"
r=subprocess.run(['fly.exe','ssh','console','--app','sajudang-api','-C','python -c '+shlex.quote(code)],capture_output=True,text=True,encoding='utf-8',timeout=60,creationflags=subprocess.CREATE_NO_WINDOW)
assert r.returncode==0,r.stderr
live=next(json.loads(x) for x in r.stdout.splitlines() if x.startswith('{'))
assert live['revision']==manifest['fingerprint'],live
assert live['free_depth']=='free-decision-depth-v1'
checks=[]
with httpx.Client(timeout=40,follow_redirects=True,headers={'Origin':'https://saju.megaload.co.kr'}) as client:
 assert client.get('https://sajudang-api.fly.dev/health').json()['ok']
 api='https://saju.megaload.co.kr/api/backend'
 response=client.post(api+'/v1/chart',json={'year':1993,'month':11,'day':25,'hour':None,'minute':None,'sex':'F','hour_known':False,'birth_city':'서울'})
 response.raise_for_status();chart=response.json()
 for lens,concern in [('pungun','money'),('pungun','real_estate'),('hunjang','work')]:
  response=client.post(api+'/v1/report',json={'chart_id':chart['chart_id'],'lens_id':lens,'tier':'free','session_id':str(uuid.uuid4()),'concern':concern})
  response.raise_for_status();report=response.json()
  core=next(c['html'] for c in report['cuts'] if c['id']=='spine_depth')
  assert 'data-free-decision-depth="free-decision-depth-v1"' in core
  assert '이 부분은 말씀드릴 수 없소' not in core
  assert 'daeun_now' not in [c['id'] for c in report['cuts']]
  checks.append({'lens':lens,'concern':concern,'new_free_body':True,'paid_still_locked':True})
live.update(url='https://saju.megaload.co.kr',web='dpl_4xRpHTQSp4zbUyttSPGDF6J2sCNy',health_ok=True,live_checks=checks,tests=387)
live['api_image']='registry.fly.io/sajudang-api:deployment-01M49YC8XFKPTCG587V9B9W3T3'
for filename,key in [('app-browser-check.json','checks'),('journey-browser-check.json','copyChecks'),('personal-browser-check.json','personalChecks')]:
 result=json.loads((out/filename).read_text(encoding='utf-8'));assert not result['errors'];live[key]=len(result[key])
live['content']=json.loads((out/'content-check.json').read_text(encoding='utf-8'))
live['scope']='Free decision chapters across 20 readers; scenarios are conditional applications, not observed history. No conversion or monetary-value multiplier validation.'
(out/'production-release.json').write_text(json.dumps(live,ensure_ascii=False,indent=2),encoding='utf-8')
(out/'app-browser-failure.json').unlink(missing_ok=True)
assert (out/'free-reading-before-after.html').stat().st_size>10000
for w in (320,390,1366):assert (out/f'{w}-decision-depth.png').stat().st_size>10000
print(json.dumps(live,ensure_ascii=True))
