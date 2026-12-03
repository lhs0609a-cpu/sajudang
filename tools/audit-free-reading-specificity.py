"""Read-only audit of fixed prose, answer sensitivity and repeated paragraphs."""
from pathlib import Path
import sys,json,re,hashlib
from collections import Counter
from datetime import date
from html import unescape,escape

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'services/api'))
from engine.calendar import build_chart
from engine.features import build_features
from engine.reading_context import ReadingContext,FOCUS
from engine.free_answers import answer,GOALS
from engine.free_consultation import build,case,specialist,CASES,PERSPECTIVES
from engine.concern_reading import NAMES
from engine.topic import ask_spec
from engine.report import build_report

OUT=ROOT/'output/free-reading-specificity-20261004'
OUT.mkdir(parents=True,exist_ok=True)
def features(year,month,day):
    return build_features(build_chart(year,month,day,None,None,'F',False),as_of=date(2026,10,4))
def plain(s):return re.sub(r'\s+',' ',unescape(re.sub('<[^>]+>','',s))).strip()
def paragraphs(s):return [plain(p) for p in re.findall(r'<p\b[^>]*>(.*?)</p>',s,re.S) if len(plain(p))>=25]
def digest(s):return hashlib.sha256(s.encode()).hexdigest()[:12]
charts=[features(1975+i*2,1+i%12,3+i) for i in range(12)]
f=features(1993,11,25)
topics={}
for concern in NAMES:
    spec=ask_spec(concern)
    topics[concern]={('choice' if n==1 else f'choice{n}'):spec['options'+('' if n==1 else str(n))][0]['id'] for n in range(1,4)}
    topics[concern].update(choice4='ready',choice5='compare')
samples=[]; birth_sensitivity=[]
for concern in NAMES:
    topic=topics[concern]
    variants=[answer(ReadingContext(chart,'pungun',concern,topic)) for chart in charts]
    birth_sensitivity.append({'concern':concern,'charts':len(charts),'distinct_chart_signatures':len({str(ReadingContext(chart,'pungun',concern,topic).signature()) for chart in charts}),'distinct_core_answers':len(set(variants))})
    answers=[]
    for lens in FOCUS:
        ctx=ReadingContext(f,lens,concern,topic)
        core_answer=answer(ctx);answers.append(core_answer)
        body=build(ctx)
        report=build_report(f,'specificity-audit',lens,'free',concern,extras={'topic':topic})
        core=next(c for c in report['cuts'] if c['id']=='spine_depth')
        rendered=core.get('reader_html') or core['html']
        ps=paragraphs(rendered);counts=Counter(ps)
        duplicated=[{'text':p,'count':n} for p,n in counts.items() if n>1]
        samples.append({'concern':concern,'lens':lens,'topic':topic,'core_answer':core_answer,
            'core_answer_occurrences_in_authored_body':body.count(core_answer),
            'rendered_duplicate_paragraphs':duplicated,
            'rendered_paragraphs':len(ps),
            'rendered_core_digest':digest(rendered)})
    birth_sensitivity[-1]['distinct_core_answers_across_20_characters']=len(set(answers))
result={'scope':'20 characters x 7 concerns; one fixed situation per concern; 12 birth charts per concern; hour unknown; as_of 2026-10-04',
    'production_changed':False,
    'fixed_banks':{'situations':sum(map(len,CASES.values())),'character_perspectives':len(PERSPECTIVES),'goal_answers':sum(map(len,GOALS.values()))},
    'sensitivity':birth_sensitivity,
    'rendered_reports':len(samples),
    'reports_with_exact_repeated_paragraphs':sum(bool(s['rendered_duplicate_paragraphs']) for s in samples),
    'core_answer_occurrence_counts':dict(Counter(s['core_answer_occurrences_in_authored_body'] for s in samples)),
    'samples':samples}
(OUT/'audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
rows=''.join('<tr><td>'+escape(NAMES[r['concern']])+'</td><td>'+str(r['distinct_chart_signatures'])+'</td><td>'+str(r['distinct_core_answers'])+'</td><td>'+str(r['distinct_core_answers_across_20_characters'])+'</td></tr>' for r in birth_sensitivity)
example=next(s for s in samples if s['concern']=='money' and s['lens']=='pungun')
dups=''.join('<li>'+escape(d['text'])+' <b>('+str(d['count'])+'회)</b></li>' for d in example['rendered_duplicate_paragraphs'])
html='''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>무료 풀이 구체성 진단</title><style>body{max-width:980px;margin:40px auto;padding:20px;background:#f8f5ed;color:#26352a;font:16px/1.9 system-ui}td,th{padding:12px;border-bottom:1px solid #bbb;text-align:left}table{width:100%;border-collapse:collapse}li{margin:18px 0}code{overflow-wrap:anywhere}</style>
<h1>무료 풀이가 두루뭉술하게 들리는 원인</h1><p>운영 코드는 변경하지 않았습니다. 현재 코드의 실제 무료 본문을 20명 × 7개 고민으로 생성했습니다. 별도로 생년월일 12개를 바꾸되 세부 답변은 고정해 비교했습니다. 이 검사는 문장 구조와 입력 민감도 검사이며 사용자 만족도나 사주 해석의 사실성을 측정하지 않습니다.</p>
<h2>핵심 답은 사주와 캐릭터를 바꿔도 동일</h2><p>표의 ‘핵심 답’은 free_answers.answer가 반환하는 ‘그래서 그대의 질문에 드리는 답’입니다. 전체 본문이 모두 같다는 뜻은 아닙니다. 사주 위치 설명과 시기, 호칭 등은 달라집니다.</p><table><tr><th>고민</th><th>서로 다른 사주 구조</th><th>12개 사주의 핵심 답 종류</th><th>20명 캐릭터의 핵심 답 종류</th></tr>'''+rows+'''</table>
<h2>겹쳐 붙인 같은 답</h2><p>첫 풀이의 답 공개(payoff)와 기존 본문에서 같은 핵심 답·상담자 해석·판단 기준을 다시 삽입합니다. 140개 실제 렌더링 본문 중 '''+str(result['reports_with_exact_repeated_paragraphs'])+'''개에서 동일 문단이 반복됐습니다.</p><h3>돈 · 풍운도령 실제 반복 예</h3><ul>'''+dups+'''</ul>
<h2>구조적 문제</h2><ol><li>세부 선택지는 고정 문장 사전을 고릅니다. 핵심 답을 고르는 함수는 사주 구조나 캐릭터를 읽지 않습니다.</li><li>캐릭터별 문단은 이름당 고정 관점이며 돈·연애·일이 바뀌어도 같은 해석과 기준을 삽입합니다.</li><li>장점과 비용, 위로와 반례 허용을 순서대로 붙여 어떤 경험에도 적용할 수 있는 말처럼 들립니다.</li><li>사주 설명은 따로 붙지만 앞선 핵심 결론을 선택하거나 기각하는 데 연결되지 않습니다.</li><li>기존 테스트는 문장이 다르거나 선택 문구가 포함되는지를 주로 검사해, 핵심 결론이 입력 변화에 민감한지와 반복 여부를 놓쳤습니다.</li></ol>
<h2>수정 기준</h2><p>주어진 근거로 가장 먼저 읽을 해석 하나를 선택하고, 선택 이유와 제외한 해석을 붙여야 합니다. 정보가 부족하면 부족한 항목을 한 번만 밝혀야 합니다. 같은 답을 여러 제목으로 반복하지 않고, 캐릭터마다 실제로 다른 근거를 우선해 결론을 내도록 해야 합니다. 단정적인 예언을 늘리는 방식으로 해결할 문제는 아닙니다.</p><p><a href="audit.json">전체 비교 데이터</a></p></html>'''
(OUT/'audit.html').write_text(html,encoding='utf-8')
print(json.dumps({k:v for k,v in result.items() if k!='samples'},ensure_ascii=False))
