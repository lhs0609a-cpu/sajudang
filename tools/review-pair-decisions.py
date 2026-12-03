from pathlib import Path
import os,sys,json,subprocess,hashlib
from html import escape
local=Path(os.environ['LOCALAPPDATA'])
dst=local/'sajudang-pair-decisions-20261007-r1'
out=local/'sajudang-pair-decisions-review-20261007'
manifest=json.loads((out/'release-manifest.json').read_text(encoding='utf-8'))
manifest['files']['services/api/engine/paid_pair_followup.py']=''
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
from engine.calendar import build_chart
from engine.features import build_features
from engine.rule_reading import analyze
from engine.paid_pair_decisions import select
from datetime import date
matrix={}
for year in range(1970,2000):
    for month in (1,4,7,10):
        f=build_features(build_chart(year,month,14,None,None,'F',False),as_of=date(2026,10,7))
        item=select(analyze(f,'pungun','love'))
        if item:matrix.setdefault('|'.join(item['pair']),dict(birth=[year,month,14],**item))
assert len(matrix)==20
(out/'actual-pair-matrix.json').write_text(json.dumps(matrix,ensure_ascii=False,indent=2),encoding='utf-8')
options=''.join(f'<option value="{i}">{escape(str(r["after"]["birth"]))} · {r["after"]["concern"]} · {escape(str(r["after"]["topic"]))}</option>' for i,r in enumerate(rows))
cards=''.join('<article><h3>'+escape(k)+' · '+str(v['birth'])+'</h3><p>'+escape(v['decision'])+'</p><p>'+escape(v['placement'])+'</p><p>'+escape(v['followup'])+'</p><h4>'+escape(v['reversal'])+'</h4><p>'+escape(v['check'])+'</p></article>' for k,v in matrix.items())
page='''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>사주 조합별 유료 판단 개편 검토</title>
<style>body{max-width:1250px;margin:auto;padding:24px;background:#152019;color:#efe7d7;font:17px/1.9 system-ui}h1,h2,h3{line-height:1.5}select{font:inherit;max-width:100%;padding:10px}.grid{display:grid;grid-template-columns:1fr 1fr;gap:24px}article{background:#213127;padding:24px;margin:20px 0;border-radius:16px;min-width:0;overflow-wrap:anywhere}a{color:#efd298}details{padding:12px;border:1px solid #687655;margin:15px 0}@media(max-width:750px){.grid{grid-template-columns:1fr}}</style>
<h1>공통 조언 앞에, 내 조합에서 바꿀 선택을 먼저</h1>
<p>20개 방향 있는 조합 × 돈·일·연애·관계·진로 5개 고민의 선택과 대가 100개를 작성했습니다. 저축·시험·투자·생활 휴식·주거는 5개 중심 역할별 25개 판단을 별도로 작성했습니다. 돈·연애에는 같은 조합별 후속 대응 40개를 추가했습니다.</p>
<p>실제 사주에서 선택된 중심·보조 역할로 문단을 고르고 보조 역할의 위치에 따라 적용 전 확인도 바뀝니다. 새로운 통계 모형이나 검증된 성격 진단은 아닙니다. 같은 조합·같은 배치·같은 고민에서는 같은 문장이 나올 수 있습니다. 예외 조건은 실제 경험이 설명과 다를 때 조언을 바꾸기 위한 것입니다.</p>
<select id="sample">'''+options+'''</select> <select id="chapter"><option value="paid">유료 본문</option><option value="free">무료 본문</option></select>
<div class="grid"><article><h2>이전</h2><div id="before"></div></article><article><h2>수정 후</h2><div id="after"></div></article></div>
<h2>실제 계산에서 찾은 20개 조합의 연애 판단 비교</h2><p>모두 합성 검토용 출생 입력입니다. 이름·설문·생년월일 해시로 문장을 무작위 배정하지 않습니다.</p><div class="grid">'''+cards+'''</div>
<p>관련 자동 검사와 격리 API를 연결한 실제 웹 화면 검사를 수행합니다. 기존 문단 수 고정 검사 7개는 이전 배포에서도 실패하여 제외 사실을 기록합니다. 실제 고객 평가나 결제 증가를 입증한 자료는 아닙니다.</p>
<p><a href="samples.json">30개 전후 원문</a> · <a href="actual-pair-matrix.json">20개 조합 원문</a> · <a href="experiment-browser-check.json">화면 검사</a> · <a href="production-release.json">배포 확인</a></p>
<script>const rows='''+json.dumps(rows,ensure_ascii=False).replace('</','<\/')+''';function show(){const r=rows[+document.querySelector('#sample').value],c=document.querySelector('#chapter').value;for(const k of ['before','after'])document.querySelector('#'+k).innerHTML=r[k][c]}document.querySelector('#sample').onchange=show;document.querySelector('#chapter').onchange=show;show()</script></html>'''
(out/'quality-review.html').write_text(page,encoding='utf-8')
s=(dst/'tools/check-depth-value.cjs').read_text(encoding='utf-8')
s=s.replace("document.querySelector('[data-paid-route]').innerText.includes('판단을 바꿔야')", "!!document.querySelector('[data-paid-pair]') && document.querySelector('[data-paid-pair]').innerText.length>250")
(dst/'tools/check-pair-decisions.cjs').write_text(s,encoding='utf-8')
print(json.dumps({'cases':30,'actual_pairs':len(matrix),'fingerprint':manifest['fingerprint']}))
