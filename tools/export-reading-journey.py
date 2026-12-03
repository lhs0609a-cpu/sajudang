"""Save a self-contained review of actual v5 reading responses, no customer data."""
import json
import sys
import os
from datetime import date
from html import escape
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'services/api'))
from engine.calendar import build_chart
from engine.features import build_features
from engine.report import build_report
from engine.guard import scan,SAFE_FALLBACK
from engine.reading_chapters import TITLES
from engine.topic import ask_spec
from engine.character_consultation import enrich_spec


def main():
    edition=os.environ.get('READING_REVIEW_EDITION','v5')
    out=ROOT/f'output/reading-journey-{edition}'
    out.mkdir(parents=True,exist_ok=True)
    profiles=json.loads((ROOT/'apps/web/lib/character-profiles.json').read_text('utf-8'))
    cases=[('1993.11.25 · 여성 · 시간 미상',(1993,11,25,None,None,'F',False)),
           ('1993.11.25 · 여성 · 15:55',(1993,11,25,15,55,'F',True)),
           ('1975.05.17 · 남성 · 08:30',(1975,5,17,8,30,'M',True)),
           ('1900.01.01 · 여성 · 시간 미상',(1900,1,1,None,None,'F',False))]
    dataset=[];checked=0
    for label,birth in cases:
        f=build_features(build_chart(*birth),as_of=date(2026,9,30))
        for lens,profile in profiles.items():
            concern=(profile['concerns'] or ['work'])[0]
            spec=enrich_spec(ask_spec(concern),lens,concern)
            topic={('choice' if n==1 else f'choice{n}'):spec['options' if n==1 else f'options{n}'][0]['id'] for n in range(1,6)}
            report=build_report(f,'review-synthetic',lens,'all',concern,extras={'topic':topic})
            cuts=[]
            for c in report['cuts']:
                visible=c['reader_html'].split('<details')[0]
                if c['id'] in TITLES or c['id'] in ('spine_depth','spine_scene','why','daeun_now','yongsin'):
                    assert not scan(visible),(lens,c['id'])
                    assert SAFE_FALLBACK not in visible,(lens,c['id'])
                cuts.append({'id':c['id'],'title':c['reader_title'],'html':c['reader_html'],
                             'summary':c.get('reader_summary'),'evidence':c.get('reader_evidence')})
                checked+=1
            dataset.append({'case':label,'lens':lens,'name':report['lens']['name'],
                            'concern':concern,'basis':report['reading_basis'],'cuts':cuts})
    audit_path=ROOT/f'output/personalization-audit/journey-{edition}/summary.json'
    audit=json.loads(audit_path.read_text('utf-8')) if audit_path.exists() else {}
    stats={'review_reports':len(dataset),'review_chapters':checked,'synthetic_cases':len(cases),
           'population_reports':audit.get('count'), 'normalized_full':audit.get('normalized_full'),
           'scope':'실제 API 조립 함수를 사용한 합성 입력 검토본. 운영 배포 및 예측 정확도 검증과는 별개.'}
    (out/'validation.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2),encoding='utf-8')
    (out/'design.html').write_text('''<!doctype html><html lang="ko"><meta charset="utf-8"><title>사주 풀이 전체 단계 설계</title>
    <style>body{max-width:900px;margin:50px auto;padding:24px;background:#f6f3eb;color:#20382c;font:17px/1.85 system-ui}h1{font-size:38px}h2{margin-top:36px}li{margin:12px 0}table{border-collapse:collapse;width:100%}td,th{padding:12px;border:1px solid #c7ccbd;text-align:left}</style>
    <h1>사주 풀이 전체 단계 설계·구현</h1><p>2026-09-30 · 전통 해석의 조건을 투명하게 드러내는 서비스</p>
    <h2>기존 문제</h2><ul><li>캐릭터 소개가 달라도 공통 문단과 소수 결론으로 다시 합쳐졌습니다.</li>
    <li>겉으로 세는 글자 수가 같으면 지장간·위치의 차이를 충분히 설명하지 못했습니다.</li>
    <li>첫 세 답과 뒤 두 답이 서로 다른 경로로 처리되어 실제 답이 일부 단계에서 빠질 수 있었습니다.</li>
    <li>무료 요약은 예전 원문, 상세 화면은 쉬운 풀이를 읽어 서로 다른 결론을 보여 줄 수 있었습니다.</li>
    <li>1900년 1월 입력은 전년도 절기를 불러오지 못했습니다. 유료 맛보기의 분량은 표시되는 새 풀이와 달랐습니다.</li></ul>
    <h2>구현 구조</h2><table><tr><th>단계</th><th>반영한 근거와 동작</th></tr>
    <tr><td>입력·계산</td><td>1900~2100 입력 범위를 유지하고, 1900년 1월에 필요한 1899년 절기를 내부 계산에 포함합니다. 엔진 판을 0.3.2로 올려 기존 갱신 경로로 재계산합니다. 결제·명식 식별자는 유지합니다.</td></tr>
    <tr><td>요청별 해석 맥락</td><td>다섯 역할마다 기본 집계·윗줄 위치·지장간 위치·월지 본기를 구분합니다. 겉과 안 모두, 겉만, 안만, 확인되지 않음의 네 배치를 강약·고민·캐릭터 관점과 함께 읽습니다.</td></tr>
    <tr><td>첫 풀이·요약</td><td>전체 리포트와 같은 판단·근거를 사용합니다. 요약 전용 필드로 HTML 문단 순서에 기대는 연결을 줄이고, 첫 풀이 캐시 판도 갱신했습니다. 명시적 반대 응답의 대안 풀이 경로는 유지합니다.</td></tr>
    <tr><td>실제 상황</td><td>첫 세 질문은 기존 고민별 근거 선택표와 연결합니다. 다섯 답을 모두 표시하며, 문항별로 유효한 답만 받습니다. 다른 답이 오래된 값이어도 유효한 거절·휴식 답은 지우지 않습니다.</td></tr>
    <tr><td>상세 해석</td><td>성향·관계·고민의 비중·역할의 결합·도움·배경·시기·희망·마무리 등 15개 항목을 역할이 다른 장으로 구성했습니다. 원인·현재 운·보완 항목도 실제 배치를 추가로 대조합니다.</td></tr>
    <tr><td>시기</td><td>각 대운의 역할을 태어난 구성 및 고민과 비교하고, 지지 충·합·반복이 닿는 생활 영역을 보여 줍니다. 첫 대운 전과 고령 입력에서 현재 구간을 지어내지 않습니다.</td></tr>
    <tr><td>행동·확인</td><td>직접 고른 답을 우선하는 행동 제안을 공유합니다. 첫 풀이, 핵심, 상황, 상세 원인, 현재 운, 이번 주 실천이 그 제안을 함께 사용합니다.</td></tr>
    <tr><td>유료 경계</td><td>기존 결제 자격과 잠금은 유지합니다. 새 풀이의 실제 분량을 세고, 맛보기는 최대 100자 및 본문 일부로 제한합니다.</td></tr></table>
    <h2>검증과 한계</h2><p>실제 달력으로 계산한 합성 사주를 사용합니다. 이름·숫자·한자를 바꾼 것만으로 차별화로 세지 않습니다. 동일 캐릭터·고민·다섯 답을 고정하고 출생 입력만 바꾸는 비교 결과는 validation.json과 모집단 감사 파일에 기록합니다.</p>
    <p>같은 해석 조건은 같은 설명을 받을 수 있습니다. 공통 계산 사실까지 억지로 다르게 쓰지 않습니다. 출력 차이는 예측 정확도나 주관적 품질이 1000배라는 증거가 아닙니다.</p>
    <p><a href="review.html">실제 풀이 80개 비교 열기</a></p></html>'''.replace('15개 항목',f'{len(TITLES)}개 항목'),encoding='utf-8')
    data=json.dumps(dataset,ensure_ascii=False).replace('<','\\u003c')
    page='''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>사주당 · 전체 단계 품질 검토</title><style>
    *{box-sizing:border-box}body{margin:0;background:#f5f2e9;color:#24392e;font-family:system-ui,sans-serif;line-height:1.8}header{background:#203d30;color:#f3eddc;padding:36px max(24px,calc((100vw - 1320px)/2))}h1{font-size:clamp(28px,4vw,44px);line-height:1.35;margin:12px 0}header p{margin:8px 0;color:#d6dece}.tag{font-size:12px;letter-spacing:2px;color:#dac894}.layout{max-width:1320px;margin:auto;display:grid;grid-template-columns:300px minmax(0,1fr);gap:28px;padding:28px 24px}aside{position:sticky;top:20px;height:calc(100vh - 40px);overflow:auto;background:#fffdf7;padding:22px;border:1px solid #d9decf;border-radius:16px}label{display:block;font-weight:650;margin:14px 0 6px}select{display:block;width:100%;padding:11px 10px;font:inherit;font-size:14px;border:1px solid #c4cdbd;background:white;border-radius:8px}nav button{display:block;width:100%;text-align:left;border:0;padding:10px;margin:4px 0;border-radius:8px;background:none;font:inherit;font-size:13px;color:#334d3b;cursor:pointer}nav button[aria-current=true]{background:#e4ecdf;font-weight:bold}.summary,article{padding:30px;background:#fffdf7;border:1px solid #d9decf;border-radius:16px;margin-bottom:24px;min-width:0}.summary{background:#e8eee0}h2{font-size:26px;line-height:1.5;margin:0 0 18px}h3{font-size:18px;line-height:1.55;margin:24px 0 10px}h4{font-size:16px}p{margin:12px 0;word-break:keep-all;overflow-wrap:anywhere}.muted{font-size:13px;color:#62735e}.proof{border-left:3px solid #95a581;padding-left:14px;font-size:14px}.actions{display:flex;gap:16px;flex-wrap:wrap}a{color:#55763c}.small{font-size:12px}details{border:1px solid #dbe0d4;background:#f5f6ef;padding:14px;border-radius:10px;margin:18px 0;font-size:14px}summary{cursor:pointer;font-weight:600}table{max-width:100%;border-collapse:collapse;font-size:13px;display:block;overflow:auto}td,th{border:1px solid #d4dacd;padding:8px}svg,img{max-width:100%;height:auto}.reader-break{display:block;margin-top:8px}.gl{font-style:normal;color:#6b795f;font-size:12px}article:focus{outline:2px solid #8caa75}@media(max-width:800px){.layout{display:block;padding:16px}aside{position:static;height:auto;margin-bottom:18px;padding:16px}nav{display:flex;overflow:auto;gap:8px}nav button{min-width:150px}.summary,article{padding:20px}h2{font-size:22px}}@media print{aside,header{display:none}.layout{display:block}details{display:none}article{break-inside:avoid}}
    </style></head><body><header><div class="tag">SAJUDANG · READING REVIEW V5</div><h1>내 사주의 근거를 따라<br>첫 문장부터 마지막 선택까지.</h1><p>20명 × 4가지 합성 사주 · 실제 리포트 조립 결과 · 운영 배포 전 검토본</p><div class="actions"><a style="color:#dac894" href="design.html">문제 진단과 구현 설계</a><a style="color:#dac894" href="validation.json">검증 기록</a></div></header><div class="layout"><aside><label for="lens">상담자</label><select id="lens"></select><label for="birth">출생 입력</label><select id="birth"></select><p id="concern" class="muted"></p><nav id="chapters" aria-label="풀이 항목"></nav></aside><main><section class="summary"><p class="tag" style="color:#687948">이번 풀이의 출발점</p><h2 id="headline"></h2><p id="proof" class="proof"></p><p id="answers" class="muted"></p><p class="small">이름·시각·숫자를 바꾼 장식 대신, 확인한 배치와 직접 고른 답을 함께 읽습니다.</p></section><div id="reading"></div></main></div><script id="data" type="application/json">'''+data+'''</script><script>
    const rows=JSON.parse(document.getElementById('data').textContent),lens=document.getElementById('lens'),birth=document.getElementById('birth');
    for(const row of rows){if(![...lens.options].some(o=>o.value===row.lens))lens.add(new Option(row.name,row.lens));if(![...birth.options].some(o=>o.value===row.case))birth.add(new Option(row.case,row.case));}
    function render(){const row=rows.find(r=>r.lens===lens.value&&r.case===birth.value),core=row.cuts.find(c=>c.id==='spine_depth');document.getElementById('headline').textContent=core.summary;document.getElementById('proof').textContent=core.evidence;document.getElementById('answers').textContent='직접 고른 답 · '+row.basis.input_answers.map(a=>a.label).join(' / ');document.getElementById('concern').textContent=row.basis.perspective;const target=document.getElementById('reading'),nav=document.getElementById('chapters');target.replaceChildren();nav.replaceChildren();for(const c of row.cuts){const art=document.createElement('article');art.id='chapter-'+c.id;art.tabIndex=-1;const title=document.createElement('h2');title.textContent=c.title;const content=document.createElement('div');content.innerHTML=c.html;art.append(title,content);target.append(art);const button=document.createElement('button');button.textContent=c.title;button.onclick=()=>{nav.querySelectorAll('button').forEach(b=>b.setAttribute('aria-current','false'));button.setAttribute('aria-current','true');art.scrollIntoView({behavior:'smooth',block:'start'});art.focus({preventScroll:true});};nav.append(button);}window.scrollTo(0,0);}
    lens.onchange=render;birth.onchange=render;render();window.reviewReady=true;
    </script></body></html>'''
    if edition!='v5':
        page=page.replace('REVIEW V5','REVIEW '+edition.upper())
        page=page.replace('내 사주의 근거를 따라','더 애쓸 일과 다르게 할 일을 나누어')
    (out/'review.html').write_text(page,encoding='utf-8')
    print(json.dumps(stats,ensure_ascii=False))


if __name__=='__main__':
    main()
