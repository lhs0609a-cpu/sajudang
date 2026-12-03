"""Regression tests for the observed 100-case audit failures."""
from copy import deepcopy
import json,re
from html import unescape
import pytest
from test_paid_signature import charts
from engine.rule_reading import analyze
from engine.self_knowledge import build
from engine.self_knowledge_paid import sections
from engine.report import build_report
from engine.guard import scan

@pytest.mark.parametrize('choice',['a','b'])
def test_every_paid_motive_chapter_keeps_confirmed_reason(charts,choice):
    from engine.self_knowledge_continuation import PRACTICAL,FOLLOWTHROUGH
    for pair,f in charts.items():
        p=analyze(f,'pungun','money',{'choice':'pay'});p.packet['self_mbti']='INFP';item=build(p)
        raw=dict(id=item['id'],answer='yes',choice=choice)
        full=build_report(f,'regression','pungun','all','money',axis4='INFP',extras={'topic':{'choice':'pay'},'self_knowledge':raw})
        cuts={c['id']:c['html'] for c in full['cuts']}
        assert 'data-self-continuation' in cuts['concern_pattern']
        assert '강점이 부담으로 바뀌는 과정' not in cuts['concern_pattern']
        label=item['depth']['options'][0 if choice=='a' else 1]['label']
        assert all(label in unescape(cuts[c]) for c in ('concern_pattern','axis','counter','hindsight'))
        wrong=(FOLLOWTHROUGH if choice=='a' else PRACTICAL)[pair]
        assert wrong not in cuts['concern_pattern']
        assert full['decision_workbench'] is None
        assert not scan(full)

@pytest.mark.parametrize('raw_answer,choice',[('no','b'),('yes','neither'),('unsure','a')])
def test_unconfirmed_answers_never_restore_legacy_paid_motive(charts,raw_answer,choice):
    f=charts[('인성','재성')];item=build(analyze(f,'pungun','money'))
    report=build_report(f,'rejected','pungun','all','money',axis4='INFP',extras={'self_knowledge':dict(id=item['id'],answer=raw_answer,choice=choice)})
    assert {'concern_pattern','counter','axis','hindsight'} <= {c['id'] for c in report['cuts']}
    for c in report['cuts']:
        if c['id'] in ('concern_pattern','counter','axis','hindsight'):
            assert '들인 정성이 아까워서' not in c['html']
            assert 'data-self-continuation' not in c['html']

def test_placement_changes_conclusion_without_random_birth_variants(charts):
    f=charts[('관성','인성')];p=analyze(f,'pungun','money');p.packet['self_mbti']='INFP'
    a=build(p)
    changed=deepcopy(p)
    # Vary a meaningful natal dimension while keeping the first two roles fixed.
    hidden=changed.facts['natal.일주.hidden']['value']
    main=max(hidden,key=lambda x:x['weight']);main['ten_god']='비견' if main['ten_god']!='비견' else '정재'
    b=build(changed)
    assert a['narrative']['branches']['a']['relationship']!=b['narrative']['branches']['a']['relationship']
    assert a['narrative']['first'][0]!=b['narrative']['first'][0]
    assert a['narrative']==build(p)['narrative']

def test_every_chapter_applies_concern_and_paid_promises_exist(charts):
    f=charts[('식상','인성')];items=[]
    for concern,topic in [('work',{'choice':'exam'}),('love',{'choice':'conflict','choice2':'trust'})]:
        p=analyze(f,'pungun',concern,topic);p.packet['self_mbti']='INFP';item=build(p);items.append(item)
        direct,panels,points=sections(p,item,dict(choice='a',context=None))
        assert all(point in [title for title,_ in panels] for point in points)
        for k in item['narrative']['branches']['a']:
            assert len(' '.join(item['narrative']['branches']['a'][k]))>=350
    assert all(items[0]['narrative']['branches']['a'][k]!=items[1]['narrative']['branches']['a'][k] for k in items[0]['narrative']['branches']['a'])
    love=json.dumps(items[1]['narrative'],ensure_ascii=False)
    assert '믿음·거짓말' in love and '상대의 진실성은 내 MBTI나 사주로 알아낼 수 없습니다' in love

def test_dynamic_korean_particles(charts):
    from engine.paid_natal_depth import build as natal_depth
    bad=['결과과','결과이라면','여지”이라는','여지이 실제로','절차을','경계을','범위을','과정가','과정를','시점가','항목가','부분가','뜻가']
    for f in charts.values():
        for c in ('work','real_estate'):
            p=analyze(f,'pungun',c);p.packet['self_mbti']='ESTJ';item=build(p)
            assert not any(w in json.dumps(item,ensure_ascii=False) for w in bad)
            assert not any(w in json.dumps(natal_depth(p),ensure_ascii=False) for w in bad)
