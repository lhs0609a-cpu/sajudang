"""Freeze reviewed changes over verified v13 without unrelated workspace edits."""
from pathlib import Path
import hashlib,json,os,shutil,sys
root=Path(__file__).resolve().parents[1]
base=Path(os.environ['LOCALAPPDATA'])/'sajudang-context-quality-20261012-r1'
dest=base.parent/'sajudang-chart-sharing-20261012-r3'
out=root/'output/chart-sharing-20261012';out.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(root/'services/api'))
from quality_revision import source_fingerprint,web_fingerprint
assert source_fingerprint(base)=='8b1600b1f85dfbd0059c3b0b7ce3822cdf71857f39ca6e84819de85ea8dc1435'
files=['services/api/'+p for p in ['engine/paid_chart_thesis.py','engine/paid_decision_brief.py','engine/share_card.py','engine/rule_reading.py','routers/share.py','analytics.py']]
files+=['apps/web/'+p for p in ['lib/track.ts','lib/api.ts','components/ReadingShareCard.tsx','components/SharedSentenceCard.tsx','components/FreeReadingDetail.tsx','app/s/[token]/SharedView.tsx','app/s/[token]/page.tsx','app/s/[token]/opengraph-image.tsx','app/globals.css','styles/sharing.css']]
files+=['packages/shared-types/chart.ts']
assert not dest.exists(),'Release snapshots are immutable.'
shutil.copytree(base,dest,ignore=shutil.ignore_patterns('node_modules','.next*','.git','__pycache__','*.pyc','output','var','.pytest_cache','.env*'))
for name in files+['tests/test_chart_thesis_sharing.py']:
 target=dest/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(root/name,target)
assert source_fingerprint(dest)==source_fingerprint(root),'Unaccounted source changes'
(dest/'seed/quality-source-web.json').write_text(json.dumps({'sha256':web_fingerprint(dest)}),encoding='utf-8')
manifest=dict(baseline=str(base),release=str(dest),fingerprint=source_fingerprint(dest),
 files={name:hashlib.sha256((dest/name).read_bytes()).hexdigest() for name in files},
 rollback_api='registry.fly.io/sajudang-api:deployment-01M4QDE8XS0012HWH9873512NG',
 rollback_web='dpl_8VJQfU9A9rGcaCiB8yaKZNXp7mD6',web_changed=True)
(out/'release-manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
print(json.dumps(manifest,indent=2))
