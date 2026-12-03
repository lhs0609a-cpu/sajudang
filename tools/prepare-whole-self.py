from pathlib import Path
import hashlib,json,os,shutil,sys
root=Path(__file__).resolve().parents[1]
old=json.loads((root/'output/responsive-self-20261013/release-manifest.json').read_text())
base=Path(old['release']);dest=base.parent/'sajudang-whole-self-20261013-r1'
out=root/'output/whole-self-20261013';out.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(root/'services/api'))
from quality_revision import source_fingerprint,web_fingerprint
assert source_fingerprint(base)==old['fingerprint']
files=['services/api/engine/'+n for n in ['self_knowledge_story.py','self_knowledge_mbti.py','self_knowledge.py','free_portrait_reading.py','first_reading_teaser.py','rule_reading.py','rule_consultation.py','rule_report.py']]
files+=['services/api/routers/hook.py']
files+=['apps/web/'+n for n in ['components/MbtiChoice.tsx','components/SelfKnowledgeChapters.tsx','components/SelfKnowledgeReading.tsx','components/FreeReadingDetail.tsx','components/FreeReadingAnchors.tsx','components/FreeReadingJourney.tsx','lib/reading-intent.ts','app/page.tsx','app/pay/page.tsx','styles/reading-priority.css']]
assert not dest.exists()
shutil.copytree(base,dest,ignore=shutil.ignore_patterns('node_modules','.next*','.git','__pycache__','*.pyc','output','var','.pytest_cache','.env*'))
for name in files+['tests/test_complete_first_reading.py','tests/test_free_portrait_reading.py','tests/test_whole_self_reading.py']:
    target=dest/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(root/name,target)
fingerprint=source_fingerprint(dest)
assert fingerprint==source_fingerprint(root),'Unaccounted source changes'
(dest/'seed/quality-source-web.json').write_text(json.dumps({'sha256':web_fingerprint(dest)}),encoding='utf-8')
m=dict(baseline=str(base),release=str(dest),fingerprint=fingerprint,files={n:hashlib.sha256((dest/n).read_bytes()).hexdigest() for n in files},rollback_api=old['api_image'],rollback_web=old['web_deployment'],web_changed=True)
(out/'release-manifest.json').write_text(json.dumps(m,indent=2),encoding='utf-8');print(json.dumps(m,indent=2))
