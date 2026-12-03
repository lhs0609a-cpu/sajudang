from pathlib import Path
import os,shutil,sys,json,hashlib
root=Path(__file__).resolve().parents[1]
base=Path(os.environ['LOCALAPPDATA'])/'sajudang-concern-links-20261007-r1'
dst=base.parent/'sajudang-consultation-sets-20261007-r1'
out=base.parent/'sajudang-consultation-sets-review-20261007'
shutil.copytree(base,dst,ignore=shutil.ignore_patterns('node_modules','.next*','.git','__pycache__','*.pyc','output','var'))
files=['services/api/engine/'+f+'.py' for f in ('portrait_consultation_sets','portrait_concern_links','portrait_lived_reading','personal_portrait','rule_consultation')]
files+=['tests/'+f+'.py' for f in ('test_turning_points','test_concern_links','test_consultation_sets','test_portrait_combinations')]
for f in files:shutil.copy2(root/f,dst/f)
sys.path.insert(0,str(dst/'services/api'))
from quality_revision import source_fingerprint
out.mkdir(exist_ok=True)
(out/'release-manifest.json').write_text(json.dumps({'baseline':str(base),'release':str(dst),'fingerprint':source_fingerprint(dst),'files':{f:hashlib.sha256((dst/f).read_bytes()).hexdigest() for f in files}},indent=2),encoding='utf-8')
print(dst)
