"""Unique four-pillar engine audit + explicitly uncalibrated behavior scenarios."""
import argparse,collections,csv,gzip,hashlib,json,os,random,subprocess,sys,time
from datetime import date,timedelta,datetime,timezone
from html import escape
from html.parser import HTMLParser
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
TOPICS={'saving':('money',{'choice3':'keep'}),'money':('money',{'choice':'pay'}),'biz':('money',{'choice':'biz'}),'invest':('money',{'choice':'invest'}),'work':('work',{}),'exam':('work',{'choice':'exam'}),'love':('love',{}),'people':('people',{}),'dir':('dir',{}),'health':('health',{}),'real_estate':('real_estate',{})}
class Plain(HTMLParser):
 def __init__(self):super().__init__();self.parts=[]
 def handle_data(self,s):
  if s.strip():self.parts.append(s.strip())
def plain(s):
 p=Plain();p.feed(s);return '\n'.join(p.parts)
def digest(s):return hashlib.sha256(s.encode()).hexdigest()
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
def setup(source):
 sys.path.insert(0,str(source/'services/api'))
def worker(args):
 setup(Path(args.source))
 from engine.calendar import build_chart
 from engine.features import build_features
 from engine.rule_reading import analyze,RuleContext
 from engine.first_reading_teaser import segment
 from engine.self_knowledge import build
 from engine.self_current_problem import CASES,VERSION
 from engine.report import build_report
 from engine.guard import scan
 out=Path(args.out);rows=json.loads((out/'population.json').read_text(encoding='utf-8'))
 records=[];start=time.perf_counter()
 with gzip.open(out/f'texts-{args.worker}.jsonl.gz','wt',encoding='utf-8') as texts:
  for person in rows[args.worker::args.workers]:
   tick=time.perf_counter();record={'id':person['id'],'pillars':person['pillars'],'topic':person['topic']}
   try:
    y,m,d,h,minute,sex=person['birth']
    f=build_features(build_chart(y,m,d,h,minute,sex,True),as_of=date.fromisoformat(args.as_of))
    assert [p['gz'] for p in f.pillars]==person['pillars']
    concern,topic=TOPICS[person['topic']];p=analyze(f,'pungun',concern,topic);item=build(p)
    cases=list(CASES[person['topic']]);situation=cases[person['case_seed']%len(cases)];reason=person['reason']
    first=[segment(RuleContext(f,'pungun',concern,topic),stage)['html'] for stage in ('portrait','0','2')]
    initial=build_report(f,'synthetic-'+str(person['id']),'pungun','free',concern,extras={'topic':topic})
    raw=dict(id=item['id'],answer='unsure',problem=dict(version=VERSION,topic=person['topic'],situation=situation,reason=reason))
    selected=build_report(f,'synthetic-'+str(person['id']),'pungun','free',concern,extras={'topic':topic,'self_knowledge':raw})
    initial_core=plain(next(c['html'] for c in initial['cuts'] if c['id']=='spine_depth'))
    selected_core=plain(next(c['html'] for c in selected['cuts'] if c['id']=='spine_depth'))
    expected=CASES[person['topic']][situation]['reasons'][0 if reason=='a' else 1]
    assert expected['insight'] in selected_core and expected['action'] in selected_core
    assert selected['free_journey']['paid']['question']
    assert not scan(initial) and not scan(selected)
    first_text='\n\n'.join(plain(s) for s in first)
    body=dict(id=person['id'],pillars=person['pillars'],topic=person['topic'],situation=situation,reason=reason,headline=(item.get('opening') or {}).get('headline',item['headline']),first=first_text,free_initial=initial_core,free_selected=selected_core,free_all=[dict(id=c['id'],text=plain(c['html'])) for c in selected['cuts']],offer=selected['free_journey']['paid'],initial_offer=initial['free_journey'].get('paid'),price=selected['lens']['price'])
    texts.write(json.dumps(body,ensure_ascii=False)+'\n')
    record.update(ok=True,situation=situation,reason=reason,headline=(item.get('opening') or {}).get('headline',item['headline']),first_hash=digest(first_text),initial_hash=digest(initial_core),selected_hash=digest(selected_core),first_chars=len(first_text),initial_chars=len(initial_core),selected_chars=len(selected_core),all_free_chars=sum(len(c['text']) for c in body['free_all']))
   except Exception as e:record.update(ok=False,error=type(e).__name__+': '+str(e)[:300])
   record['local_ms']=round((time.perf_counter()-tick)*1000,2);records.append(record)
   if len(records)%250==0:
    write(out/f'progress-{args.worker}.json',dict(done=len(records),failures=sum(not r['ok'] for r in records),seconds=round(time.perf_counter()-start,1)))
 with gzip.open(out/f'metrics-{args.worker}.json.gz','wt',encoding='utf-8') as f:json.dump(records,f,ensure_ascii=False)
 write(out/f'progress-{args.worker}.json',dict(done=len(records),complete=True,failures=sum(not r['ok'] for r in records)))
def main(args):
 source=Path(args.source);setup(source)
 from engine.calendar import build_chart
 from quality_revision import source_fingerprint
 from engine.first_reading_teaser import VERSION as FIRST
 from engine.rule_reading import VERSION as READING
 out=Path(args.out);out.mkdir(parents=True,exist_ok=True)
 rng=random.Random(args.seed);births=set();pillars=set();population=[];attempts=0;start=time.perf_counter()
 topics=list(TOPICS);base=date(1960,1,1);span=(date(2007,12,31)-base).days+1
 while len(population)<args.count:
  day=base+timedelta(days=rng.randrange(span));hour=rng.randrange(12)*2+1
  birth=[day.year,day.month,day.day,hour,30,rng.choice(['F','M'])];attempts+=1
  chart=build_chart(*birth,True);key=tuple(p.gz for p in chart.pillars)
  if key in pillars:continue
  pillars.add(key);births.add(tuple(birth));i=len(population)
  population.append(dict(id=i,birth=birth,pillars=list(key),topic=topics[i%len(topics)],case_seed=rng.randrange(100000),reason=rng.choice(['a','b'])))
 write(out/'population.json',population)
 write(out/'run.json',dict(count=args.count,unique_four_pillars=len(pillars),rejected_duplicate_pillars=attempts-args.count,source=str(source),source_fingerprint=source_fingerprint(source),first_version=FIRST,reading_version=READING,seed=args.seed,as_of=args.as_of,started=datetime.now(timezone.utc).isoformat(),deployed=False,all_hours_known=True,lens='pungun',sampling='synthetic uniform birth dates 1960-2007, 12 birth times, balanced topics; not representative of actual visitors'))
 processes=[]
 for w in range(args.workers):
  log=open(out/f'worker-{w}.log','w',encoding='utf-8')
  cmd=[sys.executable,str(Path(__file__).resolve()),'--worker',str(w),'--workers',str(args.workers),'--source',str(source),'--out',str(out),'--as-of',args.as_of]
  process=subprocess.Popen(cmd,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0)
  processes.append((process,log))
 for process,log in processes:
  code=process.wait();log.close()
  if code:raise RuntimeError(f'worker failed: {code}')
 records=[]
 for w in range(args.workers):
  with gzip.open(out/f'metrics-{w}.json.gz','rt',encoding='utf-8') as f:records+=json.load(f)
 records.sort(key=lambda r:r['id']);assert len(records)==args.count
 assert len({tuple(r['pillars']) for r in records})==args.count
 ok=[r for r in records if r['ok']];fail=[r for r in records if not r['ok']]
 def distinct(key):
  c=collections.Counter(r[key] for r in ok)
  return dict(unique=len(c),duplicate_records=len(ok)-len(c),duplicate_record_percent=round(100*(len(ok)-len(c))/max(1,len(ok)),2),largest_group=max(c.values(),default=0))
 def spread(key):
  a=sorted(r[key] for r in ok)
  return dict(min=min(a,default=0),p50=a[len(a)//2] if a else 0,p95=a[min(len(a)-1,int(len(a)*.95))] if a else 0,max=max(a,default=0))
 scenarios=[];draws=random.Random(20261017);randoms=[[draws.random() for _ in range(3)] for _ in records]
 for label,rates in [('보수 가정',[.65,.55,.60]),('중간 가정',[.80,.72,.78]),('낙관 가정',[.90,.85,.90])]:
  counts=[0,0,0]
  for r,draw in zip(records,randoms):
   if not r['ok']:continue
   for j,rate in enumerate(rates):
    if draw[j]>=rate:break
    counts[j]+=1
  previous=args.count;stages=[];expected=float(args.count)
  for name,rate,count in zip(['첫풀이 읽기 완료','무료풀이 진입','무료 핵심풀이 읽기 완료'],rates,counts):
   expected*=rate
   stages.append(dict(stage=name,assumed_pass_rate=rate,reached=count,lost=previous-count,stage_dropout_percent=round(100*(previous-count)/max(1,previous),2),cumulative_dropout_percent=round(100*(args.count-count)/args.count,2),expected_without_errors=round(expected,1)));previous=count
  scenarios.append(dict(label=label,stages=stages))
 result=dict(population=args.count,unique_four_pillars=len(pillars),engine_success=len(ok),engine_failure=len(fail),failures=fail,elapsed_seconds=round(time.perf_counter()-start,1),distinctness={k:distinct(k) for k in ['headline','first_hash','initial_hash','selected_hash']},lengths={k:spread(k) for k in ['first_chars','initial_chars','selected_chars','all_free_chars']},local_pipeline_ms=spread('local_ms'),scenarios=scenarios,real_dropout_rate=None,calibration='None. Transition probabilities are arbitrary sensitivity assumptions, not estimates fitted to users or inferred from chart uniqueness.',completion_definition='Modeled reading of core interpretation; not purchase. Optional refusal/unknown answers are not counted as exits.',limitations=['Latest local snapshot, not deployed production','All users have known birth time; synthetic dates and equal topic weights','Engine execution is not a browser, concurrency load or human evaluation','Plain text includes collapsed content; char counts are not visible-screen reading time','All selected examples use valid a/b choices to audit branches; actual option fit and participation are unknown','Same output does not prove incorrectness; differing charts do not ensure individualized wording'])
 write(out/'results.json',result)
 with (out/'per-person.csv').open('w',encoding='utf-8-sig',newline='') as f:
  fields=['id','pillars','topic','ok','situation','reason','headline','first_hash','initial_hash','selected_hash','first_chars','initial_chars','selected_chars','all_free_chars','local_ms','error'];writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();writer.writerows(records)
 samples=[]
 for w in range(args.workers):
  with gzip.open(out/f'texts-{w}.jsonl.gz','rt',encoding='utf-8') as f:
   for line in f:
    r=json.loads(line)
    if r['id']<22:samples.append(r)
 samples.sort(key=lambda r:r['id'])
 html='<!doctype html><meta charset="utf-8"><title>서로 다른 사주 1만 건 이탈 시뮬레이션</title><style>body{max-width:1100px;margin:32px auto;padding:20px;font:16px/1.8 sans-serif;color:#222}table{border-collapse:collapse;width:100%;margin:20px 0}td,th{border:1px solid #ddd;padding:10px;text-align:left}pre{white-space:pre-wrap;font:inherit}.note{background:#fff2cb;padding:18px}summary{cursor:pointer}input{width:75px}</style>'
 html+=f'<h1>서로 다른 사주 {args.count:,}건 검증</h1><p class="note">실제 사람의 이탈률은 측정되지 않았습니다. 사주별 글은 실제 생성했고, 아래 이탈률은 임의의 통과 확률을 넣은 민감도 시뮬레이션입니다. 배포 전 로컬 개선본을 대상으로 했습니다.</p><p>서로 다른 사주팔자 {len(pillars):,}개 · 생성 성공 {len(ok):,} · 실패 {len(fail):,}</p><h2>이탈 가정별 결과</h2><table><tr><th>가정</th><th>첫풀이 완료</th><th>무료 진입</th><th>무료 핵심 읽기 완료</th><th>누적 이탈</th></tr>'
 for s in scenarios:html+='<tr><td>'+s['label']+'</td>'+''.join('<td>'+format(r['reached'],',')+'</td>' for r in s['stages'])+f'<td>{s["stages"][-1]["cumulative_dropout_percent"]}%</td></tr>'
 html+='</table><h2>직접 바꾸는 가정</h2><p>각 숫자는 직전 단계 대비 통과율입니다. 아래 결과는 난수 실험이 아닌 기대 인원입니다.</p><label>첫풀이 완료 <input id="a" type="number" min="0" max="100" value="80">%</label> <label>무료 진입 <input id="b" type="number" min="0" max="100" value="72">%</label> <label>무료 읽기 완료 <input id="c" type="number" min="0" max="100" value="78">%</label><p id="calc"></p>'
 html+='<script>function calc(){const rates=["a","b","c"].map(id=>Math.max(0,Math.min(100,Number(document.getElementById(id).value)))/100);const n='+str(args.count)+';const remain=n*rates[0]*rates[1]*rates[2];document.getElementById("calc").textContent="무료 핵심 읽기 완료 기대 인원: "+Math.round(remain).toLocaleString()+"명 / 누적 이탈 가정: "+((1-remain/n)*100).toFixed(2)+"%";}document.querySelectorAll("input").forEach(x=>x.addEventListener("input",calc));calc();</script>'
 html+='<h2>실제로 생성한 글의 중복</h2><p>HTML 속성·사용자 ID가 아닌 화면 문구를 비교했습니다. 중복 비율은 (전체 성공 건수 − 서로 다른 문구 수) ÷ 전체 성공 건수입니다. 중복이 곧 부정확함을 뜻하지는 않습니다.</p><table><tr><th>대상</th><th>서로 다른 글</th><th>중복 비율</th><th>최대 동일 문구 그룹</th></tr>'
 for key,label in [('headline','첫풀이 헤드라인'),('first_hash','첫풀이 3장 전문'),('initial_hash','답변 전 무료 핵심풀이'),('selected_hash','상황·이유 선택 후 무료 핵심풀이')]:
  d=result['distinctness'][key];html+=f'<tr><td>{label}</td><td>{d["unique"]:,}</td><td>{d["duplicate_record_percent"]}%</td><td>{d["largest_group"]:,}</td></tr>'
 html+='</table><h2>검토 샘플 22건</h2><p>전체 생성 글은 texts-*.jsonl.gz, 사주별 지표는 per-person.csv에 저장했습니다. 생년월일은 모두 합성 입력입니다.</p>'
 for r in samples:
  html+=f'<details><summary>#{r["id"]} · {escape(" ".join(r["pillars"]))} · {r["topic"]}/{r["situation"]}/{r["reason"]}</summary>'
  for k,label in [('first','첫풀이'),('free_initial','답변 전 무료'),('free_selected','답변 후 무료')]:html+='<h3>'+label+'</h3><pre>'+escape(r[k])+'</pre>'
  html+='</details>'
 html+='<h2>해석 범위</h2><p>사주가 전부 달라도 현재 해석은 한정된 성향·상황·이유 분기로 모입니다. 사주 고유성과 문구 개인화, 사람의 만족·이탈은 서로 다른 지표입니다. 이 실험으로 실제 이탈률이나 개선 전후 인과효과를 추정할 수 없습니다. 출생시간 미상·다른 상담자·실제 방문자 분포·모르겠다는 응답은 별도 검증이 필요합니다.</p>'
 (out/'report.html').write_text(html,encoding='utf-8')
 print(json.dumps(result,ensure_ascii=True),flush=True)
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--count',type=int,default=10000);ap.add_argument('--workers',type=int,default=4);ap.add_argument('--worker',type=int);ap.add_argument('--source',required=True);ap.add_argument('--out',required=True);ap.add_argument('--as-of',default=date.today().isoformat());ap.add_argument('--seed',type=int,default=20261016);args=ap.parse_args()
 if args.worker is not None:worker(args)
 else:main(args)
