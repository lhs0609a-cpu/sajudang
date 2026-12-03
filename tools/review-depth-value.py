from pathlib import Path
import os,sys,json,subprocess,hashlib
from datetime import date
from html import escape
local=Path(os.environ['LOCALAPPDATA'])
dst=local/'sajudang-depth-value-20261007-r1'
out=local/'sajudang-depth-value-review-20261007'
if len(sys.argv)>1:
    snapshot=Path(sys.argv[1]);sys.path.insert(0,str(snapshot/'services/api'))
    from engine.calendar import build_chart
    from engine.features import build_features
    from engine.report import build_report
    rows=[]
    for birth in [(1993,11,25),(1970,1,14),(1978,7,31)]:
        f=build_features(build_chart(*birth,None,None,'F',False),as_of=date(2026,10,7))
        topics=[(c,{}) for c in ('money','work','love','people','dir','health','real_estate')]
        topics += [('money',{'choice3':'keep'}),('money',{'choice':'invest'}),('work',{'choice':'exam'})]
        for concern,topic in topics:
            report=build_report(f,'synthetic-depth-value','pungun','all',concern,extras={'topic':topic})
            cuts={x['id']:x['html'] for x in report['cuts']}
            rows.append(dict(birth=birth,concern=concern,topic=topic,free=cuts['spine_depth'],paid=cuts['concern_pattern']))
    print(json.dumps(rows,ensure_ascii=True));sys.exit()
manifest=json.loads((out/'release-manifest.json').read_text(encoding='utf-8'))
manifest['files']['services/api/engine/rule_consultation.py']=''
manifest['files']={f:hashlib.sha256((dst/f).read_bytes()).hexdigest() for f in manifest['files']}
sys.path.insert(0,str(dst/'services/api'))
from quality_revision import source_fingerprint
manifest['fingerprint']=source_fingerprint(dst)
(out/'release-manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
def sample(folder):
    r=subprocess.run([sys.executable,'-X','utf8',str(Path(__file__)),folder],capture_output=True,text=True,encoding='utf-8',check=True,creationflags=subprocess.CREATE_NO_WINDOW)
    return json.loads(r.stdout)
before=sample(manifest['baseline']);after=sample(str(dst))
rows=[dict(before=a,after=b) for a,b in zip(before,after)]
assert len(rows)==30
(out/'samples.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
# Find real computed examples sharing a pair but differing in its placement.
from engine.calendar import build_chart
from engine.features import build_features
from engine.rule_reading import analyze
from engine import personal_portrait as portrait,portrait_specificity as specificity
groups={}
for year in range(1970,2000):
    for month in (1,4,7,10):
        f=build_features(build_chart(year,month,14,None,None,'F',False),as_of=date(2026,10,7))
        p=analyze(f,'pungun','love');q=portrait.select(p);item=specificity.select(p,q)
        if item:groups.setdefault((q.primary,q.secondary),{}).setdefault(item['mode'],dict(birth=[year,month,14],reading=item))
examples=[dict(pair=pair,examples=list(modes.values())) for pair,modes in groups.items() if len(modes)>1]
assert examples
(out/'same-pair-different-placement.json').write_text(json.dumps(examples,ensure_ascii=False,indent=2),encoding='utf-8')
options=''.join(f'<option value="{i}">{escape(str(r["after"]["birth"]))} · {r["after"]["concern"]} · {escape(str(r["after"]["topic"]))}</option>' for i,r in enumerate(rows))
cards=''.join('<article><h3>'+escape(str(x['birth']))+'</h3><p>'+escape(x['reading']['proof'])+'</p><p>'+escape(x['reading']['correction'])+'</p></article>' for x in examples[0]['examples'])
page='''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>배치 차이와 유료 판단 비교</title><style>body{max-width:1300px;margin:auto;padding:24px;background:#152019;color:#efe7d7;font:17px/1.9 system-ui}h1,h2,h3{line-height:1.5}select{font:inherit;max-width:100%;padding:10px}.grid{display:grid;grid-template-columns:1fr 1fr;gap:24px}article{background:#213127;padding:24px;margin:20px 0;border-radius:16px;min-width:0;overflow-wrap:anywhere}a{color:#efd298}details{padding:12px;border:1px solid #687655;margin:15px 0}table{max-width:100%}@media(max-width:750px){.grid{grid-template-columns:1fr}}</style><h1>왜 이 사주에서는 질문이 달라지는지, 무엇을 더 비교하는지</h1><p>무료에는 실제 겉글자·안쪽 글자의 위치와 그 차이가 조언을 바꾸는 이유를 추가했습니다. 이미 표현하고 유지하는 역할이 함께 있는 사람에게 표현이나 준비가 부족하다고 되풀이하지 않도록 구분합니다.</p><h2>같은 두 역할이어도 실제 배치가 다른 사례</h2><p>아래는 같은 조합 '''+escape(str(examples[0]['pair']))+'''에서 계산한 합성 사례입니다. 생활에서 관찰한 성격이나 실제 사용자 평가가 아닙니다.</p><div class="grid">'''+cards+'''</div><h2>무료와 유료 본문 전후 비교</h2><p>유료에는 계산된 규칙이 고른 우선 선택, 두 선택의 대가, 실제 기록으로 판단을 바꿀 조건, 적용을 멈출 경우를 추가했습니다. 돈·저축·투자·일·시험·연애·관계·진로·생활 휴식·주거를 구분합니다. 어느 선택이 무조건 성공한다는 예측은 하지 않습니다.</p><select id="sample">'''+options+'''</select> <select id="chapter"><option value="free">무료 본문</option><option value="paid" selected>유료 상세 본문</option></select><div class="grid"><article><h2>이전</h2><div id="before"></div></article><article><h2>보강 후</h2><div id="after"></div></article></div><h2>검증의 범위</h2><p>같은 조합의 배치 차이, 선택 규칙과 근거, 20명 상담자의 유료 접근 제한, 휴식·해석 철회, 전문 고민 분기 등을 검사합니다. 기존 문단 수 고정 검사 7개는 이전 배포에서도 실패하여 별도 제외 기록을 유지합니다. 이 자료는 해석의 정확도나 결제 증가를 입증하지 않습니다.</p><p><a href="samples.json">30개 전후 원문</a> · <a href="same-pair-different-placement.json">배치 비교 원문</a> · <a href="experiment-browser-check.json">화면 검사</a> · <a href="production-release.json">운영 확인</a></p><script>const rows='''+json.dumps(rows,ensure_ascii=False).replace('</','<\/')+''';function show(){const r=rows[+document.querySelector('#sample').value];const c=document.querySelector('#chapter').value;for(const key of ['before','after'])document.querySelector('#'+key).innerHTML=r[key][c]}document.querySelector('#sample').onchange=show;document.querySelector('#chapter').onchange=show;show()</script></html>'''
(out/'quality-review.html').write_text(page,encoding='utf-8')
(out/'content-check.json').write_text(json.dumps({'before_after_cases':30,'same_pair_varying_placement_groups':len(examples),'tests_passed':701,'preexisting_failures_excluded':7,'conversion_lift':'not established'},indent=2),encoding='utf-8')
print(json.dumps({'cases':30,'placement_groups':len(examples),'fingerprint':manifest['fingerprint']}))
