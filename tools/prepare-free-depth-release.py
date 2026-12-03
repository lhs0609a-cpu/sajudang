from pathlib import Path
import os,shutil,sys,json,hashlib
root=Path(__file__).resolve().parents[1]
base=Path(os.environ['LOCALAPPDATA'])/'sajudang-lived-reading-20261007-r1'
dst=base.parent/'sajudang-free-depth-20261007-r1'
out=base.parent/'sajudang-free-depth-review-20261007'
shutil.copytree(base,dst,ignore=shutil.ignore_patterns('node_modules','.next*','.git','__pycache__','*.pyc','output','var'))
files=['services/api/engine/free_decision_depth.py','services/api/engine/rule_consultation.py','tests/test_free_decision_depth.py']
for f in files:shutil.copy2(root/f,dst/f)
sys.path.insert(0,str(dst/'services/api'))
from quality_revision import source_fingerprint
out.mkdir(exist_ok=True)
for f in ['samples.json','compare.html']:shutil.copy2(base.parent/'sajudang-lived-reading-review-20261007'/f,out/f)
(out/'release-manifest.json').write_text(json.dumps({'baseline':str(base),'release':str(dst),'fingerprint':source_fingerprint(dst),'files':{f:hashlib.sha256((dst/f).read_bytes()).hexdigest() for f in files}},indent=2),encoding='utf-8')
s=(root/'tools/check-lived-reading.cjs').read_text(encoding='utf-8')
s=s.replace('assert.ok(await run("document.querySelector(\'.portrait-lived\').innerText.length>700"));', '''assert.ok(await run("document.querySelector('.portrait-lived').innerText.length>700"));
    assert.ok(await run("document.querySelector('[data-free-decision-depth]').innerText.length>1400"));
    assert.ok(await run("!document.querySelector('[data-free-decision-depth]').closest('details')"));''')
(dst/'tools/check-free-depth.cjs').write_text(s,encoding='utf-8')
print(dst)
