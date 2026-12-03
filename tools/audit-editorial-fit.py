"""Exhaustive answer consistency, counterfactual scenes, and paired review cards.

Scores are disclosed acceptance-test pass rates. Human resonance, literary taste,
and prediction accuracy are intentionally not synthesized from these tests.
"""
import json
import re
import sys
from collections import Counter
from datetime import date
from pathlib import Path
from types import SimpleNamespace

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'services/api'),str(ROOT)]
from engine.calendar import build_chart
from engine.features import build_features
from engine.reading_context import ReadingContext
from engine.reading_insight import insight,question_for,decision_chapter
from engine.reading_scenarios import GROUPS,OBJECTS,SCENES,comparison_scene
from engine.consultation_decisions import READINGS,ACTIONS
from engine.character_consultation import INTERVIEWS
from engine.guard import scan
from engine.personal_reading import grounded_evidence
from engine.reading_chapters import build as chapter

OUT=ROOT/'output/editorial-quality-20260930'
RULES={
 'answer_priority':'검증된 4번 답이 첫 결론을 바꾼다. 5번 답만으로 4번 답을 추정하지 않는다.',
 'source_honesty':'직접 답한 내용과 사주에서 고른 예시를 구분한다.',
 'partial_boundaries':'5번 답만 주어져도 그 답의 행동·경계를 보존한다.',
 'counterexample':'다르다는 응답 뒤에는 처음 결론을 철회하고 실제 답을 덮어쓰지 않는다.',
 'concrete_scenes':'35개 고민·역할 조합의 네 배치마다 다른 조건부 장면과 확인 질문이 있다. 200자 이하다.',
 'question_payoff':'유료로 예고한 두 역할 비교에는 실제 그 역할의 확인 질문 두 개가 있다.',
 'dialogue_relevance':'고민별 대화 예시는 서로 다르며, 거절·쉼에 관한 경계를 보존한다.',
 'evidence_separation':'근거 영역은 실제 계산값과 범위이며, 원문 성격 단정을 증거로 다시 내보내지 않는다.',
}


def main():
    OUT.mkdir(exist_ok=True)
    f=build_features(build_chart(1993,11,25,None,None,'F',False),as_of=date(2026,9,30))
    totals=Counter();passed=Counter();failures=[]
    def check(key,ok,case):
        totals[key]+=1;passed[key]+=bool(ok)
        if not ok:failures.append({'rule':key,'case':case})
    for lens,interview in INTERVIEWS.items():
        for fourth in interview[2]:
            for fifth in interview[4]:
                ctx=ReadingContext(f,lens,'work',{'choice4':fourth['id'],'choice5':fifth['id']})
                expected=READINGS[lens][ord(fourth['id'])-97]
                case=f'{lens}/{fourth["id"]}/{fifth["id"]}'
                check('answer_priority',ctx.summary()==expected,case)
                r=insight(ctx)
                check('source_honesty',r['scene_source']=='answers' and fourth['label'] in r['scene'] and '사주로 알아낸 사실이 아니라' in r['scene'],case)
                evidence=grounded_evidence(ctx)
                check('evidence_separation',ctx.roles[ctx.primary].proof() in evidence and ctx.roles[ctx.secondary].proof() in evidence and '실제 성격이나 경험을 측정한 값이 아니오' in evidence,case)
                ctx.revise()
                check('counterexample','처음 결론을 보류' in ctx.summary() and insight(ctx)['scene_source']=='feedback',case)
        for fifth in interview[4]:
            ctx=ReadingContext(f,lens,'work',{'choice5':fifth['id']})
            check('partial_boundaries',ctx.answer_reading is None and ctx.action==ACTIONS[lens][ord(fifth['id'])-97][0] and ctx.action_source=='answers',lens+'/'+fifth['id'])
    for concern in OBJECTS:
        for group in GROUPS:
            for other in GROUPS:
                if group==other:continue
                versions=[]
                for mode in ('expressed_rooted','expressed_only','hidden_only','absent'):
                    ctx=SimpleNamespace(concern=concern,primary=group,secondary=other,roles={group:SimpleNamespace(mode=mode)})
                    value=comparison_scene(ctx);versions.append(value)
                    check('concrete_scenes',value.startswith('예를 들어') and len(value)<=200 and '?' in value and not scan(value),'/'.join((concern,group,other,mode)))
                check('concrete_scenes',len(set(versions))==4,'/'.join((concern,group,other)))
            ctx=ReadingContext(f,'pungun',concern)
            ctx.primary=group;ctx.secondary=next(g for g in GROUPS if g!=group)
            preview=question_for(ctx,'concern_scale');body=chapter('concern_scale',ctx)
            check('question_payoff',bool(preview) and all(SCENES[concern][GROUPS.index(g)][3] in body for g in (ctx.primary,ctx.secondary)),concern+'/'+group)
    dialogues=[]
    for concern in OBJECTS:
        value=decision_chapter(ReadingContext(f,'pungun',concern))
        dialogue=value.split('대화로 확인한다면 이런 말이오',1)[1].split('</p>',1)[0]
        dialogues.append(dialogue)
        check('dialogue_relevance',not scan(value) and len(dialogue)>20,concern)
    check('dialogue_relevance',len(set(dialogues))==len(OBJECTS),'distinct concerns')
    contact=decision_chapter(ReadingContext(f,'yeondam','love',{'choice4':'a','choice5':'e'}))
    check('dialogue_relevance','거절이나 차단이 있으면 연락 문구를 고치는 숙제로 바꾸지 마시오' in contact,'contact refusal')
    before=json.loads((OUT/'before.json').read_text(encoding='utf-8'))
    after=[]
    for row in before:
        ctx=ReadingContext(f,row['lens'],row['concern'],row['topic']);r=insight(ctx)
        after.append({**row,'summary':ctx.summary(),'scene':r['scene'],'mechanism':r['mechanism'],'answers':ctx.answers,'action':ctx.action,'review':ctx.review})
    # Compare the same chart and two opposing answers, never identity-based text.
    before_changed=sum(before[i+1]['summary']!=before[i+2]['summary'] for i in range(0,len(before),3))
    after_changed=sum(after[i+1]['summary']!=after[i+2]['summary'] for i in range(0,len(after),3))
    result={'kind':'acceptance checks, not measured human quality or real-life accuracy',
       'scores':{k:{'score':round(100*passed[k]/totals[k],2),'passed':passed[k],'checked':totals[k],'rule':rule,'target':95} for k,rule in RULES.items()},
       'paired_answer_sensitive_openings':{'before':before_changed,'after':after_changed,'checked':len(before)//3},
       'failures':failures,'unmeasured':{'real_life_fit':None,'literary_quality':None,'felt_sharpness':None,'curiosity':None,'conversion':None}}
    (OUT/'after.json').write_text(json.dumps(after,ensure_ascii=False,indent=2),encoding='utf-8')
    (OUT/'fit-audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False))
    return bool(failures)


if __name__=='__main__':sys.exit(main())
