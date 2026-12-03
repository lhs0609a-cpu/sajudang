"""Re-run precisely the prior 100 production feature sets on the candidate engine."""
from pathlib import Path
from html import unescape
import json,re,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'services/api'))
from engine.features import Features
from engine.rule_reading import analyze,RuleContext
from engine.self_knowledge import build
from engine.concern_reading import present_hook_segments
from engine.report import build_report
from engine.guard import scan
from quality_revision import source_fingerprint
OUT=ROOT/'output/personal-synthesis-20261014'
OUT.mkdir(parents=True,exist_ok=True);(OUT/'cases').mkdir(exist_ok=True)
old=json.loads((ROOT/'output/quality-100-20261014/samples.json').read_text(encoding='utf-8'))
def plain(s):return ' '.join(unescape(re.sub('<[^>]+>',' ',s)).split())
rows=[]
for oldrow in old:
    row={k:oldrow[k] for k in ('id','birth','pair','mbti','concern','topic','choice','chart_id','features')}
    f=Features(**row['features']);p=analyze(f,'pungun',row['concern'],row['topic']);p.packet['self_mbti']=row['mbti'];item=build(p)
    ctx=RuleContext(f,'pungun',row['concern'],row['topic']);ctx.axis4=row['mbti']
    hook=present_hook_segments(ctx,[])
    extras={'topic':row['topic'],'self_knowledge':dict(id=item['id'],answer='yes',choice=row['choice'])}
    free=build_report(f,row['chart_id'],'pungun','free',row['concern'],axis4=row['mbti'],extras=extras)
    full=build_report(f,row['chart_id'],'pungun','one',row['concern'],axis4=row['mbti'],extras=extras)
    core=next(c['reader_html'] for c in free['cuts'] if c['id']=='spine_depth')
    reading=json.loads(unescape(re.search(r'data-self-reading="([^"]+)"',core).group(1)))
    assert reading['narrative']==item['narrative']
    assert not scan(free) and not scan(full)
    assert full['decision_workbench'] is None
    fixed=analyze(f,'pungun','money',{'choice':'pay'});fixed.packet['self_mbti']='INFP'
    mb=analyze(f,'pungun',row['concern'],row['topic']);mb.packet['self_mbti']='ESTJ' if row['mbti']!='ESTJ' else 'INFP'
    cp=analyze(f,'pungun','love' if row['concern']!='love' else 'work',{});cp.packet['self_mbti']=row['mbti']
    row.update(price=free['lens']['price'],version=free['reading_basis']['version'],source='local-candidate',
               first=[plain(s['reader_html']) for s in hook],reading=reading,paid_offer=free['free_journey']['paid'],locked=free['locked'],
               paid_local=[dict(id=c['id'],title=c['title'],html=c['reader_html'],text=plain(c['reader_html'])) for c in full['cuts'] if c['id'] not in [v['id'] for v in free['cuts']]],
               controlled_fixed=build(fixed)['narrative'],changed_mbti=build(mb)['narrative'],changed_concern=build(cp)['narrative'])
    (OUT/'cases'/f'{row["id"]}.json').write_text(json.dumps(row,ensure_ascii=False,indent=2),encoding='utf-8')
    rows.append(row)
    if len(rows)%20==0:print(f'{len(rows)}/100 candidate cases complete',flush=True)
(OUT/'samples.json').write_text(json.dumps(rows,ensure_ascii=False),encoding='utf-8')
(OUT/'candidate.json').write_text(json.dumps(dict(fingerprint=source_fingerprint(ROOT),cases=len(rows),source='local candidate using the previous production feature sets',baseline='output/quality-100-20261014'),indent=2),encoding='utf-8')
print('100 candidate cases complete; no production deployment is implied.')
