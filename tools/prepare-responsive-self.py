from pathlib import Path
import hashlib,json,os,shutil,sys
root=Path(__file__).resolve().parents[1]
old=json.loads((root/'output/self-knowledge-20261013/release-manifest.json').read_text())
base=Path(old['release']);dest=base.parent/'sajudang-responsive-self-20261013-r1'
out=root/'output/responsive-self-20261013';out.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(root/'services/api'))
from quality_revision import source_fingerprint,web_fingerprint
assert source_fingerprint(base)==old['fingerprint']
files=['services/api/engine/'+n for n in ['self_knowledge_depth.py','self_knowledge.py','free_portrait_reading.py','first_reading_teaser.py','rule_reading.py','character_speech.py','rule_speech.py']]
files+=['apps/web/'+n for n in ['components/SelfKnowledgeReading.tsx','components/FreeReadingJourney.tsx','styles/reading-priority.css']]
assert not dest.exists()
shutil.copytree(base,dest,ignore=shutil.ignore_patterns('node_modules','.next*','.git','__pycache__','*.pyc','output','var','.pytest_cache','.env*'))
for name in files+['tests/test_complete_first_reading.py','tests/test_free_portrait_reading.py','tests/test_free_reading_brief.py']:
    target=dest/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(root/name,target)
fingerprint=source_fingerprint(dest)
assert fingerprint==source_fingerprint(root),'Unaccounted source changes'
(dest/'seed/quality-source-web.json').write_text(json.dumps({'sha256':web_fingerprint(dest)}),encoding='utf-8')
m=dict(baseline=str(base),release=str(dest),fingerprint=fingerprint,files={n:hashlib.sha256((dest/n).read_bytes()).hexdigest() for n in files},rollback_api=old['api_image'],rollback_web=old['web_deployment'],web_changed=True)
(out/'release-manifest.json').write_text(json.dumps(m,indent=2),encoding='utf-8');print(json.dumps(m,indent=2))
