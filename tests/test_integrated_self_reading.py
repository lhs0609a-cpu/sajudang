import json,re
from html import unescape
from copy import deepcopy
import pytest
from test_paid_signature import charts
from engine.rule_reading import analyze,RuleContext
from engine.self_knowledge import build
from engine.self_knowledge_narrative import MECHANISMS,paid,answer
from engine.self_knowledge_continuation import FOLLOWTHROUGH,PRACTICAL
from engine.mbti_reading import TYPES
from engine.first_reading_teaser import segment
from engine.report import build_report
from engine.guard import check,SAFE_FALLBACK

def text(s):return ' '.join(unescape(re.sub('<[^>]+>',' ',s)).split())

def test_coverage_is_semantic_and_body_not_metadata(charts):
    assert set(MECHANISMS)==set(charts)==set(FOLLOWTHROUGH)==set(PRACTICAL)
    for pair,f in charts.items():
        p=analyze(f,'pungun','money',{'choice':'pay'});p.packet['self_mbti']='INFP';item=build(p)
        n=item['narrative']
        assert all(len(' '.join(card))>=380 for card in n['first'])
        for branch in n['branches'].values():
            assert all(len(' '.join(paragraphs))>=350 for paragraphs in branch.values())
        assert FOLLOWTHROUGH[pair] not in json.dumps(item,ensure_ascii=False)
        assert check(json.dumps(item,ensure_ascii=False))[0]
        ctx=RuleContext(f,'pungun','money',{'choice':'pay'});ctx.axis4='INFP'
        # The brief opening has its own three cards; the long narrative remains
        # a separate payload for the expanded reading, not hidden opening prose.
        from engine.self_knowledge_synthesis import position_reading
        from engine.personal_portrait import select
        expected=[item['opening']['scene'],position_reading(p,select(p)),item['opening']['action']]
        for stage,paragraph in zip(('portrait','0','2'),expected):
            visible=text(segment(ctx,stage)['html'])
            assert paragraph in visible

@pytest.mark.parametrize('mbti',list(TYPES))
def test_every_mbti_letter_changes_interpretation_and_identity_stays(charts,mbti):
    for f in charts.values():
        p=analyze(f,'pungun','work',{'choice':'exam'});p.packet['self_mbti']=mbti;a=build(p)
        for i,other in enumerate(['E' if mbti[0]=='I' else 'I','N' if mbti[1]=='S' else 'S','F' if mbti[2]=='T' else 'T','P' if mbti[3]=='J' else 'J']):
            p.packet['self_mbti']=mbti[:i]+other+mbti[i+1:];b=build(p)
            assert a['id']==b['id'] and a['basis']==b['basis']
            keys=['strength','mbti','relationship','loop']
            assert a['narrative']['branches']['b'][keys[i]]!=b['narrative']['branches']['b'][keys[i]]
        p.packet['self_mbti']=mbti
        assert check(json.dumps(a,ensure_ascii=False))[0]

def test_concern_and_disclosures_change_real_interpretation(charts):
    f=next(iter(charts.values()))
    bodies=[]
    for c,t in [('money',{'choice':'pay'}),('work',{'choice':'exam'}),('love',{'choice':'dating'})]:
        n=build(analyze(f,'pungun',c,t))['narrative'];bodies.append(n)
    assert len({json.dumps(n['first'],ensure_ascii=False) for n in bodies})==3
    assert len({json.dumps(n['branches']['b']['value'],ensure_ascii=False) for n in bodies})==3
    for slot,choices in [('choice2',['people','spread','stay','dunno']),('choice3',['earn','keep','debt','decision']),('choice4',['ready','unclear','shared']),('choice5',['check','ask','compare'])]:
        values=[build(analyze(f,'pungun','money',{'choice':'pay',slot:v}))['narrative']['disclosures'] for v in choices]
        assert len({json.dumps(x,ensure_ascii=False) for x in values})==len(choices)
        assert all(len(x[0]['text'])>65 for x in values)

def test_periods_explain_different_time_scales_even_when_same_role(charts):
    for f in charts.values():
        item=build(analyze(f,'pungun','money'))
        assert len({tuple(x['paragraphs']) for x in item['periods']})==len(item['periods'])
        paragraphs=[s for period in item['periods'] for s in period['paragraphs']]
        assert len(set(paragraphs))==len(paragraphs)

@pytest.mark.parametrize('choice',['a','b'])
def test_selected_answer_reaches_entitled_body_without_free_leak(charts,choice):
    for pair,f in charts.items():
        p=analyze(f,'pungun','money',{'choice':'pay'});p.packet['self_mbti']='INFP';item=build(p)
        response=dict(id=item['id'],answer='sometimes',choice=choice,context='evaluation')
        extra={'topic':{'choice':'pay'},'self_knowledge':response}
        free=build_report(f,'integrated','pungun','free','money',axis4='INFP',extras=extra)
        full=build_report(f,'integrated','pungun','all','money',axis4='INFP',extras=extra)
        cut=next(c for c in full['cuts'] if c['id']=='concern_pattern')
        preview=next(c for c in free['locked'] if c['id']=='concern_pattern')
        direct=(PRACTICAL if choice=='a' else FOLLOWTHROUGH)[pair]
        assert direct in cut['html'] and SAFE_FALLBACK not in cut['html']
        assert item['story'][choice]['question']==free['free_journey']['paid']['question']
        assert unescape(preview['teaser']) in unescape(cut['html'])
        assert 'data-self-continuation' not in str(free['cuts'])
        assert direct not in str(free['cuts'])
        assert all('html' not in c and 'reader_html' not in c for c in free['locked'])

def test_stale_rejected_and_malformed_answers_do_not_create_paid_continuation(charts):
    p=analyze(next(iter(charts.values())),'pungun','money');item=build(p)
    for raw in [None,[],True,'b',{'id':'wrong','answer':'yes','choice':'b'},
        {'id':item['id'],'answer':'no','choice':'b'},{'id':item['id'],'answer':'unsure','choice':'b'},
        {'id':item['id'],'answer':'yes','choice':'neither'}]:
        p.packet['self_response']=raw
        assert answer(p,item) is None and paid(p,item)==''
    p.packet['self_response']={'id':item['id'],'answer':'yes','choice':'a','context':'evaluation','note':'PRIVATE NOTE'}
    assert 'PRIVATE NOTE' not in paid(p,item)
    assert answer(p,item)['context'] is None
