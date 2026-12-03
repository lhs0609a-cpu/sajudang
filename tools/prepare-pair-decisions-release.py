from pathlib import Path
import os,shutil,sys,json,hashlib
root=Path(__file__).resolve().parents[1]
base=Path(os.environ['LOCALAPPDATA'])/'sajudang-follow-through-20261007-r1'
dst=base.parent/'sajudang-pair-decisions-20261007-r1'
out=base.parent/'sajudang-pair-decisions-review-20261007'
shutil.copytree(base,dst,ignore=shutil.ignore_patterns('node_modules','.next*','.git','__pycache__','*.pyc','output','var'))
files=['services/api/engine/'+f+'.py' for f in ('paid_pair_decisions','paid_pair_followup','paid_specialist_decisions','paid_decision_comparison','paid_reading_offer')]
files+=['tests/'+f+'.py' for f in ('test_paid_pair_decisions','test_reading_follow_through','test_concern_links')]
for f in files:shutil.copy2(root/f,dst/f)
sys.path.insert(0,str(dst/'services/api'))
from quality_revision import source_fingerprint
out.mkdir(exist_ok=True)
(out/'release-manifest.json').write_text(json.dumps({'baseline':str(base),'release':str(dst),'fingerprint':source_fingerprint(dst),'files':{f:hashlib.sha256((dst/f).read_bytes()).hexdigest() for f in files}},indent=2),encoding='utf-8')
print(dst)
