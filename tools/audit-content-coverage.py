"""Exhaustive supported concern/lens matrix; invariance flags are not accuracy scores."""
import os
os.environ['REDIS_URL']=''
os.environ['STORE_PATH']=''
import sys,json,gzip,traceback,hashlib
from pathlib import Path
from datetime import date
from dataclasses import asdict
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'services/api'))
from engine.calendar import build_chart
from engine.features import build_features
from engine.report import build_report
from engine.reading_context import ReadingContext
from engine.reading_insight import insight
from engine.topic import ask_spec,table
from engine.character_consultation import enrich_spec
from engine.summary import build_summary
from engine.daily import build_daily
from routers import hook
from schemas.api import HookRequest
import store

OUT=ROOT/os.environ.get('SJD_AUDIT_OUT','output/full-audit-20261001')
CONCERNS=['work','money','love','people','health','dir','real_estate']
PROFILES=json.loads((ROOT/'apps/web/lib/character-profiles.json').read_text(encoding='utf-8'))
FIXTURES=[(1993,11,25,None,None,'F',False),(1993,11,25,15,55,'F',True),(1985,3,8,None,None,'M',False),(1985,3,8,9,20,'M',True)]

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    from quality_revision import source_fingerprint
    start_revision=source_fingerprint(ROOT)
    rows=[]; errors=[]; partial=[]; ancillary=[]
    with gzip.open(OUT/'generated-evidence.jsonl.gz','wt',encoding='utf-8') as evidence:
        for fi,args in enumerate(FIXTURES):
            chart=build_chart(*args); f=build_features(chart,as_of=date(2026,10,1))
            hook.load_features=lambda _,f=f:asdict(f)
            for concern in CONCERNS:
                ancillary.append({'fixture':fi,'concern':concern,'daily':build_daily(f,date(2026,10,1),concern),'summary':build_summary(chart,f,concern)})
                for lid in PROFILES:
                    spec=enrich_spec(ask_spec(concern),lid,concern)
                    def choices(index):
                        return {('choice' if j==1 else f'choice{j}'):spec['options' if j==1 else f'options{j}'][index]['id'] for j in range(1,6)}
                    states={'none':None,'first':choices(0),'last':choices(-1),'fifth_only':{'choice5':spec['options5'][-1]['id']}}
                    for state,topic in states.items():
                        key={'fixture':fi,'lens':lid,'concern':concern,'state':state}
                        try:
                            ctx=ReadingContext(f,lid,concern,topic); ins=insight(ctx)
                            response=hook.post_hook(HookRequest(chart_id=f'audit-{fi}',lens_id=lid,concern=concern,topic=topic)).model_dump()
                            reports={tier:build_report(f,f'audit-{fi}',lid,tier,concern,extras={'topic':topic} if topic else None) for tier in ['free','all']}
                            evidence.write(json.dumps({**key,'topic':topic,'hook':response,'reports':reports},ensure_ascii=False)+'\n')
                            rows.append({**key,'primary':ctx.primary,'headline':ins['headline'],'scene':ins['scene'],'action':ctx.action,'review':ctx.review,'answers':ctx.answers,'hook_labels':[s['label'] for s in response['segments']],'extra_errors':{t:r.get('extra_error') for t,r in reports.items() if r.get('extra_error')}})
                        except Exception as exc:
                            errors.append({**key,'error':repr(exc),'trace':traceback.format_exc()})
                    for option in spec['options2']:
                        lone=ReadingContext(f,lid,concern,{'choice2':option['id']})
                        pair=ReadingContext(f,lid,concern,{'choice':spec['options'][0]['id'],'choice2':option['id']})
                        partial.append({'fixture':fi,'lens':lid,'concern':concern,'choice2':option['id'],'label':option['label'] if 'label' in option else option,'lone_primary':lone.primary,'paired_primary':pair.primary,'answer_retained':bool(lone.answers),'explicit_second_answer_group':table().get('SUB2_GRP',{}).get(concern,{}).get(option['id'])})
                store._mem.clear()
                print(f'fixture={fi} concern={concern} completed={len(rows)} errors={len(errors)}',flush=True)
    baseline={(r['fixture'],r['lens'],r['state']):r for r in rows if r['concern']=='work'}
    for r in rows:
        b=baseline.get((r['fixture'],r['lens'],r['state']),{})
        r['same_headline_as_work']=r['concern']!='work' and r['headline']==b.get('headline')
        r['same_action_as_work']=r['concern']!='work' and r['action']==b.get('action')
    pages=sorted(str(p.relative_to(ROOT)).replace('\\','/') for p in (ROOT/'apps/web/app').rglob('page.tsx'))
    result={'expected':len(FIXTURES)*len(CONCERNS)*len(PROFILES)*4,'completed':len(rows),'errors':errors,'lens_concern_pairs':len({(r['lens'],r['concern']) for r in rows}),'fixtures':FIXTURES,'states':['none','first','last','fifth_only'],'review_flags_not_defects':{'same_headline_as_work':sum(r['same_headline_as_work'] for r in rows),'same_action_as_work':sum(r['same_action_as_work'] for r in rows)},'partial_answer_cases':len(partial),'partial_primary_changes_when_first_added':sum(r['lone_primary']!=r['paired_primary'] for r in partial),'pages':pages,'source_sha256':{str(p.relative_to(ROOT)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest() for folder in ['services/api/engine','services/api/routers','apps/web/app','apps/web/components'] for p in (ROOT/folder).rglob('*') if p.suffix in ['.py','.tsx']},'limits':['Finite synthetic fixtures, not every birth chart or answer combination','Invariance is a review flag, not automatically an incorrect answer','No human accuracy or conversion score','No payment transactions']}
    for name,value in [('content-summary',result),('content-rows',rows),('partial-answers',partial),('daily-summary-evidence',ancillary)]:
        if name=='content-summary':
            value.update(source_revision_start=start_revision,source_revision_end=source_fingerprint(ROOT))
        (OUT/f'{name}.json').write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf-8')
    assert result['source_revision_start']==result['source_revision_end'],'Sources changed during audit'
    print(json.dumps({k:v for k,v in result.items() if k not in ['source_sha256','pages','errors']},ensure_ascii=False),flush=True)

if __name__=='__main__':main()
