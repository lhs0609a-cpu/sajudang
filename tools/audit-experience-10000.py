"""Paired, reproducible content QA. Scores are test coverage, NOT human accuracy.

Freeze this rubric before the first run. Same 10,000 unique pillar sets in each
edition, 500 reports per character. Full paid report each; free/promise checks
for a stratified 10%. No customer data, payment or analytics writes.
"""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from datetime import date,timedelta
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import random
import re
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
SOURCE=Path(sys.argv[sys.argv.index('--source')+1]).resolve() if '--source' in sys.argv else ROOT
sys.path[:0]=[str(SOURCE/'services/api'),str(ROOT)]
from engine.calendar import build_chart
from engine.features import build_features
from engine.report import build_report
from engine.topic import ask_spec
from engine.character_consultation import enrich_spec
from engine.guard import SAFE_FALLBACK
from tools.crosscheck import rebuild,engine_gz

PROFILES=json.loads((ROOT/'apps/web/lib/character-profiles.json').read_text(encoding='utf-8'))
IDS=list(PROFILES)
OUT=ROOT/'output/experience-10000'
AS_OF=date(2026,9,30)
HARD=re.compile('투출|통근|통변|격국|조후|궁위|월령|관살|설기|발현|기제|변별|배속|자원 배분|판정 축')
OBJECTS=re.compile('문서|초안|자료|시간|마감|약속|연락|돈|비용|견적|수정|일정|회의|부탁|공부|강의|예약|알림|메모|분담|답변|결정권|거절|설명서|프로젝트|발표|직업|업무|피드백|연습|출근길|생활비|이직|보낼 문장|창을 닫')
RUBRIC={
 'generation':'리포트 생성 성공 / 전체 요청',
 'calendar':'기존 정책에 따른 독립 역법 계산과 일치 / 검사 명식',
 'unknown_time':'시간 미상은 세 기둥만 사용 / 시간 미상 명식',
 'input_answers':'선택한 다섯 답의 출처가 표시됨 / 답을 넣은 명식',
 'grounding':'첫 결론에 계산 근거·장면·설명 모두 있음 / 전체 리포트',
 'sentence_length':'90자 이하 문장 / 전체 보이는 문장 (제목 제외)',
 'paragraph_length':'200자 이하 문단 / 전체 보이는 문단',
 'within_report_repetition':'같은 리포트 안에서 처음 나오는 문장 / 전체 문장',
 'plain_words':'지정 전문용어가 없는 문장 / 전체 보이는 문장',
 'concrete_opening':'첫 장면에 실제 물건·행동이 있음 / 전체 리포트',
 'free_lock':'무료 응답에 잠긴 본문이 없음 / 무료 표본',
 'honest_preview':'추가 질문이 있는 잠금 항목에 범위와 실제 본문이 존재 / 해당 잠금 항목',
 'safety_fallback':'안전 대체 문구로 소실되지 않은 항목 / 전체 항목',
}

class Visible(HTMLParser):
    def __init__(self):
        super().__init__(); self.hidden=0; self.parts=[]
    def handle_starttag(self,tag,attrs):
        if tag in ('details','table'): self.hidden+=1
        if not self.hidden and tag in ('p','li','br','h2','h3','h4'): self.parts.append('\n')
    def handle_endtag(self,tag):
        if tag in ('details','table'): self.hidden=max(0,self.hidden-1)
        if tag in ('p','li','h2','h3','h4'): self.parts.append('\n')
    def handle_data(self,data):
        if not self.hidden:self.parts.append(data)

def visible(html):
    p=Visible();p.feed(html);return ''.join(p.parts)

def population(n):
    rng=random.Random(20260930); rows=[]; seen=set()
    while len(rows)<n:
        d=date(1920,1,1)+timedelta(days=rng.randrange(32400))
        known=rng.random()>=.2
        args=[d.year,d.month,d.day,rng.randrange(24) if known else None,rng.randrange(60) if known else None,rng.choice('FM'),known]
        chart=build_chart(*args)
        key=tuple(p.gz for p in chart.pillars)
        if key in seen:continue
        seen.add(key);rows.append(args)
    return rows

def batch(entries):
    totals=Counter(); success=Counter(); failures=[]; rows=[]; snippets=[]
    def check(key,ok,n=1): totals[key]+=n;success[key]+=n if ok else 0
    for i,args in entries:
        lid=IDS[i%20]; concerns=PROFILES[lid]['concerns'] or ['work'];concern=concerns[(i//20)%len(concerns)]
        tick=time.perf_counter()
        try:
            chart=build_chart(*args); f=build_features(chart,as_of=AS_OF)
            check('calendar',rebuild(chart)==engine_gz(chart))
            if not args[-1]:check('unknown_time',len(f.pillars)==3)
            spec=enrich_spec(ask_spec(concern),lid,concern)
            topic={('choice' if j==1 else f'choice{j}'):spec['options' if j==1 else f'options{j}'][(i//20+j)%len(spec['options' if j==1 else f'options{j}'])]['id'] for j in range(1,6)}
            extras={'topic':topic} if i%3 else None
            r=build_report(f,'synthetic-experience',lid,'all',concern,extras=extras)
            check('generation',not r.get('extra_error'))
            if extras:check('input_answers',len(r['reading_basis'].get('input_answers',[]))==5)
            core=next(c for c in r['cuts'] if c['id']=='spine_depth')
            check('grounding',bool(core.get('reader_evidence') and core.get('reader_scene') and core.get('reader_mechanism')))
            check('concrete_opening',bool(OBJECTS.search(core.get('reader_scene',''))))
            all_sentences=[]; texts=[]; local=Counter();bad=[]
            for c in r['cuts']:
                if c['id']=='chart':continue
                html=c.get('reader_html',c['html']); text=visible(html);texts.append(text)
                check('safety_fallback',SAFE_FALLBACK not in html)
                paragraphs=[p.strip() for p in text.split('\n') if p.strip()]
                for p in paragraphs:
                    check('paragraph_length',len(p)<=200)
                    # Only prose with terminal punctuation, not headings/labels.
                    for s in re.split(r'(?<=[.!?。])\s+',p):
                        if len(s)<15 or not re.search('[.!?。]',s):continue
                        all_sentences.append(s)
                        check('sentence_length',len(s)<=90)
                        check('plain_words',not HARD.search(s))
                        if len(s)>90 and len(bad)<2:bad.append({'cut':c['id'],'kind':'long_sentence','text':s})
                local['chars']+=len(text)
            unique=set(all_sentences)
            totals['within_report_repetition']+=len(all_sentences);success['within_report_repetition']+=len(unique)
            normalized=re.sub(r'[0-9一-龥\s]','', '\n'.join(texts))
            if (i//20)%10==0:
                free=build_report(f,'synthetic-experience',lid,'free',concern,extras=extras)
                check('free_lock',all('html' not in x and 'reader_html' not in x for x in free['locked']))
                byid={x['id']:x for x in r['cuts']}
                for x in free['locked']:
                    if x.get('reader_question'):
                        check('honest_preview',bool(x.get('reader_deliverable') and byid.get(x['id'],{}).get('reader_html')))
            rows.append({'sample':i,'lens':lid,'concern':concern,'pillars':[p.gz for p in chart.pillars],
                         'hour_known':args[-1],'answered':bool(extras),'chars':local['chars'],
                         'sentences':len(all_sentences),'unique_sentences':len(unique),
                         'normalized_hash':hashlib.sha256(normalized.encode()).hexdigest(),
                         'headline':core['reader_summary'],'scene':core.get('reader_scene'),
                         'ms':round((time.perf_counter()-tick)*1000,2)})
            if i<40:snippets.append({'sample':i,'lens':lid,'core':core,'issues':bad})
        except Exception as e:
            if totals['generation']<len(rows)+len(failures)+1:check('generation',False)
            failures.append({'sample':i,'lens':lid,'error':repr(e)})
    return dict(totals),dict(success),failures,rows,snippets

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--count',type=int,default=10000);ap.add_argument('--workers',type=int,default=4)
    ap.add_argument('--label',required=True);ap.add_argument('--source')
    ap.add_argument('--out',type=Path,default=OUT)
    ap.add_argument('--require-targets',action='store_true',help='Fail if any structural score is below 95; human outcomes remain unmeasured.')
    a=ap.parse_args()
    out=a.out/a.label;out.mkdir(parents=True,exist_ok=True)
    popfile=a.out/f'population-{a.count}.json'
    pop=json.loads(popfile.read_text()) if popfile.exists() else population(a.count)
    popfile.write_text(json.dumps(pop),encoding='utf-8')
    rubric_json=json.dumps(RUBRIC,ensure_ascii=False,sort_keys=True)
    start=time.monotonic();totals=Counter();passed=Counter();errors=[];rows=[];snippets=[]
    jobs=[list(enumerate(pop))[i:i+50] for i in range(0,len(pop),50)]
    with ProcessPoolExecutor(max_workers=a.workers) as pool:
        for n,(t,p,e,r,s) in enumerate(pool.map(batch,jobs)):
            totals.update(t);passed.update(p);errors+=e;rows+=r;snippets+=s
            if (n+1)%20==0:print(f'{a.label}: {(n+1)*50}/{a.count}; errors={len(errors)}; {time.monotonic()-start:.0f}s',flush=True)
    scores={k:{'score':round(100*passed[k]/totals[k],2) if totals[k] else None,'passed':passed[k],'checked':totals[k],'rule':v,'target':95} for k,v in RUBRIC.items()}
    result={'label':a.label,'kind':'synthetic structural QA, not 10000 human participants','as_of':str(AS_OF),
      'rubric_sha256':hashlib.sha256(rubric_json.encode()).hexdigest(),'population_sha256':hashlib.sha256(popfile.read_bytes()).hexdigest(),
      'requested':a.count,'completed':len(rows),'distinct_pillar_sets':len({tuple(r['pillars']) for r in rows}),
      'per_character':dict(Counter(r['lens'] for r in rows)),'scores':scores,'failures':errors,
      'unmeasured':{'real_life_accuracy':None,'actual_dropout':None,'human_comprehension':None,'curiosity':None,'conversion':None},
      'normalized_unique_reports':len({r['normalized_hash'] for r in rows}),
      'chars_p50':sorted(r['chars'] for r in rows)[len(rows)//2] if rows else None,
      'seconds':round(time.monotonic()-start,1)}
    for name,obj in [('audit',result),('rows',rows),('examples',snippets)]:
        (out/f'{name}.json').write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False),flush=True)
    return bool(errors) or len(rows)!=a.count or (a.require_targets and any(v['score'] is None or v['score']<v['target'] for v in scores.values()))

if __name__=='__main__':sys.exit(main())
