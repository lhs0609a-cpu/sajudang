"""Implementation strategy, measurable comparison and an offline before/after reader."""
from pathlib import Path
from html import escape
import csv,json,xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'output/personal-synthesis-20261014'
OLD=ROOT/'output/quality-100-20261014'
before=json.loads((OLD/'samples.json').read_text(encoding='utf-8'))
after=json.loads((OUT/'samples.json').read_text(encoding='utf-8'))
bm=json.loads((OLD/'measurements.json').read_text(encoding='utf-8'))
am=json.loads((OUT/'measurements.json').read_text(encoding='utf-8'))
manifest=json.loads((OUT/'release-manifest.json').read_text(encoding='utf-8'))
prod=json.loads((OUT/'production-verification.json').read_text(encoding='utf-8'))
browser=json.loads((OUT/'browser/integrated-self-browser.json').read_text(encoding='utf-8'))
suite=ET.parse(OUT/'regression.xml').getroot().find('testsuite')
assert int(suite.attrib['failures'])==int(suite.attrib['errors'])==0
assert len(prod['cases'])==100 and not browser['errors']
assert prod['runtime']['fingerprint']==manifest['fingerprint']
b=bm['summary'];a=am['summary']
metrics=[
 ('첫풀이 평균 분량',f'{b["first_chars"]["mean"]:,.0f}자',f'{a["first_chars"]["mean"]:,.0f}자','3장 합계, 제목·CTA 포함'),
 ('무료 하단 평균 분량',f'{b["free_lower_chars"]["mean"]:,.0f}자',f'{a["free_lower_chars"]["mean"]:,.0f}자','핵심 5장·시기 문단·입력 설명'),
 ('유료 추가 평균 분량',f'{b["paid_incremental_chars"]["mean"]:,.0f}자',f'{a["paid_incremental_chars"]["mean"]:,.0f}자','답과 어긋나는 기존 본문 제거, 접힌 근거 포함'),
 ('동일 MBTI·고민에서 구분되는 무료 핵심 본문',str(b['fixed_input_unique_free_bodies'])+'묶음',str(a['fixed_input_unique_free_bodies'])+'묶음','100개 사주 통제 비교. 실제 성격 정확도 측정이 아님'),
 ('고민을 바꿀 때 달라지는 핵심 장','2 / 5장','5 / 5장','100건 모두. 고민·세부선택을 함께 변경'),
 ('MBTI를 바꿀 때 달라지는 핵심 장','4 / 5장','4 / 5장','각 축과 사주의 기준을 함께 설명하도록 본문 변경'),
 ('첫풀이 문단의 무료 핵심 재사용','0건','0건','완전 일치 문단 기준'),
 ('50개 이상 사례에 공통인 핵심 문단','사례당 3문단','0문단','공통 설명이 전혀 없다는 뜻은 아님'),
 ('오류 표현 검출: 첫 / 무료 / 유료','50 / 20 / 69건','0 / 0 / 0건','기존 오류와 추가 조사 오류를 지정 검색. 완전한 문법 검증은 아님'),
 ('유료 추가 가치 안내','1종','93종','안내 3항목이 실제 유료 장의 제목과 연결됨'),
 ('유료 핵심 장의 기존 본문 덧붙임','평균 4,869자','0자','사용자 답을 덮어쓰는 기존 설명 제거'),
]
strategy=[
 ('답의 일관성','확인된 답을 유료 핵심·MBTI·회고·재판단 장이 함께 사용한다. 부정·미확인 답에는 기존 동기를 다시 적용하지 않는다.','self_knowledge_paid.py · rule_report.py'),
 ('사주별 차이','월지·일지의 중심 역할, 겉·안쪽 배치, 함께 읽을 역할, 강약을 의미가 다른 설명으로 연결한다. 출생 ID나 임의 문장 섞기로 차이를 만들지 않는다.','self_knowledge_synthesis.py'),
 ('고민의 구체성','돈·일·애정·관계·방향·쉼·주거를 5개 장 모두에 적용한다. 신뢰 문제·시험·빚 같은 직접 입력도 설명을 바꾸는 조건으로 쓴다.','self_knowledge_synthesis.py · self_knowledge_branches.py'),
 ('MBTI 종합','유형의 네 축을 사주에서 읽은 기준과 사용자가 고른 답에 연결한다. 유형과 답이 다르면 답을 바꿔 맞추지 않는다.','self_knowledge_synthesis.py · self_knowledge_paid.py'),
 ('정보 밀도','첫풀이에서 두 분기의 상세 답을 모두 먼저 보여주던 부분을 줄이고, 무료에서 답에 따른 새 관점을 이어간다. 공통 마무리 3문단을 교체한다.','self_knowledge_narrative.py · self_knowledge_synthesis.py'),
 ('구매 전 약속','선택한 이유·고민·사주 기준에 따라 실제 유료에서 읽을 3개 항목을 안내한다. 미리보기는 유료 본문에 존재하는 문장이다.','rule_report.py · self_knowledge_paid.py'),
 ('문장 품질','생성 후 임의 치환 대신 문장 조립 지점에서 받침에 맞는 조사를 선택한다. 오래된 유료 배치 설명의 조사도 함께 수정한다.','self_knowledge_narrative.py · rule_chapters.py · paid_natal_depth.py'),
]
payload=[]
for old,new in zip(before,after):
    assert old['id']==new['id']
    row=dict(id=new['id'],pair='/'.join(new['pair']),mbti=new['mbti'],concern=new['concern'],choice=new['choice'])
    for name,source in [('before',old),('after',new)]:
        core=source['reading']['narrative']['branches'][source['choice']]
        row[name]=dict(first='\n\n'.join(source['first']),
                       free='\n\n'.join('['+k+']\n'+'\n\n'.join(v) for k,v in core.items()),
                       paid=next(x['text'] for x in source['paid_local'] if x['id']=='concern_pattern'))
    payload.append(row)
with (OUT/'before-after.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(['사례','사주 역할','고민','MBTI','선택','이전 첫풀이','현재 첫풀이','이전 무료하단','현재 무료하단','현재 유료추가'])
    for old,new in zip(bm['cases'],am['cases']):
        w.writerow([new['id'],'/'.join(new['pair']),new['concern'],new['mbti'],new['choice'],old['first_chars'],new['first_chars'],old['free_lower_chars'],new['free_lower_chars'],new['paid_incremental_chars']])
rows=''.join('<tr>'+''.join('<td>'+escape(x)+'</td>' for x in row)+'</tr>' for row in metrics)
design=''.join('<tr>'+''.join('<td>'+escape(x)+'</td>' for x in row)+'</tr>' for row in strategy)
data=json.dumps(payload,ensure_ascii=False).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
doc='''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>풍운도령 · 개선 설계와 100개 전후 비교</title>
<style>body{font-family:"Malgun Gothic",system-ui,sans-serif;background:#eef2f4;color:#24313a;margin:0;line-height:1.85}main{max-width:1200px;margin:auto;padding:32px 20px 70px}section,header{background:white;border:1px solid #dbe3e7;border-radius:14px;padding:26px;margin:0 0 20px}h1{font-size:29px;line-height:1.5}h2{font-size:22px}h3{font-size:17px}table{width:100%;border-collapse:collapse;font-size:14px}td,th{padding:12px 10px;text-align:left;vertical-align:top;border-bottom:1px solid #dbe3e7}thead{background:#f1f5f7}.scroll{overflow:auto}.muted{color:#647582}a{color:#126681}label{display:inline-block;margin:0 18px 12px 0}select{font:inherit;padding:8px;border:1px solid #bbc8d0;border-radius:6px}.readers{display:grid;grid-template-columns:1fr 1fr;gap:16px}pre{white-space:pre-wrap;overflow-wrap:anywhere;font:inherit;max-height:750px;overflow:auto;padding:18px;background:#f6f8fa;border:1px solid #dbe3e7;border-radius:10px}code{overflow-wrap:anywhere;font-size:12px}.box{padding:18px;background:#edf5f2;border-radius:10px}.note{padding:18px;background:#fff6e9;border-radius:10px}@media(max-width:700px){main{padding:12px}section,header{padding:18px}.readers{grid-template-columns:1fr}h1{font-size:24px}}</style>
<main><header><p class="muted">2026.10.14 · 구현 및 배포 결과</p><h1>첫풀이의 제안을, 무료의 확인과 유료의 추가 이해까지 연결했습니다.</h1>
<p>이번 변경의 기준은 ‘길고 그럴듯한 설명’보다 <strong>확인한 답을 지키며 새로 이해할 부분을 더하는 것</strong>입니다. 사주 근거·MBTI·현재 고민을 함께 읽되, 입력하지 않은 경험이나 상대의 속마음은 사실처럼 만들지 않습니다.</p>
<p class="box">운영 서버에 새 해석 엔진을 배포했습니다. 같은 100개 사주의 첫풀이·무료풀이·유료 안내가 검증한 결과와 모두 일치했습니다. 실제 결제는 실행하지 않았습니다.</p></header>
<section><h2>문제별 전략과 구현</h2><div class="scroll"><table><thead><tr><th>개선 대상</th><th>설계와 구현</th><th>주요 파일</th></tr></thead><tbody>__DESIGN__</tbody></table></div>
<p>기존 데이터와 입력 흐름을 유지하며 해석 조립 구조를 바꿨습니다. 사용자가 ‘아니다’ 또는 ‘둘 다 아니다’라고 답하면, 그 동기는 무료와 유료 모두에서 철회합니다. 답을 아직 고르지 않았더라도 유료 장이 중복 제거 과정에서 사라지지 않도록 별도로 검증했습니다.</p></section>
<section><h2>동일한 사주 100개로 비교한 결과</h2><div class="scroll"><table><thead><tr><th>항목</th><th>이전</th><th>현재</th><th>해석 범위</th></tr></thead><tbody>__METRICS__</tbody></table></div>
<p>이전 감사와 같은 100개 합성 출생정보, 같은 MBTI·고민·선택을 사용했습니다. 20개 역할 조합에 각 5개씩 배정한 표본이며 일반 이용자 분포를 대표하지 않습니다. 첫풀이와 무료는 배포 후 운영 응답까지 대조했습니다. 유료 전문은 동일한 배포 소스에서 재현했습니다.</p>
<p>81묶음은 의미가 다른 계산 근거를 본문에 반영한 결과입니다. 동일한 관련 근거에서 같은 설명이 나오는 것을 막기 위해 문구를 임의로 섞지는 않았습니다. 고유 문장 수가 실제 성격 정확도를 증명하지도 않습니다.</p>
<p>유료 원고는 이전보다 짧아졌습니다. 선택한 답과 다른 동기를 다시 꺼내던 기존 핵심 본문을 제거했기 때문입니다. 추가 본문은 평균 약 1만 1,500자로 유지되며, 분량 자체를 구매 가치로 환산하지 않습니다.</p></section>
<section><h2>문제였던 C077은 어떻게 바뀌었나</h2><p>무료에서 ‘앞으로 얻고 싶은 것이 남아 이어간다’고 확인한 뒤, 유료에서 다시 ‘들인 정성이 아까워 놓지 못한다’고 묻던 연결을 제거했습니다. 이제 유료는 아래의 해석으로 시작하고, 핵심·MBTI·회고·재판단 장도 같은 답을 유지합니다.</p>
<blockquote>지금 처음 골라도 원하는 이유가 분명하다면 오래 이어가는 선택을 미련만으로 설명할 수 없습니다. 이전에 들인 시간이 아니라 앞으로도 얻고 싶은 의미를 오늘의 말로 설명할 수 있는지가 핵심입니다.</blockquote></section>
<section><h2>100개 사례의 이전·현재 본문 비교</h2><label>사례 <select id="case"></select></label><label>구간 <select id="stage"><option value="first">첫풀이 3장</option><option value="free">무료 핵심 5장</option><option value="paid" selected>유료 핵심 장</option></select></label><p id="meta" class="muted"></p><div class="readers"><div><h3>이전</h3><pre id="before"></pre></div><div><h3>현재</h3><pre id="after"></pre></div></div></section>
<section><h2>검증과 배포 근거</h2><ul><li>관련 회귀 및 API 검사 250개 통과. 기존 버전에서도 실패하는 예전 문구·44자 미리보기 계약 검사 2개는 분리해 기록했습니다.</li><li>100개 사주: 첫풀이에서 무료로 문단을 그대로 복사한 경우 0건, 지정 오류 표현 0건, 유료 핵심 장의 기존 본문 덧붙임 0건.</li><li>실제 사이트에서 320·390·1366px 화면을 검사했습니다. A/B 선택이 하단까지 바뀌고, MBTI 변경·거절·복원·결제 화면의 질문 전달을 확인했습니다.</li><li>결제 버튼이 준비되는 단계까지만 확인했습니다. 카드 결제나 실제 구매자 만족도 실험은 수행하지 않았습니다.</li></ul>
<p>본문: <code>rule-reading-v28-personal-synthesis</code> · 첫풀이: <code>rule-teaser-v21-personal-synthesis</code><br>배포 소스: <code>__FINGERPRINT__</code><br>API 이미지: <code>__IMAGE__</code></p>
<p><a href="https://saju.megaload.co.kr">운영 사이트</a> · <a href="production-verification.json">운영 100개 일치 확인</a> · <a href="browser/integrated-self-browser.json">화면·결제 진입 검사</a> · <a href="before-after.csv">100개 측정표</a> · <a href="measurements.json">상세 수치</a> · <a href="regression.xml">회귀 검사</a> · <a href="release-manifest.json">배포 기록</a></p>
<p class="note">구조적 문제의 개선과 실제 결제율 상승은 구분합니다. 이번 결과만으로 95점이나 구매 만족도를 확정하지 않습니다. 다음 평가는 실제 이용자가 새롭게 이해한 점을 자신의 말로 설명할 수 있는지, 유료에서 기대한 추가 가치를 얻었는지를 확인해야 합니다.</p></section></main>
<script type="application/json" id="data">__DATA__</script><script>
const rows=JSON.parse(document.getElementById('data').textContent),sel=document.getElementById('case'),stage=document.getElementById('stage');
for(const r of rows){const o=document.createElement('option');o.value=r.id;o.textContent=r.id+' · '+r.pair+' · '+(r.mbti||'미입력');sel.appendChild(o)}
function render(){const r=rows.find(x=>x.id===sel.value);document.getElementById('meta').textContent=r.concern+' · 선택 '+r.choice.toUpperCase();for(const name of ['before','after'])document.getElementById(name).textContent=r[name][stage.value]}
sel.value='C077';sel.addEventListener('change',render);stage.addEventListener('change',render);render();
</script></html>'''
for k,v in [('__DESIGN__',design),('__METRICS__',rows),('__DATA__',data),('__FINGERPRINT__',manifest['fingerprint']),('__IMAGE__',manifest['api_image'])]:doc=doc.replace(k,v)
(OUT/'implementation-review.html').write_text(doc,encoding='utf-8')
print('Saved implementation-review.html and before-after.csv')
