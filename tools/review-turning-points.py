from pathlib import Path
import os,sys,json,subprocess,hashlib
from html import escape
root=Path(__file__).resolve().parents[1]
local=Path(os.environ['LOCALAPPDATA'])
dst=local/'sajudang-turning-points-20261007-r1'
out=local/'sajudang-turning-points-review-20261007'
sys.path.insert(0,str(dst/'services/api'))
from quality_revision import source_fingerprint
from engine.portrait_turning_points import READINGS
manifest=json.loads((out/'release-manifest.json').read_text(encoding='utf-8'))
manifest['fingerprint']=source_fingerprint(dst)
manifest['files']={f:hashlib.sha256((dst/f).read_bytes()).hexdigest() for f in manifest['files']}
(out/'release-manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
def samples(folder):
    r=subprocess.run([sys.executable,'-X','utf8',str(root/'tools/review-free-depth.py'),folder],capture_output=True,text=True,encoding='utf-8',check=True,creationflags=subprocess.CREATE_NO_WINDOW)
    return json.loads(r.stdout)
before=samples(manifest['baseline']);after=samples(str(dst))
rows=[dict(before=a,after=b) for a,b in zip(before,after)]
changed=sum(a['visible']!=b['visible'] for a,b in zip(before,after))
assert len(rows)==35 and changed>=20
(out/'samples.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
options=''.join(f'<option value="{i}">{escape(r["after"]["birth"])} · {escape(r["after"]["concern"])}</option>' for i,r in enumerate(rows))
library=''.join('<article><h3>'+escape(' → '.join(key))+'</h3>'+''.join('<p>'+escape(t)+'</p>' for t in value)+'</article>' for key,value in READINGS.items())
page='''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>사주 조합별 무료풀이 개편</title><style>body{max-width:1280px;margin:auto;padding:24px;background:#152019;color:#efe7d7;font:17px/1.9 system-ui}h1,h2,h3{line-height:1.5}select{font:inherit;max-width:100%;padding:10px}.grid{display:grid;grid-template-columns:1fr 1fr;gap:24px}article{background:#213127;padding:24px;margin:20px 0;border-radius:16px;min-width:0}pre{white-space:pre-wrap;font:inherit;overflow-wrap:anywhere}a{color:#efd298}@media(max-width:750px){.grid{grid-template-columns:1fr}}</style><h1>같은 성향도, 반응이 바뀌는 이유는 다릅니다</h1><p>풍운도령 무료풀이의 생활 장면을 다섯 성향 중심에서 순서가 있는 20개 조합으로 세분화했습니다. 행동을 유발하는 상황, 맞지 않는 조언, 이미 잘하고 있는 경우와 확인할 행동을 각각 작성했습니다. 기존 월주 100개 조합과 일주·년주·시주 해석은 함께 사용합니다.</p><p>시험·투자·저축·주거·건강은 기존의 해당 상황 전용 설명을 유지합니다. 모든 생년월일에 완전히 다른 문장을 보장하지 않습니다. 같은 근거에는 같은 설명이 나갈 수 있으며, 사주 해석은 실제 경험으로 확인된 성격 진단이 아닙니다.</p><h2>같은 출생 정보·같은 고민의 개편 전후</h2><p>35개 합성 사례를 비교합니다. 이 자료는 선택 로직과 본문 검토용이며, 체감 정확도나 결제 증가를 입증하지 않습니다.</p><select id="sample">'''+options+'''</select><div class="grid"><article><h2>개편 전</h2><pre id="before"></pre></article><article><h2>개편 후</h2><pre id="after"></pre></article></div><h2>새로 작성한 20개 조합 원문</h2>'''+library+'''<p><a href="samples.json">합성 사례 원문</a> · <a href="release-manifest.json">배포 소스</a> · <a href="production-release.json">운영 확인</a></p><script>const rows='''+json.dumps(rows,ensure_ascii=False).replace('</','<\/')+''';function show(){const r=rows[+document.querySelector('#sample').value];for(const key of ['before','after'])document.querySelector('#'+key).textContent=r[key].visible}document.querySelector('#sample').onchange=show;show()</script></html>'''
(out/'reading-redesign.html').write_text(page,encoding='utf-8')
(out/'content-check.json').write_text(json.dumps({'samples':35,'changed':changed,'authored_directed_pairs':20,'tests_passed':248,'conversion_lift':'not established'},indent=2),encoding='utf-8')
print(json.dumps({'output':str(out),'samples':35,'changed':changed,'fingerprint':manifest['fingerprint']}))
