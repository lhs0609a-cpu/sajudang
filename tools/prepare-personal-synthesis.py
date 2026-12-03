from pathlib import Path
import hashlib,json,shutil,sys
root=Path(__file__).resolve().parents[1]
old=json.loads((root/'output/reason-depth-20261013/release-manifest.json').read_text(encoding='utf-8'))
base=Path(old['release']);dest=base.parent/'sajudang-personal-synthesis-20261014-r1'
out=root/'output/personal-synthesis-20261014';out.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(root/'services/api'))
from quality_revision import source_fingerprint,web_fingerprint
assert source_fingerprint(base)==old['fingerprint']
names=['self_knowledge_synthesis','self_knowledge_paid','self_knowledge_branches','self_knowledge_narrative',
       'first_reading_teaser','rule_reading','rule_report','rule_chapters','paid_natal_depth']
files=['services/api/engine/'+n+'.py' for n in names]
assert not dest.exists(),dest
shutil.copytree(base,dest,ignore=shutil.ignore_patterns('node_modules','.next*','.git','__pycache__','*.pyc','output','var','.pytest_cache','.env*'))
for name in files+['tests/test_personal_synthesis.py']:
    target=dest/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(root/name,target)
fingerprint=source_fingerprint(dest)
assert fingerprint==source_fingerprint(root),'Unaccounted source changes'
assert web_fingerprint(dest)==web_fingerprint(base),'Web was not changed'
(dest/'seed/quality-source-web.json').write_text(json.dumps({'sha256':web_fingerprint(dest)}),encoding='utf-8')
m=dict(baseline=str(base),release=str(dest),fingerprint=fingerprint,
       files={n:hashlib.sha256((dest/n).read_bytes()).hexdigest() for n in files},
       rollback_api=old['api_image'],web_deployment=old['web_deployment'],web_changed=False)
(out/'release-manifest.json').write_text(json.dumps(m,indent=2),encoding='utf-8')
print(json.dumps(m,indent=2))
