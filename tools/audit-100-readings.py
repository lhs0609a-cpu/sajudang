"""Read-only 100-chart production audit. Synthetic data; no orders or charges."""
from pathlib import Path
from datetime import date, datetime, timezone
from concurrent.futures import ThreadPoolExecutor, as_completed
from collections import Counter, defaultdict
from urllib.request import Request, urlopen
from html import unescape
import json, re, sys, random, time, subprocess, shlex

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/quality-100-20261014'
OUT.mkdir(exist_ok=True,parents=True)
BASE='https://saju.megaload.co.kr'
manifest=json.loads((ROOT/'output/reason-depth-20261013/release-manifest.json').read_text(encoding='utf-8'))
sys.path.insert(0,str(Path(manifest['release'])/'services/api'))
from quality_revision import source_fingerprint
from engine.calendar import build_chart
from engine.features import build_features, Features
from engine.rule_reading import analyze, RuleContext
from engine.personal_portrait import select
from engine.self_knowledge import build
from engine.concern_reading import present_hook_segments
from engine.report import build_report
from engine.mbti_reading import TYPES

def plain(s): return ' '.join(unescape(re.sub('<[^>]+>',' ',s)).split())
def api(path,body):
    for attempt in range(3):
        try:
            with urlopen(Request(BASE+'/api/backend/v1/'+path,data=json.dumps(body).encode(),headers={'Content-Type':'application/json','Origin':BASE}),timeout=60) as r: return json.load(r)
        except Exception:
            if attempt==2: raise
            time.sleep(1+attempt)

assert source_fingerprint(manifest['release'])==manifest['fingerprint']
code="import sys,json;sys.path.insert(0,'/app/services/api');from quality_revision import source_fingerprint;from engine.first_reading_teaser import VERSION;print(json.dumps({'fingerprint':source_fingerprint(),'first_version':VERSION}))"
r=subprocess.run(['fly.exe','ssh','console','--app','sajudang-api','-C','python -c '+shlex.quote(code)],capture_output=True,text=True,encoding='utf-8',timeout=60,creationflags=subprocess.CREATE_NO_WINDOW)
assert r.returncode==0,r.stderr
runtime=next(json.loads(x) for x in r.stdout.splitlines() if x.startswith('{'))
assert runtime['fingerprint']==manifest['fingerprint']
(OUT/'runtime.json').write_text(json.dumps(runtime,indent=2),encoding='utf-8')

plan_path=OUT/'sampling-plan.json'
if plan_path.exists():
    plan=json.loads(plan_path.read_text(encoding='utf-8'))
else:
    rng=random.Random(20261014);buckets=defaultdict(list);seen=set();attempts=0
    while sum(map(len,buckets.values()))<100 and attempts<10000:
        attempts+=1
        y=rng.randint(1960,2006);m=rng.randint(1,12);d=rng.randint(1,28)
        if (y,m,d) in seen:continue
        seen.add((y,m,d));known=attempts%5!=0;hour=rng.randrange(24) if known else None
        sex='F' if attempts%2 else 'M';minute=rng.choice([0,15,30,45]) if known else None
        f=build_features(build_chart(y,m,d,hour,minute,sex,known,city='서울'),as_of=date(2026,10,14))
        q=select(analyze(f,'pungun','money',{'choice':'pay'}));pair=(q.primary,q.secondary)
        if pair[1] is None or len(buckets[pair])>=5:continue
        buckets[pair].append(dict(year=y,month=m,day=d,hour=hour,minute=minute,sex=sex,hour_known=known,birth_city='서울'))
    assert len(buckets)==20 and all(len(v)==5 for v in buckets.values())
    concerns=['money']*20+['work']*20+['love']*20+['people']*15+['dir']*15+['health']*5+['real_estate']*5
    rng.shuffle(concerns)
    topics={
      'money':[{'choice':'pay','choice3':'earn'},{'choice':'pay','choice3':'debt'},{'choice':'biz','choice4':'shared'},{'choice':'invest','choice4':'unclear'}],
      'work':[{'choice':'exam','choice3':'skill'},{'choice':'org','choice2':'pay'},{'choice':'move','choice3':'boss'},{'choice':'rest','choice3':'energy'}],
      'love':[{'choice':'dating','choice2':'talk'},{'choice':'conflict','choice2':'trust'},{'choice':'broke'},{'choice':'marriage','choice2':'family_money'}],
      'people':[{'choice':'home','choice2':'boundary'},{'choice':'work','choice2':'conflict'},{'choice':'old','choice2':'oneway'}],
      'dir':[{'choice':'stay','choice3':'money'},{'choice':'move','choice3':'info'},{'choice':'move','choice3':'people'}],
      'health':[{}], 'real_estate':[{}]}
    cases=[];types=sorted(TYPES)
    for pair,births in sorted(buckets.items()):
        for birth in births:
            i=len(cases);c=concerns[i]
            cases.append(dict(id=f'C{i+1:03}',birth=birth,pair=list(pair),mbti=None if i%10==9 else types[i%16],concern=c,topic=topics[c][i%len(topics[c])],choice='a' if i%2==0 else 'b'))
    plan=dict(seed=20261014,created_at=datetime.now(timezone.utc).isoformat(),design='20 ordered natal role pairs x 5 different births; not population-representative',candidate_draws=attempts,cases=cases)
    plan_path.write_text(json.dumps(plan,ensure_ascii=False,indent=2),encoding='utf-8')

def run(case):
    target=OUT/'cases'/f'{case["id"]}.json'
    if target.exists():return json.loads(target.read_text(encoding='utf-8'))
    chart=api('chart',case['birth']);f=Features(**chart['features'])
    p=analyze(f,'pungun',case['concern'],case['topic']);p.packet['self_mbti']=case['mbti'];item=build(p)
    q=select(p);assert [q.primary,q.secondary]==case['pair']
    args=dict(chart_id=chart['chart_id'],lens_id='pungun',concern=case['concern'],axis4=case['mbti'])
    hook=api('hook',dict(args,topic=case['topic']))
    extras={'topic':case['topic'],'self_knowledge':{'id':item['id'],'answer':'yes','choice':case['choice']}}
    report=api('report',dict(args,tier='free',extras=extras))
    ctx=RuleContext(f,'pungun',case['concern'],case['topic']);ctx.axis4=case['mbti']
    expected_hook=present_hook_segments(ctx,[])
    assert [s['reader_html'] for s in hook['segments']]==[s['reader_html'] for s in expected_hook]
    core=next(c['reader_html'] for c in report['cuts'] if c['id']=='spine_depth')
    reading=json.loads(unescape(re.search(r'data-self-reading="([^"]+)"',core).group(1)))
    assert reading['narrative']==item['narrative']
    full=build_report(f,chart['chart_id'],'pungun','one',case['concern'],axis4=case['mbti'],extras=extras)
    # Controlled comparisons: birth changes while MBTI/concern/reason remain fixed.
    fixed=analyze(f,'pungun','money',{'choice':'pay'});fixed.packet['self_mbti']='INFP';fixed_item=build(fixed)
    changed=analyze(f,'pungun',case['concern'],case['topic']);changed.packet['self_mbti']='ESTJ' if case['mbti']!='ESTJ' else 'INFP'
    mbti_other=build(changed)
    c2='love' if case['concern']!='love' else 'work'
    changed_concern=analyze(f,'pungun',c2,{});changed_concern.packet['self_mbti']=case['mbti']
    concern_other=build(changed_concern)
    row=dict(**case,chart_id=chart['chart_id'],features=chart['features'],price=report['lens'].get('price'),version=report['reading_basis']['version'],
       first=[plain(s['reader_html']) for s in hook['segments']],reading=reading,paid_offer=report['free_journey'].get('paid'),locked=report['locked'],
       paid_local=[dict(id=c['id'],title=c['title'],text=plain(c['reader_html']),html=c['reader_html']) for c in full['cuts'] if c['id'] not in [x['id'] for x in report['cuts']]],
       first_exact=True,free_narrative_exact=True,controlled_fixed=fixed_item['narrative'],
       changed_mbti=mbti_other['narrative'],changed_concern=concern_other['narrative'])
    target.parent.mkdir(exist_ok=True)
    target.write_text(json.dumps(row,ensure_ascii=False,indent=2),encoding='utf-8')
    return row

rows=[];errors=[]
with ThreadPoolExecutor(max_workers=3) as pool:
    futures={pool.submit(run,c):c for c in plan['cases']}
    for future in as_completed(futures):
        case=futures[future]
        try: rows.append(future.result())
        except Exception as e: errors.append(dict(id=case['id'],error=repr(e)))
        if (len(rows)+len(errors))%10==0:print(f'Completed {len(rows)} / 100; errors {len(errors)}',flush=True)
(OUT/'errors.json').write_text(json.dumps(errors,ensure_ascii=False,indent=2),encoding='utf-8')
assert len(rows)==100 and not errors,errors[:3]
rows.sort(key=lambda x:x['id'])
(OUT/'samples.json').write_text(json.dumps(rows,ensure_ascii=False),encoding='utf-8')
print(json.dumps(dict(success=len(rows),prices=dict(Counter(str(r['price']) for r in rows)),concerns=dict(Counter(r['concern'] for r in rows)),pairs=len(set(tuple(r['pair']) for r in rows))),ensure_ascii=False),flush=True)
