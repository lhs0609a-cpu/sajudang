"""Fresh engine population, explicit uncalibrated purchase sensitivity model."""
import argparse,collections,csv,gzip,json,random
from html import escape
from pathlib import Path

def read(p):return json.loads(p.read_text(encoding='utf-8'))
def main(args):
    engine=Path(args.engine);out=Path(args.out);out.mkdir(parents=True,exist_ok=True)
    run=read(engine/'run.json');generated=read(engine/'results.json');people=[]
    for file in sorted(engine.glob('texts-*.jsonl.gz')):
        with gzip.open(file,'rt',encoding='utf-8') as stream:people.extend(json.loads(line) for line in stream)
    people.sort(key=lambda r:r['id'])
    assert len(people)==10000 and generated['engine_failure']==0
    assert len({tuple(p['pillars']) for p in people})==10000
    visible=collections.Counter(p['free_selected'].split('\n이 설명이 맞는 범위')[0] for p in people)
    prices={p['price'] for p in people};assert len(prices)==1
    price=prices.pop();rng=random.Random(run['seed']+17)
    draws=[[rng.random() for _ in range(3)] for _ in people]
    # Preserve the previous model's overall probabilities. Merge its arbitrary
    # offer-consideration and price-view assumptions, not an answer requirement.
    settings=[('보수',[.35*.08,.45,.65]),('중간',[.60*.18,.60,.80]),('낙관',[.80*.30,.75,.90])]
    scenarios=[];csvrows=[dict(id=p['id'],pillars=' / '.join(p['pillars']),topic=p['topic'],situation=p['situation'],reason=p['reason']) for p in people]
    for label,rates in settings:
        counts=[0,0,0]
        for row,draw in zip(csvrows,draws):
            reached=0
            for i,(u,rate) in enumerate(zip(draw,rates)):
                if u>=rate:break
                counts[i]+=1;reached=i+1
            row[label+'_paid']=int(reached==3)
        probability=rates[0]*rates[1]*rates[2]
        scenarios.append(dict(name=label,rates=rates,price_view=counts[0],checkout=counts[1],paid=counts[2],conversion=counts[2]/10000,expected_paid=10000*probability,gross_won=counts[2]*price))
    with (out/'simulated-people-10000.csv').open('w',encoding='utf-8-sig',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(csvrows[0]));writer.writeheader();writer.writerows(csvrows)
    previous=read(Path(args.previous)) if args.previous else None
    measurements=dict(unique_four_pillars=10000,success=10000,errors=0,visible_core_variants=len(visible),largest_identical_core=max(visible.values()),first_variants=generated['distinctness']['first_hash']['unique'],initial_offer=sum(bool(p.get('initial_offer')) for p in people),selected_offer=sum(bool(p.get('offer')) for p in people),situation_reason_pairs=len({(p['topic'],p['situation'],p['reason']) for p in people}))
    assert measurements['initial_offer']==10000 and measurements['selected_offer']==10000
    result=dict(seed=run['seed'],as_of=run['as_of'],engine_version=run['reading_version'],measured=measurements,
        population='synthetic, unique four-pillar tuples; known birth time; balanced topics',
        purchase_denominator='10000 hypothetical readers who completed both readings',
        calibration='none; same overall assumptions as previous model, not inferred from prose or scores',
        assumptions=['Price view combines previous offer interest and price-view assumptions; answering is not required.',
                     'Normal configured payment gateway, base price, no refunds/discounts/fees modeled.',
                     'A new random seed changes model counts, not evidence of conversion uplift.'],
        scenarios=scenarios,actual_purchases=0,actual_conversion_rate=None,previous_measurements=previous)
    (out/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    html='''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>개선본 1만 건 재시뮬레이션</title><style>body{max-width:1000px;margin:24px auto;padding:18px;font:16px/1.8 system-ui;color:#222}table{border-collapse:collapse;width:100%}th,td{border:1px solid #ddd;padding:10px;text-align:left}.table{overflow:auto}.note{background:#fff1c9;padding:18px}input{width:85px}label{display:block}a{color:#12613b}</style><h1>개선본 1만 건 재시뮬레이션</h1>'''
    html+=f'<p>기준일 {run["as_of"]} · 새 표본 시드 {run["seed"]} · {escape(run["reading_version"])}</p>'
    html+='<p class="note">사주별 풀이 1만 건은 실제 엔진으로 새로 생성했습니다. 아래 결제 인원은 첫풀이·무료풀이를 모두 읽은 1만 명에게 임의의 확률을 적용한 결과입니다. 실제 사람의 결제 의향이나 구매율을 측정한 값이 아닙니다.</p>'
    html+='<h2>실제로 확인한 결과</h2><ul>'
    for line in [f'사주팔자 조합 10,000개 모두 다름 · 생성 성공 10,000 · 오류 0',f'첫풀이 전문 {measurements["first_variants"]:,}종 · 펼쳐진 무료 핵심 본문 {len(visible):,}종',f'같은 핵심 본문 최대 그룹 {max(visible.values())}명',f'미응답·선택 후 심화 안내 모두 10,000 / 10,000건',f'검사한 상황·이유 조합 {measurements["situation_reason_pairs"]}개']:
        html+='<li>'+escape(line)+'</li>'
    html+='</ul><p>사주가 달라도 해석에 쓰인 근거가 같으면 본문이 같을 수 있습니다. 문구 종류는 정확도나 만족도 점수가 아닙니다. 이번 실행은 엔진 재검증이며 브라우저 동작·동시접속 부하 검사는 별도입니다.</p>'
    html+='<h2>가정별 결제 인원</h2><p>분모는 두 풀이를 모두 읽은 가상 독자 1만 명입니다. 답변 여부는 구매 안내를 막는 조건으로 넣지 않았습니다. 이전 모델과 전체 확률 가정은 유지했으므로 숫자 차이를 개선 효과로 해석할 수 없습니다.</p><div class="table"><table><thead><tr><th>가정</th><th>가격 조회</th><th>결제 시작</th><th>결제 승인</th><th>비율</th><th>수학적 기대 인원</th></tr></thead><tbody>'
    for s in scenarios:html+=f'<tr><td>{s["name"]}</td><td>{s["price_view"]:,}</td><td>{s["checkout"]:,}</td><td>{s["paid"]:,}</td><td>{s["conversion"]:.2%}</td><td>{s["expected_paid"]:.1f}</td></tr>'
    html+='</tbody></table></div><h2>넣은 조건부 확률</h2><p>가격 조회는 전체 독자 대비, 결제 시작은 가격 조회자 대비, 승인은 결제 시작자 대비입니다. 이전 모델의 제안 관심 × 가격 조회 가정을 하나로 합쳤습니다.</p><ul>'
    for s in scenarios:html+='<li>'+s['name']+': '+' → '.join(f'{r:.1%}' for r in s['rates'])+'</li>'
    html+=f'</ul><p>정상 결제서비스 연결과 단건 기본가 {price:,}원을 가정했습니다. 실제 결제 요청은 하지 않았으며 할인·환불·수수료는 포함하지 않았습니다. 운영 데이터가 없으므로 실제 구매는 이 범위를 벗어날 수 있습니다.</p>'
    html+='<h2>가정을 직접 바꿔보기</h2>'
    for i,(label,rate) in enumerate(zip(['가격 조회','결제 시작','결제 승인'],settings[1][1])):html+=f'<label>{label} <input id="r{i}" type="number" min="0" max="100" step="0.1" value="{rate*100:g}">%</label>'
    html+='<p id="calc-result"></p><script>function calc(){const p=[0,1,2].reduce((a,i)=>a*Math.max(0,Math.min(100,Number(document.getElementById("r"+i).value)))/100,1);document.getElementById("calc-result").textContent="가정상 기대 결제: "+(10000*p).toFixed(1)+"명"}document.querySelectorAll("input").forEach(x=>x.addEventListener("input",calc));calc()</script>'
    html+='<h2>재현 자료</h2><p><a href="results.json">결과·확률 가정</a> · <a href="simulated-people-10000.csv">1만 건 CSV</a> · <a href="engine/run.json">엔진 실행 정보</a> · <a href="engine/results.json">엔진 원본 결과</a></p><p>표본은 1960~2007년 합성 생년월일과 알려진 출생시간으로 구성했고 주제별 비중을 균등하게 두었습니다. 실제 방문자 구성이나 출생시간 미상 사용자 전체를 대표하지 않습니다.</p></html>'
    (out/'report.html').write_text(html,encoding='utf-8')
    print(json.dumps(dict(measured=measurements,scenarios=scenarios),ensure_ascii=True))

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--engine',required=True);parser.add_argument('--out',required=True);parser.add_argument('--previous');main(parser.parse_args())
