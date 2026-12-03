from pathlib import Path
from dataclasses import asdict
from datetime import date
import sys,json
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root/'services/api'))
from engine.calendar import build_chart
from engine.features import build_features
from engine.report import build_report
f=build_features(build_chart(1993,11,25,None,None,'F',False),as_of=date(2026,10,12))
topic={'choice':'pay','choice3':'earn','choice4':'ready','choice5':'decide'}
report=build_report(f,'qa-workbench','pungun','one','money',extras={'topic':topic})
free=build_report(f,'qa-workbench','pungun','free','money',extras={'topic':topic})
out=root/(sys.argv[1] if len(sys.argv)>1 else 'output/decision-workbench-20261012');out.mkdir(parents=True,exist_ok=True)
(out/'paid-fixture.json').write_text(json.dumps(dict(features=asdict(f),report=report,free=free,topic=topic),ensure_ascii=False),encoding='utf-8')
print('Saved synthetic paid/free browser fixtures. No entitlement or payment changed.')
