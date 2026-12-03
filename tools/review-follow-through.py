from pathlib import Path
import os,sys,json,subprocess,hashlib
from html import escape
local=Path(os.environ['LOCALAPPDATA'])
dst=local/'sajudang-follow-through-20261007-r1'
out=local/'sajudang-follow-through-review-20261007'
manifest=json.loads((out/'release-manifest.json').read_text(encoding='utf-8'))
manifest['files']['tests/test_concern_links.py']=''
manifest['files']['services/api/engine/personal_portrait.py']=''
manifest['files']={f:hashlib.sha256((dst/f).read_bytes()).hexdigest() for f in manifest['files']}
sys.path.insert(0,str(dst/'services/api'))
from quality_revision import source_fingerprint
manifest['fingerprint']=source_fingerprint(dst)
(out/'release-manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
sampler=Path(__file__).with_name('review-depth-value.py')
def sample(folder):
    result=subprocess.run([sys.executable,'-X','utf8',str(sampler),folder],capture_output=True,text=True,encoding='utf-8',check=True,creationflags=subprocess.CREATE_NO_WINDOW)
    return json.loads(result.stdout)
rows=[dict(before=a,after=b) for a,b in zip(sample(manifest['baseline']),sample(str(dst)))]
assert len(rows)==30
(out/'samples.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
options=''.join(f'<option value="{i}">{escape(str(r["after"]["birth"]))} · {r["after"]["concern"]} · {escape(str(r["after"]["topic"]))}</option>' for i,r in enumerate(rows))
page='''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>무료의 구체성과 유료의 다음 행동 검토</title>
<style>body{max-width:1250px;margin:auto;padding:24px;background:#152019;color:#efe7d7;font:17px/1.9 system-ui}h1,h2,h3{line-height:1.5}select{font:inherit;max-width:100%;padding:10px}.grid{display:grid;grid-template-columns:1fr 1fr;gap:24px}article{background:#213127;padding:24px;margin:20px 0;border-radius:16px;min-width:0;overflow-wrap:anywhere}a{color:#efd298}details{padding:12px;border:1px solid #687655;margin:15px 0}@media(max-width:750px){.grid{grid-template-columns:1fr}}</style>
<h1>무료에서 나의 반복을 읽고, 상세에서 다음 행동을 비교하기</h1>
<p>무료에는 10개 고민별 3가지 배치의 생활 질문을 추가하고, 계산 설명은 펼쳐 읽도록 정리했습니다. 연애 도입은 실제 월지 십성에 따라 10가지 관계 동기로 나눴습니다. 저축의 모든 역할과 사례는 돈을 남기는 맥락으로 맞췄습니다.</p>
<p>상세에는 10개 고민별로 답변·관찰 결과가 달라질 때의 후속 행동 두 가지를 추가했습니다. 후속 사례 자체는 고민별 공통 참고이고, 개인별 우선순위와 근거는 기존 원국 계산으로 선택합니다. 모든 문장이 개인마다 고유하다는 주장은 하지 않습니다.</p>
<select id="sample">'''+options+'''</select> <select id="chapter"><option value="free">무료 본문</option><option value="paid">상세 본문</option></select>
<div class="grid"><article><h2>이전</h2><div id="before"></div></article><article><h2>수정 후</h2><div id="after"></div></article></div>
<p>검증: 합성 사주 30개 출력 전후 비교, 관련 자동 검사, 실제 웹 화면과 격리 API를 연결한 흐름 검사. 실제 고객의 평가·결제 증가·성향 정확도를 입증한 자료는 아닙니다. 기존 문단 수 고정 검사 7개는 이전 배포에서도 실패하여 제외 사실을 기록합니다.</p>
<p><a href="samples.json">30개 원문</a> · <a href="experiment-browser-check.json">화면 검사</a> · <a href="production-release.json">배포 확인</a></p>
<script>const rows='''+json.dumps(rows,ensure_ascii=False).replace('</','<\/')+''';function show(){const r=rows[+document.querySelector('#sample').value],c=document.querySelector('#chapter').value;for(const k of ['before','after'])document.querySelector('#'+k).innerHTML=r[k][c]}document.querySelector('#sample').onchange=show;document.querySelector('#chapter').onchange=show;show()</script></html>'''
(out/'quality-review.html').write_text(page,encoding='utf-8')
print(json.dumps({'cases':len(rows),'fingerprint':manifest['fingerprint']}))
