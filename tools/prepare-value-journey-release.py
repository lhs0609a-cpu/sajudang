"""Freeze the reviewed journey changes over the last deployed source."""
from pathlib import Path
import os, shutil, json, hashlib, sys
root=Path(__file__).resolve().parents[1]
base=Path(os.environ['LOCALAPPDATA'])/'sajudang-month-reading-20261006-r1'
dst=base.parent/'sajudang-value-journey-20261007-r1'
out=base.parent/'sajudang-value-journey-review-20261007'
files=['apps/web/'+p for p in [
 'lib/reading-notes.ts','lib/reading-intent.ts','lib/reading-journey.ts',
 'components/ReadingNotebook.tsx','components/ReadingPromise.tsx','components/ReaderSuggestions.tsx',
 'components/FreeReadingJourney.tsx','components/InlinePaidReading.tsx','components/CheckoutReveal.tsx','components/EntryArt.tsx',
 'app/page.tsx','app/lobby/page.tsx','app/pay/page.tsx','app/report/[id]/page.tsx','app/me/page.tsx','app/summary/page.tsx','styles/plain-reading.css']]
shutil.copytree(base,dst,ignore=shutil.ignore_patterns('node_modules','.next*','.git','__pycache__','*.pyc','output'))
for f in files+['tools/test-reading-notes.cjs','tools/check-checkout-flow.cjs','tools/serve-free-consultation-review.py']:
 (dst/f).parent.mkdir(parents=True,exist_ok=True)
 shutil.copy2(root/f,dst/f)
sys.path.insert(0,str(dst/'services/api'))
from quality_revision import web_fingerprint,source_fingerprint
(dst/'seed/quality-source-web.json').write_text(json.dumps({'sha256':web_fingerprint(dst)}),encoding='utf-8')
out.mkdir(exist_ok=True)
for f in ['samples.json','compare.html']:
 shutil.copy2(base.parent/'sajudang-month-review-20261006'/f,out/f)
manifest={'baseline':str(base),'release':str(dst),'fingerprint':source_fingerprint(dst),'files':{f:hashlib.sha256((dst/f).read_bytes()).hexdigest() for f in files}}
(out/'release-manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
print(json.dumps({'release':str(dst),'review':str(out),'fingerprint':manifest['fingerprint']}))
