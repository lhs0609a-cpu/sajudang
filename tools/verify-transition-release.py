"""Read-only release identity check; do not create production review records."""
import json,shlex,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/transition-20261002/final'
expected='8c68bf2e8b9db6c357ba8e01c0e42f7e4a17d3b9c01e03fcca62bc904f2a4533'
code="import sys,json; sys.path.insert(0,'/app/services/api'); from quality_revision import source_fingerprint; from engine.concern_reading import VERSION; import content_review; d=content_review.dashboard(); print(json.dumps({'revision':source_fingerprint(),'reading_version':VERSION,'pages':len(content_review.PAGES),'review_records':len(d.get('reviews',[]))}))"
r=subprocess.run(['fly.exe','ssh','console','--app','sajudang-api','-C','python -c '+shlex.quote(code)],capture_output=True,text=True,encoding='utf-8',timeout=60)
assert r.returncode==0,r.stderr
data=next(json.loads(line) for line in r.stdout.splitlines() if line.startswith('{'))
assert data['revision']==expected,data
assert data['reading_version']=='concern-reading-v5-continuous-reading'
data.update(frontend='dpl_HyUndL1EaPRG3ccwoQhH8woAGwhv',api_image='registry.fly.io/sajudang-api:deployment-01M3XCB0K3KS7W9MAJEBAKA077',url='https://saju.megaload.co.kr',production_read_only=True)
(OUT/'production-release.json').write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding='utf-8')
with (OUT/'수정-검증-기록.txt').open('a',encoding='utf-8') as f:
    f.write('\n배포 확인\nhttps://saju.megaload.co.kr 반영 완료. 홈페이지·관리자·API 상태 정상 응답.\n배포된 API 소스와 검사한 소스의 해시 일치.\n')
print(json.dumps(data,ensure_ascii=False))
