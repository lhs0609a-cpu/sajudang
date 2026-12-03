from pathlib import Path
import os,sys,json,subprocess
from html import escape
root=Path(__file__).resolve().parents[1]
local=Path(os.environ['LOCALAPPDATA'])
dst=local/'sajudang-concern-links-20261007-r1'
out=local/'sajudang-concern-links-review-20261007'
manifest=json.loads((out/'release-manifest.json').read_text(encoding='utf-8'))
def samples(folder):
    r=subprocess.run([sys.executable,'-X','utf8',str(root/'tools/review-free-depth.py'),folder],capture_output=True,text=True,encoding='utf-8',check=True,creationflags=subprocess.CREATE_NO_WINDOW)
    return json.loads(r.stdout)
before=samples(manifest['baseline']);after=samples(str(dst))
rows=[dict(before=a,after=b) for a,b in zip(before,after)]
assert len(rows)==35
(out/'samples.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
sys.path.insert(0,str(dst/'services/api'))
from engine.portrait_concern_links import LINKS,CONCERNS
from engine.calendar import build_chart
from engine.features import build_features
from engine.report import build_report
from datetime import date
f=build_features(build_chart(1993,11,25,None,None,'F',False),as_of=date(2026,10,7))
offers=[]
for c in (*CONCERNS,'health','real_estate'):
    report=build_report(f,'synthetic-offer-review','pungun','free',c)
    offers.append(dict(concern=c,offer=next(x for x in report['locked'] if x['id']=='concern_pattern')))
(out/'offers.json').write_text(json.dumps(offers,ensure_ascii=False,indent=2),encoding='utf-8')
(out/'context-library.json').write_text(json.dumps([dict(pair=pair,scenes=dict(zip(CONCERNS,scenes))) for pair,scenes in LINKS.items()],ensure_ascii=False,indent=2),encoding='utf-8')
options=''.join(f'<option value="{i}">{escape(r["after"]["birth"])} · {escape(r["after"]["concern"])}</option>' for i,r in enumerate(rows))
cards=''.join('<article><h3>'+escape(o['concern'])+'</h3><h4>'+escape(o['offer']['reader_question'])+'</h4>'+o['offer']['reader_teaser']+'<p>'+escape(o['offer']['reader_deliverable'])+'</p></article>' for o in offers)
page='''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>고민에 맞게 이어지는 무료풀이</title><style>body{max-width:1280px;margin:auto;padding:24px;background:#152019;color:#efe7d7;font:17px/1.9 system-ui}h1,h2,h3,h4{line-height:1.5}select{font:inherit;max-width:100%;padding:10px}.grid{display:grid;grid-template-columns:1fr 1fr;gap:24px}article{background:#213127;padding:24px;margin:20px 0;border-radius:16px;min-width:0}pre{white-space:pre-wrap;font:inherit;overflow-wrap:anywhere}a{color:#efd298}@media(max-width:750px){.grid{grid-template-columns:1fr}}</style><h1>사주 조합에서 지금 고민까지, 같은 이야기로 이어지도록</h1><p>20개 조합 × 돈·일·연애·관계·진로의 100개 상황 문단을 작성했습니다. 예를 들어 식상·인성의 연애에서는 초안을 고치는 업무 사례 대신, 상대의 이유를 생각하느라 내 요청을 전하지 못하는 장면을 살핍니다. 배경 성향과 환경 설명은 무료로 펼쳐 읽을 수 있게 분리했습니다.</p><p>실제 출생 정보로 계산한 합성 사례 35건의 전후 비교입니다. 본문이 짧아진 부분은 배경 설명을 접었기 때문이며, 무료에서 유료로 옮긴 내용은 없습니다. 같은 근거에는 같은 문장이 나갈 수 있습니다. 아래 내용은 체감 정확도나 결제 증가의 증거가 아닙니다.</p><select id="sample">'''+options+'''</select><div class="grid"><article><h2>개편 전 · 펼쳐진 본문</h2><pre id="before"></pre></article><article><h2>개편 후 · 펼쳐진 본문</h2><pre id="after"></pre></article></div><h2>유료 안내와 실제 본문 첫 문장</h2>'''+cards+'''<h2>검증과 한계</h2><p>관련 검사 448개 통과. 추가로 실행한 기존 검사 중 상담자 문단 수를 7개로 고정한 검사 7개는 이전 배포본에서도 동일하게 실패했습니다. 해당 기존 오류를 개편 성과로 숨기거나 검사 기준을 바꾸지 않았습니다. 화면 검사는 별도 기록으로 제공합니다. 실결제는 수행하지 않았고 전환율 상승을 주장하지 않습니다.</p><p><a href="context-library.json">100개 상황 문단</a> · <a href="samples.json">전후 원문</a> · <a href="offers.json">유료 안내 원문</a> · <a href="experiment-browser-check.json">화면 검사</a> · <a href="production-release.json">운영 확인</a></p><script>const rows='''+json.dumps(rows,ensure_ascii=False).replace('</','<\/')+''';function show(){const r=rows[+document.querySelector('#sample').value];for(const key of ['before','after'])document.querySelector('#'+key).textContent=r[key].visible}document.querySelector('#sample').onchange=show;show()</script></html>'''
(out/'reading-redesign.html').write_text(page,encoding='utf-8')
(out/'content-check.json').write_text(json.dumps({'synthetic_samples':35,'context_scenes':100,'tests_passed':448,'preexisting_failures':7,'conversion_lift':'not established'},indent=2),encoding='utf-8')
print(json.dumps({'samples':35,'scenes':100,'output':str(out)}))
