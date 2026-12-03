from pathlib import Path
import os,shutil,sys,json,hashlib
root=Path(__file__).resolve().parents[1]
base=Path(os.environ['LOCALAPPDATA'])/'sajudang-depth-value-20261007-r1'
dst=base.parent/'sajudang-follow-through-20261007-r1'
out=base.parent/'sajudang-follow-through-review-20261007'
shutil.copytree(base,dst,ignore=shutil.ignore_patterns('node_modules','.next*','.git','__pycache__','*.pyc','output','var'))
files=['services/api/engine/'+f+'.py' for f in ('reading_next_step','personal_portrait','portrait_lived_reading','portrait_specificity','paid_decision_comparison','paid_reading_offer','rule_consultation','rule_free_depth','free_reading_cases')]
files+=['tests/test_reading_follow_through.py','tests/test_concern_links.py']
for f in files:shutil.copy2(root/f,dst/f)
sys.path.insert(0,str(dst/'services/api'))
from quality_revision import source_fingerprint
out.mkdir(exist_ok=True)
(out/'release-manifest.json').write_text(json.dumps({'baseline':str(base),'release':str(dst),'fingerprint':source_fingerprint(dst),'files':{f:hashlib.sha256((dst/f).read_bytes()).hexdigest() for f in files}},indent=2),encoding='utf-8')
print(dst)
