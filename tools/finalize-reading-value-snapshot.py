"""Verify the selected source files without rescanning unrelated workspace files."""
import hashlib,json,os,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
DEST=Path(os.environ['LOCALAPPDATA'])/'sajudang-reading-value-20261006'
sys.path.insert(0,str(DEST/'services/api'))
from quality_revision import source_fingerprint
changed=['services/api/engine/'+name+'.py' for name in ('first_reading_teaser','teaser_story','free_reading_cases','rule_consultation','rule_perspective','rule_journey','rule_report')]
changed+=['apps/web/components/'+name+'.tsx' for name in ('HookSegments','FreeReadingDetail','FreeReadingJourney')]
changed+=['apps/web/styles/plain-reading.css']
hashes={}
for name in changed:
    hashes[name]=hashlib.sha256((DEST/name).read_bytes()).hexdigest()
    assert hashes[name]==hashlib.sha256((ROOT/name).read_bytes()).hexdigest(),name
manifest=dict(directory=str(DEST),revision=source_fingerprint(DEST),files=hashes,
    previous_web='dpl_4DM7kGiMvdRjJ14uYn8BJfBnnVTm',previous_api_image='registry.fly.io/sajudang-api:deployment-01M47X4RPES5G6K6P1SQ3WFYXH',
    verification='Verified production baseline plus exact hashes of the eleven reviewed source files')
(ROOT/'output/reading-value-20261006/release-manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
print(json.dumps(dict(revision=manifest['revision'],files=len(hashes))))
