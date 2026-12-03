from pathlib import Path
import hashlib,json,shutil,sys
root=Path(__file__).resolve().parents[1]
old=json.loads((root/'output/whole-self-20261013/release-manifest.json').read_text(encoding='utf-8'))
base=Path(old['release']);dest=base.parent/'sajudang-integrated-self-20261013-r4'
out=root/'output/integrated-self-20261013';out.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(root/'services/api'))
from quality_revision import source_fingerprint,web_fingerprint
assert source_fingerprint(base)==old['fingerprint']
files=['services/api/engine/'+n+'.py' for n in ['self_knowledge_narrative','self_knowledge_disclosures','self_knowledge_continuation','self_knowledge','free_portrait_reading','first_reading_teaser','rule_reading','rule_report']]
files+=['apps/web/'+n for n in ['components/IntegratedSelfKnowledgeChapters.tsx','components/SelfKnowledgeChapters.tsx','components/SelfKnowledgeReading.tsx','components/FreeReadingJourney.tsx','lib/self-response.ts','lib/api.ts','styles/reading-priority.css']]
assert not dest.exists()
shutil.copytree(base,dest,ignore=shutil.ignore_patterns('node_modules','.next*','.git','__pycache__','*.pyc','output','var','.pytest_cache','.env*'))
for name in files+['tests/test_integrated_self_reading.py','tests/test_paid_signature.py']:
    target=dest/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(root/name,target)
fingerprint=source_fingerprint(dest)
assert fingerprint==source_fingerprint(root),'Unaccounted source changes'
(dest/'seed/quality-source-web.json').write_text(json.dumps({'sha256':web_fingerprint(dest)}),encoding='utf-8')
m=dict(baseline=str(base),release=str(dest),fingerprint=fingerprint,files={n:hashlib.sha256((dest/n).read_bytes()).hexdigest() for n in files},rollback_api=old['api_image'],rollback_web=old['web_deployment'],web_changed=True)
(out/'release-manifest.json').write_text(json.dumps(m,indent=2),encoding='utf-8');print(json.dumps(m,indent=2))
