from pathlib import Path
from datetime import datetime,timezone
import json,shlex,subprocess,sys
root=Path(__file__).resolve().parents[1];out=root/(sys.argv[1] if len(sys.argv)>1 else 'output/purchase-value-20261016')
m=json.loads((out/'release-manifest.json').read_text(encoding='utf-8'))
code="import sys,json;sys.path.insert(0,'/app/services/api');from quality_revision import source_fingerprint;from engine.first_reading_teaser import VERSION;from engine.rule_reading import VERSION as R;print(json.dumps({'fingerprint':source_fingerprint(),'first_version':VERSION,'reading_version':R}))"
r=subprocess.run(['fly.exe','ssh','console','--app','sajudang-api','-C','python -c '+shlex.quote(code)],capture_output=True,text=True,encoding='utf-8',timeout=60,creationflags=subprocess.CREATE_NO_WINDOW)
assert r.returncode==0,r.stderr
runtime=next(json.loads(x) for x in r.stdout.splitlines() if x.startswith('{'))
assert runtime['fingerprint']==m['fingerprint'],runtime
assert runtime['first_version']==(sys.argv[2] if len(sys.argv)>2 else 'rule-teaser-v24-focused-reading')
assert runtime['reading_version']==(sys.argv[3] if len(sys.argv)>3 else 'rule-reading-v31-concrete-paid-value')
(out/'runtime-verification.json').write_text(json.dumps(dict(verified_at=datetime.now(timezone.utc).isoformat(),runtime=runtime),indent=2),encoding='utf-8')
print(json.dumps(runtime))
