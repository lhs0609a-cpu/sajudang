from pathlib import Path
import os,shutil,sys,json,hashlib
root=Path(__file__).resolve().parents[1]
base=Path(os.environ['LOCALAPPDATA'])/'sajudang-free-depth-20261007-r1'
dst=base.parent/'sajudang-conversion-experiment-20261007-r1'
out=base.parent/'sajudang-conversion-review-20261007'
shutil.copytree(base,dst,ignore=shutil.ignore_patterns('node_modules','.next*','.git','__pycache__','*.pyc','output','var'))
files=['apps/web/'+f for f in ['components/FreeReadingExperiment.tsx','components/FreeReadingDetail.tsx','components/FreeReadingJourney.tsx','components/FreeConversionPanel.tsx','components/ExperimentPanel.tsx','lib/free-reading-experiment.ts','lib/track.ts','styles/plain-reading.css']]
files+=['services/api/free_conversion.py','services/api/analytics.py','services/api/routers/events.py','tests/test_free_conversion.py','tools/test-free-reading-experiment.cjs']
for f in files:shutil.copy2(root/f,dst/f)
sys.path.insert(0,str(dst/'services/api'))
from quality_revision import source_fingerprint,web_fingerprint
(dst/'seed/quality-source-web.json').write_text(json.dumps({'sha256':web_fingerprint(dst)}),encoding='utf-8')
out.mkdir(exist_ok=True)
for f in ['samples.json','compare.html']:shutil.copy2(base.parent/'sajudang-free-depth-review-20261007'/f,out/f)
(out/'release-manifest.json').write_text(json.dumps({'baseline':str(base),'release':str(dst),'fingerprint':source_fingerprint(dst),'files':{f:hashlib.sha256((dst/f).read_bytes()).hexdigest() for f in files}},indent=2),encoding='utf-8')
print(dst)
