from pathlib import Path
import hashlib,json,shutil,sys
root=Path(__file__).resolve().parents[1]
old=json.loads((root/'output/purchase-personal-20261016/release-manifest.json').read_text(encoding='utf-8'))
base=Path(old['release']);dest=base.parent/'sajudang-current-problem-20261016-r1'
sys.path.insert(0,str(root/'services/api'))
from quality_revision import source_fingerprint,web_fingerprint
assert source_fingerprint(base)==old['fingerprint']
files=['services/api/engine/'+n+'.py' for n in ('self_current_problem','self_knowledge','free_portrait_reading','self_knowledge_paid','rule_report','first_reading_teaser','rule_reading')]
files+=['apps/web/lib/current-problem.ts','apps/web/lib/self-response.ts','apps/web/components/CurrentProblemReading.tsx','apps/web/components/SelfKnowledgeReading.tsx','apps/web/components/FreeReadingJourney.tsx']
assert not dest.exists(),dest
shutil.copytree(base,dest,ignore=shutil.ignore_patterns('node_modules','.next*','.git','__pycache__','*.pyc','output','var','.pytest_cache','.env*'))
for name in files:
 target=dest/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(root/name,target)
shutil.copy2(root/'tests/test_current_problem.py',dest/'tests/test_current_problem.py')
(dest/'seed/quality-source-web.json').write_text(json.dumps({'sha256':web_fingerprint(dest)}),encoding='utf-8')
m=dict(baseline=str(base),release=str(dest),fingerprint=source_fingerprint(dest),files={n:hashlib.sha256((dest/n).read_bytes()).hexdigest() for n in files},rollback_api=old['api_image'],rollback_web=old['web_deployment'],web_changed=True,deployed=False)
(root/'output/current-problem-20261016/release-manifest.json').write_text(json.dumps(m,indent=2),encoding='utf-8')
print(json.dumps(m,indent=2))
