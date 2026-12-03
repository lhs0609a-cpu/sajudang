"""Export real before/after free readings from isolated source snapshots."""
from pathlib import Path
import os,sys,json,subprocess,re,html
from datetime import date
from html.parser import HTMLParser

class Visible(HTMLParser):
    def __init__(self):super().__init__();self.depth=0;self.parts=[]
    def handle_starttag(self,tag,attrs):
        if tag=='details':self.depth+=1
        if not self.depth and tag in ('p','h2','h3'):self.parts.append('\n\n')
    def handle_endtag(self,tag):
        if tag=='details':self.depth-=1
    def handle_data(self,data):
        if not self.depth:self.parts.append(data)

if len(sys.argv)>1:
    root=Path(sys.argv[1]);sys.path.insert(0,str(root/'services/api'))
    from engine.calendar import build_chart
    from engine.features import build_features
    from engine.report import build_report
    rows=[]
    for y,m,d in [(1993,11,25),(1970,1,14),(1978,7,31),(1984,4,19),(2001,10,5)]:
        f=build_features(build_chart(y,m,d,None,None,'F',False),as_of=date(2026,10,7))
        for concern in ['money','work','love','people','dir','health','real_estate']:
            report=build_report(f,'synthetic-review','pungun','free',concern,extras={'topic':{'choice4':'ready','choice5':'compare'}})
            cut=next(c for c in report['cuts'] if c['id']=='spine_depth')
            body=cut.get('reader_html') or cut['html'];visible=Visible();visible.feed(body)
            text=''.join(visible.parts).strip()
            rows.append(dict(birth=f'{y}-{m:02}-{d:02}',concern=concern,html=body,visible=text,visible_chars=len(re.sub(r'\s+','',text)),audit=report['reading_basis']['interpretation']['personal_portrait']))
    print(json.dumps(rows,ensure_ascii=True));sys.exit()

base=Path(os.environ['LOCALAPPDATA'])
out=base/'sajudang-free-depth-review-20261007'
script=Path(__file__).resolve()
def read(folder):
    result=subprocess.run([sys.executable,'-X','utf8',str(script),str(base/folder)],capture_output=True,text=True,encoding='utf-8',check=True,creationflags=subprocess.CREATE_NO_WINDOW)
    return json.loads(result.stdout)
before=read('sajudang-lived-reading-20261007-r1');after=read('sajudang-free-depth-20261007-r1')
rows=[{'before':a,'after':b} for a,b in zip(before,after)]
stats={'samples':len(rows),'before_visible_min':min(x['visible_chars'] for x in before),'after_visible_min':min(x['visible_chars'] for x in after),'after_visible_max':max(x['visible_chars'] for x in after),'minimum_increase':min(b['visible_chars']-a['visible_chars'] for a,b in zip(before,after)),'scope':'Synthetic charts, Pungun core free chapter, whitespace excluded, closed details excluded; not accuracy or conversion validation.'}
(out/'before-after.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
(out/'content-check.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2),encoding='utf-8')
labels={'money':'돈','work':'일','love':'연애','people':'관계','dir':'진로','health':'생활·휴식','real_estate':'주거'}
options=''.join(f'<option value="{i}">{r["after"]["birth"]} · {labels[r["after"]["concern"]]}</option>' for i,r in enumerate(rows))
data=json.dumps(rows,ensure_ascii=False).replace('</','<\\/')
page='''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>무료 풀이 본문 · 전후 비교</title><style>body{font:17px/1.9 system-ui;background:#111b15;color:#eee6d1;margin:auto;max-width:1400px;padding:28px}h1{line-height:1.4}select{font:inherit;padding:12px;max-width:100%}.grid{display:grid;grid-template-columns:1fr 1fr;gap:24px}article{padding:24px;background:#1b281e;border-radius:16px;min-width:0}pre{font:inherit;white-space:pre-wrap;word-break:keep-all;overflow-wrap:anywhere}a{color:#efd298}@media(max-width:800px){.grid{grid-template-columns:1fr}}</style><h1>무료 풀이에서 실제로 읽히는 내용을 늘렸습니다</h1><p>풍운도령 · 월주 안쪽 기준 10종, 겉으로 보이는 반응 10종, 7개 고민 × 5개 사주 성향의 생활 장면 35종을 추가했습니다. 상세 사례와 써볼 말은 접지 않고 공개합니다.</p><p>출생 정보를 넣어 계산한 합성 사례입니다. 맞춤 선택과 공개 분량을 비교하는 자료이며 실제 개인의 경험이나 결제 전환 검증은 아닙니다. 공백을 제외하고 닫힌 상세 내용은 제외한 글자 수를 표시합니다.</p><select id="sample">'''+options+'''</select><div class="grid"><article><h2>이전</h2><p id="oldcount"></p><pre id="old"></pre></article><article><h2>변경</h2><p id="newcount"></p><pre id="new"></pre></article></div><p><a href="content-check.json">분량 확인</a> · <a href="production-release.json">운영 반영 확인</a></p><script>const rows='''+data+''';function show(){const r=rows[Number(document.querySelector('#sample').value)];document.querySelector('#old').textContent=r.before.visible;document.querySelector('#new').textContent=r.after.visible;document.querySelector('#oldcount').textContent=r.before.visible_chars+'자';document.querySelector('#newcount').textContent=r.after.visible_chars+'자';}document.querySelector('#sample').onchange=show;show();</script></html>'''
page=page.replace('<select id="sample">','<p><b>이번 추가:</b> 상담자 20명의 무료 본문에 환경별 강점·부담, 사주에서 함께 읽은 두 번째 기준, 두 선택 비교, 동의·보류·거절 대응, 적용을 멈출 조건을 추가했습니다. 7개 고민과 저축·시험·투자를 합한 10개 상황을 구분합니다. 아래 비교는 풍운도령의 같은 출생·고민 35건입니다.</p><select id="sample">')
(out/'free-reading-before-after.html').write_text(page,encoding='utf-8')
print(json.dumps(stats,ensure_ascii=True))
