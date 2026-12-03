from pathlib import Path
import base64, json, os, subprocess, urllib.request

root = Path(__file__).resolve().parents[1]
out = root/'output/deploy-dropoff-20261019'
manifest = json.loads((out/'release-manifest.json').read_text())
code = "import sys,json;sys.path.insert(0,'/app/services/api');from quality_revision import source_fingerprint;import reading_retention;from engine import rule_reading,first_reading_teaser;print(json.dumps(dict(fingerprint=source_fingerprint(),retention=reading_retention.VERSION,reading=rule_reading.VERSION,teaser=first_reading_teaser.VERSION)))"
encoded = base64.b64encode(code.encode()).decode()
command = f'''python -c "import base64;exec(base64.b64decode('{encoded}'))"'''
proc = subprocess.run([str(Path.home()/'.fly/bin/flyctl.exe'),'ssh','console','--app','sajudang-api','-C',command],capture_output=True,text=True,encoding='utf-8',creationflags=subprocess.CREATE_NO_WINDOW,timeout=90)
if proc.returncode:
    raise RuntimeError(proc.stderr + proc.stdout)
runtime = next(json.loads(line) for line in proc.stdout.splitlines() if line.startswith('{'))
assert runtime['fingerprint'] == manifest['fingerprint'], runtime
assert runtime['retention'] == 26101902, runtime
def get(url):
    with urllib.request.urlopen(url,timeout=30) as r:
        assert r.status == 200
        return json.load(r)
health = get('https://sajudang-api.fly.dev/health')
sales = get('https://saju.megaload.co.kr/api/sales-status')
assert health['ok'] and health['db']['enabled'] and health['store']['durable'], health
assert health['payments_live'] and sales['ready'], sales
data = dict(runtime=runtime,health=health,sales=sales,actual_payment_executed=False)
(out/'production-checks.json').write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding='utf-8')
print(json.dumps(dict(runtime=runtime,healthy=health['ok'],sales_ready=sales['ready'])))
