from pathlib import Path
import os,shutil,sys,json,hashlib
root=Path(__file__).resolve().parents[1]
base=Path(os.environ['LOCALAPPDATA'])/'sajudang-turning-points-20261007-r1'
dst=base.parent/'sajudang-concern-links-20261007-r1'
out=base.parent/'sajudang-concern-links-review-20261007'
shutil.copytree(base,dst,ignore=shutil.ignore_patterns('node_modules','.next*','.git','__pycache__','*.pyc','output','var'))
files=['services/api/engine/'+f+'.py' for f in ('portrait_concern_links','portrait_lived_reading','personal_portrait','free_decision_depth','paid_reading_offer','rule_depth','rule_journey','rule_report')]
files+=['tests/'+f+'.py' for f in ('test_turning_points','test_lived_reading','test_personal_portrait','test_concern_links')]
files+=['apps/web/components/FreeReadingJourney.tsx','apps/web/styles/plain-reading.css']
for f in files:shutil.copy2(root/f,dst/f)
sys.path.insert(0,str(dst/'services/api'))
from quality_revision import source_fingerprint,web_fingerprint
(dst/'seed/quality-source-web.json').write_text(json.dumps({'sha256':web_fingerprint(dst)}),encoding='utf-8')
out.mkdir(exist_ok=True)
(out/'release-manifest.json').write_text(json.dumps({'baseline':str(base),'release':str(dst),'fingerprint':source_fingerprint(dst),'files':{f:hashlib.sha256((dst/f).read_bytes()).hexdigest() for f in files}},indent=2),encoding='utf-8')
print(dst)
