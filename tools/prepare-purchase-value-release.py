from pathlib import Path
import hashlib,json,shutil,sys
root=Path(__file__).resolve().parents[1]
old=json.loads((root/'output/personal-synthesis-20261014/release-manifest.json').read_text(encoding='utf-8'))
base=Path(old['release']);dest=base.parent/'sajudang-purchase-value-20261016-r1'
sys.path.insert(0,str(root/'services/api'))
from quality_revision import source_fingerprint,web_fingerprint
assert source_fingerprint(base)==old['fingerprint']
names=['self_knowledge','self_knowledge_application','self_recognition','self_decision_cases','self_knowledge_narrative','self_knowledge_paid','first_reading_teaser','rule_reading','rule_report','free_portrait_reading']
files=['services/api/engine/'+n+'.py' for n in names]
files+=['apps/web/components/'+n+'.tsx' for n in ['PersonalReadingMap','SelfRecognitionCheck','SelfKnowledgeReading','IntegratedSelfKnowledgeChapters','FreeReadingJourney']]
files+=['apps/web/lib/self-recognition.ts','apps/web/lib/self-response.ts','apps/web/styles/reading-priority.css']
assert not dest.exists(),dest
shutil.copytree(base,dest,ignore=shutil.ignore_patterns('node_modules','.next*','.git','__pycache__','*.pyc','output','var','.pytest_cache','.env*'))
for name in files:
    target=dest/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(root/name,target)
for name in root.glob('tests/test_*.py'):
    shutil.copy2(name,dest/'tests'/name.name)
(dest/'seed/quality-source-web.json').write_text(json.dumps({'sha256':web_fingerprint(dest)}),encoding='utf-8')
m=dict(baseline=str(base),release=str(dest),fingerprint=source_fingerprint(dest),files={n:hashlib.sha256((dest/n).read_bytes()).hexdigest() for n in files},rollback_api=old['api_image'],rollback_web=old['web_deployment'],deployed=False)
(root/'output/purchase-value-20261016/release-manifest.json').write_text(json.dumps(m,indent=2),encoding='utf-8')
print(json.dumps(m,indent=2))
