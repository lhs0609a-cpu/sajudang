"""Reproducible 10k hypothetical purchase scenarios + measured prose audit.

Probabilities are explicit assumptions, never derived from editorial scores or
represented as simulated human opinions. No requests to payment providers.
"""
import argparse,collections,csv,gzip,hashlib,json,math,random,statistics,sys
from datetime import datetime,timezone
from html import escape
from pathlib import Path

STAGES=['첫풀이 완료','무료풀이 완료','상황·이유 선택 및 주 제안 노출','가격 보기','결제 시작','결제 승인']
SCENARIOS=[('보수',[.65,.55,.35,.08,.45,.65]),('중간',[.80,.72,.60,.18,.60,.80]),('낙관',[.90,.85,.80,.30,.75,.90])]

def write(path,data):path.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
def text_core(row):
    # Matches CurrentProblemReading's unfolded insight / scene / action.
    text=row['free_selected']
    assert '사주에서 제안하는 비교 관점' in text
    before=text.split('사주에서 제안하는 비교 관점',1)[0]
    action=text.split('지금 해볼 한 가지 · 무료\n',1)[1].split('이 설명이 맞는 범위',1)[0]
    return (before+action).strip()

def main(args):
    root=Path(args.root);engine=Path(args.engine);out=Path(args.out);out.mkdir(parents=True,exist_ok=True)
    population=json.loads((engine/'population.json').read_text(encoding='utf-8'))
    generated=json.loads((engine/'results.json').read_text(encoding='utf-8'))
    rows=[]
    for file in sorted(engine.glob('texts-*.jsonl.gz')):
        with gzip.open(file,'rt',encoding='utf-8') as f:rows.extend(json.loads(line) for line in f)
    rows.sort(key=lambda x:x['id']);n=len(rows)
    assert n==10000==len(population)==generated['engine_success']
    assert generated['engine_failure']==0
    assert len({tuple(p['pillars']) for p in population})==n
    assert len({r['id'] for r in rows})==n
    assert all(r['pillars']==population[r['id']]['pillars'] for r in rows)
    prices={r['price'] for r in rows};assert len(prices)==1;price=prices.pop()
    visible=collections.Counter(text_core(r) for r in rows)
    headings=collections.Counter(r['headline'] for r in rows)
    whole=collections.Counter(r['free_selected'] for r in rows)
    reasons=collections.Counter((r['topic'],r['situation'],r['reason']) for r in rows)
    duplicates=[]
    for content,count in visible.most_common():
        members=[r for r in rows if text_core(r)==content]
        duplicates.append(dict(count=count,topic=members[0]['topic'],situation=members[0]['situation'],reason=members[0]['reason'],example_ids=[r['id'] for r in members[:3]],sha256=hashlib.sha256(content.encode()).hexdigest(),text=content))
    # Fixed seed + common random numbers permits like-for-like scenario comparison.
    rng=random.Random(20261019);draws=[[rng.random() for _ in STAGES] for _ in rows]
    persons=[dict(id=r['id'],pillars=' / '.join(r['pillars']),topic=r['topic'],situation=r['situation'],reason=r['reason']) for r in rows]
    experiments=[]
    for cohort,start in [('both_read',2),('first_screen',0)]:
        for label,rates in SCENARIOS:
            counts=[0]*6
            for i,draw in enumerate(draws):
                final=start-1
                for stage in range(start,6):
                    if draw[stage]>=rates[stage]:break
                    counts[stage]+=1;final=stage
                persons[i][cohort+'_'+label+'_last_stage']=STAGES[final] if final>=0 else '첫풀이 미완료'
                persons[i][cohort+'_'+label+'_paid']=int(final==5)
            p=math.prod(rates[start:]);expected=n*p
            # Distribution under fixed assumptions ONLY, not a prediction interval.
            trial_rng=random.Random(20261019+start*100+len(experiments))
            trials=sorted(sum(trial_rng.random()<p for _ in range(n)) for _ in range(200))
            experiments.append(dict(cohort=cohort,scenario=label,denominator=n,conditional_rates=rates[start:],stages=STAGES[start:],counts=counts[start:],paid=counts[-1],conversion=counts[-1]/n,expected_paid=expected,model_randomness_95pct=[trials[4],trials[194]],simulation_gross_won=counts[-1]*price,base_unit_price_won=price))
            assert all(a>=b for a,b in zip([n]+counts[start:],counts[start:]))
    base=SCENARIOS[1][1];base_expected=n*math.prod(base[2:])
    for cohort in ('both_read','first_screen'):
        values=[s['paid'] for s in experiments if s['cohort']==cohort]
        assert values==sorted(values)
    for label,_ in SCENARIOS:
        assert next(s['paid'] for s in experiments if s['cohort']=='first_screen' and s['scenario']==label)<=next(s['paid'] for s in experiments if s['cohort']=='both_read' and s['scenario']==label)
    sensitivity=[]
    for stage in range(2,6):
        changed=base.copy();changed[stage]=min(1,changed[stage]+.05)
        sensitivity.append(dict(stage=STAGES[stage],old=base[stage],new=changed[stage],expected_paid=n*math.prod(changed[2:]),difference=n*math.prod(changed[2:])-base_expected))
    with (out/'simulated-people-10000.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(persons[0]));w.writeheader();w.writerows(persons)
    write(out/'duplicate-groups.json',duplicates)
    sys.path.insert(0,str(Path(args.source)/'services/api'))
    from engine.self_current_problem import CASES
    topic_counts={k:len(v) for k,v in CASES.items()}
    measures=dict(population=n,unique_four_pillars=n,generation_success=generated['engine_success'],generation_failure=0,headlines=len(headings),largest_headline_group=headings.most_common(1)[0][1],full_selected_texts=len(whole),visible_selected_cores=len(visible),visible_duplicate_record_percent=round(100*(n-len(visible))/n,2),largest_visible_group=visible.most_common(1)[0][1],reason_paths=len(reasons),topic_situation_counts=topic_counts,initial_main_offers=sum(bool(r.get('initial_offer')) for r in rows),selected_main_offers=sum(bool(r.get('offer')) for r in rows),price=price)
    limitations=[
        '확률은 실제 방문자·구매자 데이터에 맞춘 값이 아니라 민감도 분석을 위한 임의 가정입니다. 중간 시나리오도 가장 가능성 높은 예측을 뜻하지 않습니다.',
        '1만 개 사주가 모두 다르다는 사실로 사람의 행동이나 구매 의사를 알 수 없습니다. AI 페르소나 1만 명의 의견을 수집한 실험이 아닙니다.',
        '첫풀이와 무료풀이를 모두 읽은 1만 명을 주 분모로 사용합니다. 첫풀이 화면에 도착한 1만 명은 별도 표입니다. 화면 노출과 읽기 완료는 다릅니다.',
        '본문은 실제 엔진으로 생성했습니다. 생성 검사에서는 유효한 A/B 이유를 배정했습니다. 결제 시뮬레이션의 답변 선택률은 별도의 가정입니다.',
        '풍운도령·11개 고민·출생시간을 아는 합성 성인 사주에 한정합니다. 실제 방문자 분포·모든 상담자·실거래·동시접속 부하를 검증한 결과가 아닙니다.',
        '모델 난수 범위는 동일 확률 가정에서 200회 반복한 인원 변동입니다. 실제 전환율의 95% 신뢰구간이나 예측구간이 아닙니다.',
        '매출은 기본 단건 가격으로 계산한 가상 총결제액이며 할인·환불·수수료·세금·다른 상품 조합은 반영하지 않습니다.',
        '결제 승인은 결제서비스가 정상 연결된 환경을 가정합니다. 로컬 검증 환경에는 결제키가 없어 실제 결제는 불가능하며 운영 결제 설정은 이번 감사에서 확인하지 않았습니다.',
        '펼친 핵심 문구의 중복은 선택한 상황·이유·해석·장면·행동 범위입니다. 접힌 사주 근거, 페이지 전체, 공유 카드까지 같다는 뜻은 아닙니다.'
    ]
    browser_path=out/'browser/findings.json'
    browser=json.loads(browser_path.read_text(encoding='utf-8')) if browser_path.exists() else None
    issues=[
      ('P1','무응답 독자의 주 결제 경로가 끊김','상황·이유를 고르지 않으면 주 유료 제안이 없고, 읽기만 한 사용자는 가격 버튼까지 이어지지 않습니다. 다른 상담자/메뉴로 우회는 가능합니다.','FreeReadingJourney.tsx / rule_report.py','동의나 답변을 강제하지 말고, 답변 없는 일반 심화 목차·실제 예시·가격을 별도로 제공합니다.'),
      ('P1','무료 시기 풀이와 기록 보기 링크의 목적지 누락','통합 본문의 일반 경로에는 #free-period와 #self-knowledge-note가 없는데 하단 링크는 표시됩니다.','FreeReadingJourney.tsx / pay/page.tsx / FreeReadingDetail.tsx','실제로 렌더된 항목에만 링크를 표시하거나 해당 본문을 복구합니다.'),
      ('P1','사주가 달라도 펼친 핵심 답은 같은 분기로 모임',f'고유 사주 {n:,}개에서 펼친 핵심 문구는 {len(visible):,}종입니다. 같은 상황·이유의 조언이 중심이고 사주별 비교 관점은 접힌 영역에 있습니다.','CurrentProblemReading.tsx / duplicate-groups.json','동일한 실제 상황은 동일하게 존중하되, 사주에서 추가로 비교할 조건을 짧고 명확하게 보입니다. 임의 문구 변형으로 종류만 늘리지 않습니다.'),
      ('P2','고민 선택지가 좁은 분야가 있음',f'{len(topic_counts)}개 고민 중 {sum(v==1 for v in topic_counts.values())}개는 상황 선택지가 하나뿐입니다. 해당하지 않는 사용자가 모름을 고르면 주 유료 제안도 사라집니다.','self_current_problem.py','실제 유입 고민을 수집해 누락된 상황부터 추가하고 무응답 독자의 읽기 경로를 유지합니다.'),
      ('P2','첫풀이 두 번째 장의 새 정보가 적음','두 번째 장은 공통 적용 범위 설명과 고민별 확인 항목입니다. 제목은 속마음 해석을 예고하지만 실제로는 한계 안내가 중심입니다.','self_first_reading.py / self_opening.py','같은 근거에서 한 가지 새로운 생활 장면을 제공하고 적용 범위 안내는 짧게 묶습니다.'),
      ('P2','첫풀이에서 무료풀이로 넘어가며 설명이 반복됨','선택 전 무료풀이가 첫 장면·행동·범위를 다시 보여줍니다. 링크를 정리했어도 내용 반복은 남았습니다.','SelfKnowledgeReading.tsx','첫풀이를 거친 사용자는 짧은 연결 요약 뒤에 새로운 비교를 먼저 보여줍니다.'),
      ('P2','부정 피드백의 안내가 곧바로 사라짐','내 경험과 달라요를 누르면 이유가 unknown으로 바뀌고 피드백 컴포넌트가 사라져 해당 컴포넌트의 처리 안내도 없어집니다.','ReadingRetentionFeedback.tsx / CurrentProblemReading.tsx','부정 답변을 보존하고 적용 보류 안내를 결과 영역에 남깁니다.'),
      ('P2','첫풀이에서 약속한 상황 확인과 기록 기능이 일반 무료 경로에 없음','때에 따라 달라요 응답은 언제 달라지는지 고른다고 안내하지만 현재 고민 경로는 성향 상황 선택·기록 폼보다 먼저 반환합니다.','SelfKnowledgeReading.tsx','현재 제공하는 기능으로 안내를 맞추거나 해당 선택·기록 영역을 일반 경로에도 제공합니다.'),
      ('P2','무료 답변 저장 실패 안내가 표시되지 않는 경로','save()는 저장 오류 status를 설정하지만 현재 고민 경로의 조기 반환에는 status 출력이 없습니다.','SelfKnowledgeReading.tsx','실제 저장 상태를 현재 폼에도 표시하고 세션 내 반영과 영구 저장을 구분합니다.'),
      ('P2','읽기 노출 이벤트가 읽기 완료를 측정하지 못함','첫풀이 reading_value는 본문이 아니라 하단 선택 질문을 감싼 요소의 3초 노출입니다. 무응답 비교 펼치기에는 별도 읽기 이벤트가 없습니다.','ReadingExposure.tsx / HookSegments.tsx / CurrentProblemReading.tsx','첫 본문·무료 비교·끝까지 도달·가격 클릭을 별도 이벤트로 기록하고 읽기 완료 추정과 구분합니다.'),
      ('P2','현재 개편본의 구매율을 보정할 관측 데이터 부족','확인 가능한 이전 기록은 첫 화면 브라우저 17개/무료 도달 12개이며 구버전 자료입니다. A/B 실험도 본문 개편으로 조기 중단됐습니다.','observed-reading-cohort.json / free_conversion.py','현재 버전·유입별 코호트와 서버 승인 주문을 연결하고 7일 관찰 후 전환율을 계산합니다.'),
      ('P3','선택 뒤 유료 제안을 다시 받는 요청이 추가됨','일반 무료 본문 요청 외에 답변별 free_journey 재요청이 필요하고 pending 동안 유료 제안이 숨겨집니다. 지연의 실제 운영 규모는 미측정입니다.','FreeReadingJourney.tsx','요청 중복과 대기 시간을 계측하고 동일 상태 캐싱·취소·재시도를 정리합니다.'),
      ('P3','결제 전에 여러 선택·설문·공유 동선이 모임','상황·이유·제약·적합성·충분성·공유가 주 가격 제안보다 앞에 있습니다. 선택 질문이지만 비교와 판단 부담이 커질 수 있습니다.','CurrentProblemReading.tsx / ReadingShareCard.tsx / pay/page.tsx','핵심 답 다음에 선택 가능한 다음 단계를 제시하고 설문·공유의 순서는 실제 클릭 데이터로 비교합니다.')
    ]
    findings=[dict(id=f'F{i+1:02}',priority=p,title=t,evidence=e,source=s,action=a,kind='code_or_generated_evidence' if i not in (4,5,11,12) else 'editorial_or_ux_hypothesis') for i,(p,t,e,s,a) in enumerate(issues)]
    if browser:
        assert not browser['errors']
        assert len(browser['checks'])==3
        for c in browser['checks']:
            assert {a['href'] for a in c['base']['brokenAnchors']} >= {'#free-period','#self-knowledge-note'}
            assert not c['afterRead']['mainOfferPresent']
            assert not c['mismatch']['replyPresent']
            assert c['storage']['selectedVisible'] and not c['storage']['failureNoticeVisible']
        for i in (0,1,6,8):findings[i]['kind']='browser_reproduced_320_390_1366'
    result=dict(checked_at=datetime.now(timezone.utc).isoformat(),seed=20261019,measures=measures,scenarios=experiments,sensitivity=sensitivity,assumptions=[dict(name=l,rates=dict(zip(STAGES,r))) for l,r in SCENARIOS],calibrated=False,actual_payments=0,limitations=limitations,browser_audit_available=bool(browser),issues=findings)
    write(out/'results.json',result);write(out/'issues.json',findings)
    with (out/'issues.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(findings[0]));w.writeheader();w.writerows(findings)
    style='body{max-width:1120px;margin:32px auto;padding:0 22px;font:16px/1.8 system-ui;color:#24362c;background:#f8f7f0}h1{line-height:1.4}table{border-collapse:collapse;width:100%;margin:18px 0}td,th{border-bottom:1px solid #c8d2c3;padding:10px;text-align:left}article,.note{background:white;padding:20px;margin:18px 0;border:1px solid #d1d8cd;border-radius:12px}.note{background:#fff2cd}input{width:80px;padding:8px;margin:6px}label{display:inline-block}pre{white-space:pre-wrap;overflow-wrap:anywhere;font:inherit}.table{overflow:auto}.bar{height:18px;background:#497b55;min-width:1px}a{color:#285a36}.muted{color:#59685d}'
    html=f'<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>1만 개 고유 사주 · 결제 시뮬레이션 및 문제점</title><style>{style}</style><main><h1>1만 개 서로 다른 사주<br>첫풀이·무료풀이 결제 시뮬레이션</h1><p>2026-10-19 · 로컬 v29/v36 · 풍운도령 · 고유한 네 기둥 10,000조합</p><p class="note"><strong>실제 풀이 1만 건을 생성해 검사했습니다. 결제 인원은 가정을 넣은 시뮬레이션입니다.</strong><br>실제 사람 1만 명의 구매 의사를 관측하거나 AI로 재현한 결과가 아닙니다. 82·85점 등의 편집 점수를 결제율로 환산하지 않았습니다.</p>'
    html+=f'<h2>실제로 검사한 것</h2><p>고유 사주 {n:,}개 · 생성 성공 {n:,}건 · 실패 0건 · 첫 제목 {len(headings):,}종 · 선택 후 펼친 핵심 {len(visible):,}종 · 접힌 내용 포함 선택 후 전체 핵심 {len(whole):,}종</p><p>생년월일만 다르게 만든 것이 아닙니다. 연주·월주·일주·시주 조합으로 중복을 제외했습니다. 인구는 실제 방문자 분포를 대표하지 않습니다.</p>'
    for cohort,title in [('both_read','첫풀이와 무료풀이를 모두 읽은 1만 명'),('first_screen','첫풀이 화면에 도착한 1만 명')]:
        html+='<h2>'+title+'</h2><div class="table"><table><tr><th>가정</th><th>실행 결과</th><th>전환</th><th>수학적 기대</th><th>가상 총결제액</th></tr>'
        for s in experiments:
            if s['cohort']==cohort:html+=f'<tr><td>{s["scenario"]}</td><td>{s["paid"]:,}명</td><td>{s["conversion"]:.2%}</td><td>{s["expected_paid"]:.1f}명</td><td>{s["simulation_gross_won"]:,}원</td></tr>'
        html+='</table></div>'
    html+=f'<p>단건 기본가 {price:,}원을 사용했습니다. 할인·환불·수수료·세금 제외. 실제 결과의 상한·하한을 뜻하지 않으며 실제 결제는 0명일 수도 있습니다. 결제서비스가 정상 연결된다는 가정이며, 결제키가 없는 로컬 검증 환경에서는 실제 구매가 불가능합니다.</p><h2>넣은 확률 가정</h2><p>각 비율은 바로 앞 단계에 도착한 사람 중 다음으로 넘어가는 비율입니다. 가격을 본 사람 전체를 구매자로 세지 않습니다.</p><div class="table"><table><tr><th>단계</th><th>보수</th><th>중간</th><th>낙관</th></tr>'
    for i,stage in enumerate(STAGES):html+='<tr><td>'+stage+'</td>'+''.join(f'<td>{rates[i]:.0%}</td>' for _,rates in SCENARIOS)+'</tr>'
    html+='</table></div><h2>중간 가정의 단계별 인원</h2>'
    mid=next(s for s in experiments if s['cohort']=='both_read' and s['scenario']=='중간')
    for stage,count in zip(mid['stages'],mid['counts']):html+=f'<p>{stage}: {count:,}명</p><div class="bar" style="width:{count/n*100:.2f}%"></div>'
    html+='<h2>가정을 바꿔보기</h2><p>두 풀이를 모두 읽은 1만 명 기준, 입력한 확률의 곱으로 계산하는 기대 인원입니다.</p>'
    for i,(stage,rate) in enumerate(zip(STAGES[2:],base[2:])):html+=f'<label>{stage}<input id="r{i}" type="number" min="0" max="100" step="1" value="{rate*100:g}">%</label>'
    html+='<p id="calculation"></p><script>function calc(){const p=[0,1,2,3].reduce((v,i)=>v*Math.max(0,Math.min(100,Number(document.getElementById("r"+i).value)))/100,1);document.getElementById("calculation").textContent="가정상 기대 결제: "+Math.round(10000*p).toLocaleString()+"명 · "+(100*p).toFixed(2)+"%";}document.querySelectorAll("input").forEach(x=>x.addEventListener("input",calc));calc();</script>'
    html+='<h2>어느 가정이 숫자를 크게 바꾸나</h2><p>중간 가정에서 한 단계의 통과율만 5%p 올렸을 때의 수학적 변화입니다. 실제 수정 효과를 측정한 값은 아닙니다.</p><table><tr><th>바꾼 단계</th><th>확률 변경</th><th>추가 기대 결제</th></tr>'
    for s in sorted(sensitivity,key=lambda x:-x['difference']):html+=f'<tr><td>{s["stage"]}</td><td>{s["old"]:.0%} → {s["new"]:.0%}</td><td>+{s["difference"]:.1f}명</td></tr>'
    html+='</table>'
    html+='<h2>문제점과 우선순위</h2><p>확인한 결함과 콘텐츠·UX 가설을 구분했습니다. 모든 가능한 문제를 찾았다는 보장은 아니며, 실제 이탈·구매 영향의 크기는 미측정입니다. 이번 감사에서는 서비스 코드를 수정하거나 배포하지 않았습니다.</p>'
    for issue in findings:html+=f'<article><h3>{issue["id"]} · {issue["priority"]} · {escape(issue["title"])}</h3><p>{escape(issue["evidence"])}</p><p><strong>개선:</strong> {escape(issue["action"])}</p><small>{escape(issue["source"])} · {issue["kind"]}</small></article>'
    html+='<h2>같은 핵심 답을 받은 서로 다른 사주</h2>'
    for d in duplicates[:3]:
        html+=f'<details><summary>{d["count"]:,}명 · {escape(d["topic"]+" / "+d["situation"]+" / "+d["reason"])}</summary>'
        for i in d['example_ids']:html+='<p>#'+str(i)+' · '+escape(' / '.join(rows[i]['pillars']))+'</p>'
        html+='<pre>'+escape(d['text'])+'</pre></details>'
    html+='<h2>범위와 재현 자료</h2><ul>'+''.join('<li>'+escape(s)+'</li>' for s in limitations)+'</ul><p><a href="results.json">결과·가정 JSON</a> · <a href="simulated-people-10000.csv">합성 사용자 1만 건 CSV</a> · <a href="issues.csv">문제점 목록 CSV</a> · <a href="duplicate-groups.json">동일 핵심 문구 그룹</a> · <a href="browser/findings.json">브라우저 재현 기록</a> · <a href="engine/run.json">엔진 실행 정보</a></p></main></html>'
    (out/'report.html').write_text(html,encoding='utf-8')
    print(json.dumps(dict(measures=measures,scenarios=experiments,issues=len(findings)),ensure_ascii=False))

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--root',default='.');ap.add_argument('--source',required=True);ap.add_argument('--engine',required=True);ap.add_argument('--out',required=True);main(ap.parse_args())
