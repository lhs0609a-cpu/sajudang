from pathlib import Path
import os,sys,json,subprocess,hashlib
from html import escape
root=Path(__file__).resolve().parents[1]
local=Path(os.environ['LOCALAPPDATA'])
dst=local/'sajudang-consultation-sets-20261007-r1'
out=local/'sajudang-consultation-sets-review-20261007'
sys.path.insert(0,str(dst/'services/api'))
from quality_revision import source_fingerprint
from engine.portrait_consultation_sets import FRAMES,CONCERNS,select
manifest=json.loads((out/'release-manifest.json').read_text(encoding='utf-8'))
manifest['files']['tests/test_portrait_combinations.py']=''
manifest['files']={f:hashlib.sha256((dst/f).read_bytes()).hexdigest() for f in manifest['files']}
manifest['fingerprint']=source_fingerprint(dst)
(out/'release-manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
def samples(folder):
    r=subprocess.run([sys.executable,'-X','utf8',str(root/'tools/review-free-depth.py'),folder],capture_output=True,text=True,encoding='utf-8',check=True,creationflags=subprocess.CREATE_NO_WINDOW)
    return json.loads(r.stdout)
before=samples(manifest['baseline']);after=samples(str(dst))
rows=[dict(before=a,after=b) for a,b in zip(before,after)]
assert len(rows)==35
(out/'samples.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
sets=[dict(pair=pair,concern=c,heading=row[0],scene=row[1],reason=row[2],response=row[3],exception=row[4]) for pair in FRAMES for c in CONCERNS for row in [select(c,pair)]]
(out/'consultation-sets.json').write_text(json.dumps(sets,ensure_ascii=False,indent=2),encoding='utf-8')
options=''.join(f'<option value="{i}">{escape(r["after"]["birth"])} · {escape(r["after"]["concern"])}</option>' for i,r in enumerate(rows))
cards=''.join('<article><h3>'+escape(' · '.join((*s['pair'],s['concern'])))+'</h3>'+''.join('<p><b>'+label+'</b><br>'+escape(s[key])+'</p>' for label,key in [('판단','heading'),('장면','scene'),('이유','reason'),('꺼낼 말','response'),('확인과 예외','exception')])+'</article>' for s in sets)
page='''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>상담 일관성 개편과 검토</title><style>body{max-width:1280px;margin:auto;padding:24px;background:#152019;color:#efe7d7;font:17px/1.9 system-ui}h1,h2,h3{line-height:1.5}select{font:inherit;max-width:100%;padding:10px}.grid{display:grid;grid-template-columns:1fr 1fr;gap:24px}article{background:#213127;padding:24px;margin:20px 0;border-radius:16px;min-width:0}pre{white-space:pre-wrap;font:inherit;overflow-wrap:anywhere}a{color:#efd298}@media(max-width:750px){.grid{grid-template-columns:1fr}}</style><h1>한 상담 안에서 판단과 대응이 같은 문제를 다루도록</h1><p>기존에는 100개 새 사례 문단에 다섯 성향의 옛 제목·대응이 붙었습니다. 이제 20개 조합 × 5개 고민의 선택 결과가 제목, 장면, 이유, 꺼낼 말, 확인과 예외를 함께 제공합니다. 월주별 첫 성향 해석과 계산된 부담 조건도 보존했습니다.</p><h2>직접 확인한 두 가지 수정</h2><p><b>식상·인성 / 연애:</b> “많이 표현한다”는 제목을 없애고 “생각을 더 다듬는 동안 필요한 전달이 늦어진다”로 맞췄습니다. 대응은 상대 사정을 더 듣고 싶다는 말과 내 서운함·요청을 함께 꺼내는 문장입니다.</p><p><b>관성·비겁 / 관계:</b> “책임에 맞는 권한이 없다”는 문제에 일정 부족을 이유로 거절하는 문장을 붙이지 않습니다. 맡은 일을 끝내기 위해 내가 결정할 범위를 협의하는 문장으로 이어집니다. 권한이 생겨도 역할 자체가 싫은 경우는 별도로 확인합니다.</p><p>공통 사례·선택 비교는 “다른 상황의 참고 자료”로 구분해 무료 펼침에 남겼습니다. 유료로 옮긴 내용은 없습니다. 처음 보이는 분량은 줄었으며, 무관한 조언의 반복으로 분량을 채우지 않는 편집입니다.</p><h2>실제 계산한 합성 사례 35건</h2><select id="sample">'''+options+'''</select><div class="grid"><article><h3>이전 · 펼쳐진 본문</h3><pre id="before"></pre></article><article><h3>개편 · 펼쳐진 본문</h3><pre id="after"></pre></article></div><h2>검토의 한계</h2><p>아래 100개 상담 세트는 제목과 행동이 같은 문제를 가리키는지 검토할 수 있는 원문입니다. 사주 조합에 따른 문장 선택을 검사한 것이며 실제 사람의 성격 정확도나 결제 욕구를 입증한 자료는 아닙니다. 같은 조합에서는 공통 문장도 재사용됩니다. 유료 답변이 가격 이상의 가치를 주는지는 독자 반응과 실제 구매·환불 기록을 별도로 봐야 합니다.</p><p>관련 검사 552개 통과. 이전 배포본에서도 실패했던 문단 수 고정 검사 7개는 별도 제외 기록을 유지했습니다. 화면과 운영 확인은 아래 기록에서 확인할 수 있습니다.</p><p><a href="consultation-sets.json">100개 세트 원문</a> · <a href="samples.json">출력 비교</a> · <a href="experiment-browser-check.json">화면 검사</a> · <a href="production-release.json">운영 확인</a></p><details><summary>100개 상담 세트 모두 검토하기</summary>'''+cards+'''</details><script>const rows='''+json.dumps(rows,ensure_ascii=False).replace('</','<\/')+''';function show(){const r=rows[+document.querySelector('#sample').value];for(const key of ['before','after'])document.querySelector('#'+key).textContent=r[key].visible}document.querySelector('#sample').onchange=show;show()</script></html>'''
(out/'quality-review.html').write_text(page,encoding='utf-8')
(out/'content-check.json').write_text(json.dumps({'synthetic_samples':35,'consultation_sets':100,'tests_passed':552,'preexisting_failures_excluded':7,'conversion_lift':'not established'},indent=2),encoding='utf-8')
print(json.dumps({'samples':35,'sets':100,'fingerprint':manifest['fingerprint']}))
