"""Inspect authored coverage and actual birth-chart differentiation, not accuracy."""
import argparse,dataclasses,hashlib,html,json,re,sys
from collections import Counter,defaultdict
from datetime import date,timedelta
from pathlib import Path

parser=argparse.ArgumentParser();parser.add_argument('--root',type=Path,required=True);parser.add_argument('--out',type=Path,required=True)
args=parser.parse_args();sys.path.insert(0,str(args.root/'services/api'));args.out.mkdir(parents=True,exist_ok=True)
from engine.calendar import build_chart
from engine.features import build_features
from engine.rule_reading import analyze,core,NAMES
from engine import personal_portrait as portrait,portrait_library as lib
from engine import portrait_combinations as combos
from engine import portrait_month_library as month_lib,period_questions
from engine import portrait_position_library as position_lib
from engine.rule_speech import render as speech

patterns=Counter();modes=Counter();gods=Counter();signatures=set();texts=set();old=defaultdict(set);examples={};lengths=[];failures=[]
per_concern=defaultdict(set);headlines=set();directions=Counter()
collision_births=defaultdict(list)
for i in range(1200):
    born=date(1970,1,1)+timedelta(days=i*13)
    hour=None if i%3==0 else (i*7)%24
    f=build_features(build_chart(born.year,born.month,born.day,hour,0 if hour is not None else None,'F' if i%2 else 'M',hour is not None),as_of=date(2026,10,6))
    reference=None
    for concern in NAMES:
        p=analyze(f,'pungun',concern);q=portrait.select(p)
        if reference is None:reference=q
        assert q==reference,'Survey changed the natal portrait'
        body=portrait.render(p);main=body.split('<details')[0];text=re.sub('<[^>]+>','',main)
        assert len(text)<2300,(born,concern,len(text))
        assert not any(x in main for x in ('천간','지장간','신약','신강','본기'))
        assert all(p.facts[x]['kind']=='calculation' and not x.startswith('period.') for x in q.evidence_ids)
        assert p.facts['role.'+q.primary]['value']['mode']!='absent'
        lengths.append(len(text));texts.add(hashlib.sha256(text.encode()).hexdigest())
        per_concern[concern].add(hashlib.sha256(text.encode()).hexdigest())
        if concern=='money':
            collision_births[text].append(born.isoformat())
            headlines.add(portrait.heading(p));directions[q.primary+'/'+str(q.secondary)]+=1
            key='/'.join(q.pattern_key);patterns[key]+=1;modes[q.mode]+=1;gods['/'.join(q.gods)]+=1
            signatures.add((q.primary,q.secondary,q.mode,q.counter,q.gods,q.variant,p.facts['role.'+q.secondary]['value']['mode'] if q.secondary else ''))
            old[p.decision].add(key)
            month=month_lib.select(p)
            sample_key='/'.join(month['key']) if month else key
            if sample_key not in examples and len(examples)<24:
                examples[sample_key]={'birth':f'{born.isoformat()} · '+('시간 모름' if hour is None else f'{hour:02}:00')+(' · 여성' if i%2 else ' · 남성'),
                    'pillars':' '.join(x['gz'] for x in f.pillars),'features':f,'pattern':key,'old_rule':p.decision}

samples=[]
for sample in examples.values():
    f=sample.pop('features');sample['readings']={}
    for concern in NAMES:
        p=analyze(f,'pungun',concern)
        sample['readings'][concern]={'html':speech(core(p),'pungun'),'audit':portrait.audit(p),'title':portrait.heading(p)}
    samples.append(sample)

library=[]
def add(kind,key,value):
    if dataclasses.is_dataclass(value):value=dataclasses.asdict(value)
    if isinstance(value,str):value={'text':value}
    if isinstance(value,tuple):value={str(i):x for i,x in enumerate(value)}
    library.append({'kind':kind,'key':key,'paragraphs':value})
for key,p in lib.PATTERNS.items():
    if len(key)==1:add('하나의 중심 성향',' · '.join(key),p)
for group,mapping in lib.PLACEMENTS.items():
    for mode,row in mapping.items():add('드러나는 방식',group+' · '+mode,row)
for concern,mapping in lib.APPLICATIONS.items():
    for group,row in mapping.items():add('고민별 적용',NAMES[concern]+' · '+group,row)
for title,mapping in [('돈 남기기',lib.SAVING),('시험',lib.EXAMS),('투자 조건 확인',lib.INVESTING)]:
    for group,row in mapping.items():add('세부 고민',title+' · '+group,row)
for key,row in lib.GOD_DETAILS.items():add('십신별 세부 성향',key,row)
for key,row in lib.COUNTERS.items():add('반대 근거',key,row)
for key,row in lib.LEADING.items():add('조합의 우선순위',key,row)
for key,row in combos.DIRECTED.items():add('중심 역할에 따른 방향별 조합',' → '.join(key),row)
for key,row in combos.CAPACITY.items():add('감당할 범위에 따른 조언',key,row)
for key,row in combos.DAY_DETAILS.items():add('일지의 중심 글자별 해석',key,row)
for key,row in combos.SECONDARY_DETAILS.items():add('두 번째 역할의 세부 십신',key,row)
for key,row in month_lib.READINGS.items():add('월주의 겉글자와 안쪽 중심 글자',' → '.join(key),row)
for key,row in period_questions.QUESTIONS.items():add('유료 질문과 실제 답의 연결',' · '.join(key),row)
for key,row in position_lib.YEAR.items():add('년지 중심 글자로 읽는 기준',key,row)
for key,row in position_lib.HOUR.items():add('시지 중심 글자로 읽는 기준',key,row)
for positions,context in combos.CONTACT_CONTEXT.items():
    for relation,(title,explanation,action) in combos.CONTACT_READINGS.items():
        add('실제 글자의 관계와 위치',' · '.join(positions)+' / '+relation,(title,context+explanation,action))
metrics={'scope':'1200 synthetic birth inputs × 7 concerns; structural and content checks, not real-world predictive validation',
 'birth_inputs':1200,'concern_cases':len(lengths),'natal_patterns':dict(patterns),'observed_combinations':len(signatures),
 'distinct_visible_readings':len(texts),'primary_placement':dict(modes),'ten_god_variants':dict(gods),
 'distinct_readings_per_concern':{c:len(v) for c,v in per_concern.items()},
 'distinct_headlines':len(headlines),'directed_combinations':dict(directions),
 'duplicate_body_groups':sum(len(v)>1 for v in collision_births.values()),
 'births_sharing_visible_body':sum(len(v) for v in collision_births.values() if len(v)>1),
 'old_rule_to_new_patterns':{k:sorted(v) for k,v in old.items()},'visible_chars':{'min':min(lengths),'max':max(lengths),'mean':round(sum(lengths)/len(lengths))},
 'authored_units':len(library),'authored_chars':sum(len(v) for row in library for v in row['paragraphs'].values()),'failures':failures}
(args.out/'audit.json').write_text(json.dumps(metrics,ensure_ascii=False,indent=2),encoding='utf-8')
(args.out/'samples.json').write_text(json.dumps(samples,ensure_ascii=False,indent=2),encoding='utf-8')
(args.out/'authored-library.json').write_text(json.dumps(library,ensure_ascii=False,indent=2),encoding='utf-8')
css='''*{box-sizing:border-box}body{background:#141d17;color:#ede8d9;margin:0;font:17px/1.85 "Malgun Gothic",sans-serif}main{max-width:1120px;margin:auto;padding:32px 24px}h1{font-size:clamp(28px,4vw,42px);line-height:1.5}h2{font-size:25px;line-height:1.6}h3{margin-top:32px;font-size:20px}p{word-break:keep-all;overflow-wrap:anywhere}small,.muted{color:#b7b9a6}select,input,button{font:inherit;background:#253429;border:1px solid #807958;color:#eee9db;border-radius:8px;padding:9px;max-width:100%}nav{display:flex;flex-wrap:wrap;gap:12px;position:sticky;top:0;background:#141d17f5;padding:14px 0;z-index:2}article{padding:26px;border:1px solid #615f45;border-radius:16px;margin:22px 0}a{color:#e5cc8c}details{border:1px solid #625f43;padding:16px;border-radius:12px;margin:20px 0}summary{cursor:pointer;color:#e5cc8c}code{white-space:pre-wrap;overflow-wrap:anywhere}.portrait-verdict{color:#efd9a4}.portrait-overline,.portrait-scope{font-size:14px;color:#b7b9a6}label{display:flex;flex-direction:column;font-size:14px}.compare{display:grid;grid-template-columns:1fr 1fr;gap:20px}.compare article{padding:20px}@media(max-width:760px){.compare{grid-template-columns:1fr}main{padding:20px 16px}}'''
data=json.dumps(samples,ensure_ascii=False).replace('<','\\u003c')
names=json.dumps(NAMES,ensure_ascii=False)
page='''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>성신당 · 사주별 무료 풀이 비교</title><style>'''+css+'''</style><main><p>풍운도령 · 개인화 개편 검토</p><h1>같은 고민, 다른 사주.<br>첫 결론부터 비교해 보세요.</h1><p>실제 사주 계산에 넣은 검토용 출생 정보입니다. 같은 고민으로 두 사주를 나란히 읽을 수 있습니다. 성향은 전통적 해석이며 실제 인물의 경험을 검증한 자료는 아닙니다.</p><p><a href="library.html">미리 작성한 해석 자료 전체 보기</a> · <a href="audit.json">검증 결과</a></p><nav><label>고민<select id="concern"></select></label><label>첫 사주<select id="left"></select></label><label>비교할 사주<select id="right"></select></label></nav><div class="compare"><div id="a"></div><div id="b"></div></div></main><script>const samples='''+data+''',names='''+names+''';const el=id=>document.getElementById(id);for(const [id,name]of Object.entries(names)){let o=new Option(name,id);el('concern').add(o)}for(const id of ['left','right'])samples.forEach((s,i)=>el(id).add(new Option(s.birth+' / '+s.pattern,i)));el('right').value=Math.min(1,samples.length-1);function draw(){for(const [pick,target]of [['left','a'],['right','b']]){const s=samples[Number(el(pick).value)],r=s.readings[el('concern').value];el(target).innerHTML='<p class="muted">'+s.birth+'<br>'+s.pillars+'</p><article>'+r.html+'</article><details><summary>어떤 근거로 선택했나요?</summary><code></code></details>';el(target).querySelector('code').textContent=JSON.stringify(r.audit,null,2)}}for(const id of ['left','right','concern'])el(id).onchange=draw;draw();</script></html>'''
(args.out/'compare.html').write_text(page,encoding='utf-8')
cards=''.join('<article data-kind="'+html.escape(row['kind'])+'"><small>'+html.escape(row['kind'])+'</small><h2>'+html.escape(row['key'])+'</h2>'+''.join('<p>'+html.escape(v)+'</p>' for v in row['paragraphs'].values())+'</article>' for row in library)
page='''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>성신당 · 개인화 해석 자료</title><style>'''+css+'''</style><main><p><a href="compare.html">실제 사주별 결과 비교하기</a></p><h1>개인화 해석 자료 전체</h1><p>'''+str(len(library))+'개 해석 단위 · '+format(metrics['authored_chars'],',')+'''자. 사주에서 관측한 조합·위치·역할에 맞는 내용만 선택됩니다. 조합 수를 실제 개인 수나 적중률로 표시하지 않습니다.</p><nav><input id="search" aria-label="해석 검색" placeholder="돈, 책임, 준비 등 검색"></nav><div id="cards">'''+cards+'''</div></main><script>document.getElementById('search').oninput=e=>document.querySelectorAll('article').forEach(a=>a.hidden=!a.textContent.includes(e.target.value));</script></html>'''
(args.out/'library.html').write_text(page,encoding='utf-8')
print(json.dumps(metrics,ensure_ascii=False))
