from datetime import date
import re
import pytest
from engine.calendar import build_chart
from engine.features import build_features
from engine.rule_reading import analyze
from engine.report import build_report
from engine import portrait_concern_links as links,personal_portrait as portrait,portrait_lived_reading as lived
from engine import paid_reading_offer as offer

@pytest.fixture(scope='module')
def f():return build_features(build_chart(1993,11,25,None,None,'F',False),as_of=date(2026,10,7))

@pytest.mark.parametrize('pair',links.LINKS)
def test_every_pair_has_five_distinct_contexts(pair):
    values=links.LINKS[pair]
    assert len(values)==len(set(values))==5
    for c in ('love','people'):
        text=values[links.CONCERNS.index(c)]
        assert not any(word in text for word in ('초안','수익','업무','성과','접수','교재'))

def test_changing_concern_changes_scene_not_natal_selection(f):
    selections=[];scenes=[]
    for c in links.CONCERNS:
        p=analyze(f,'pungun',c);q=portrait.select(p)
        selections.append((q.primary,q.secondary))
        scene=lived.select(p,q)['scene'];scenes.append(scene[1])
        assert scene[1]+' '+scene[2]==links.LINKS[(q.primary,q.secondary)][links.CONCERNS.index(c)]
    assert len(set(selections))==1 and len(set(scenes))==5

@pytest.mark.parametrize('c',['money','work','love','people','dir','health','real_estate'])
def test_paid_preview_is_a_complete_sentence_present_in_paid_answer(f,c):
    free=build_report(f,'quality-case','pungun','free',c)
    paid=build_report(f,'quality-case','pungun','all',c)
    locked=next(x for x in free['locked'] if x['id']=='concern_pattern')
    body=next(x['html'] for x in paid['cuts'] if x['id']=='concern_pattern')
    assert locked['reader_teaser'] in body
    assert len(locked['teaser'])>20 and locked['teaser'].endswith('.')
    assert not locked['teaser'].endswith('→')
    from engine.paid_pair_decisions import select
    personal=select(analyze(f,'pungun',c))
    assert personal and personal['reversal'] in locked['reader_deliverable']
    assert 'html' not in locked and 'reader_html' not in locked
    assert next(x['html'] for x in free['cuts'] if x['id']=='spine_depth')==next(x['html'] for x in paid['cuts'] if x['id']=='spine_depth')

@pytest.mark.parametrize('c,topic,key',[
 ('money',{'choice3':'keep'},'saving'),('money',{'choice':'invest'},'invest'),
 ('work',{'choice':'exam'},'exam')])
def test_offer_respects_specialist_question(f,c,topic,key):
    assert offer.offer(analyze(f,'pungun',c,topic))[0]==offer.QUESTIONS[key]

def test_love_does_not_get_workplace_turning_point(f):
    p=analyze(f,'pungun','love')
    first=portrait.render(p).split('<details')[0]
    assert '상대가 왜 그랬는지' in first
    assert all(s not in first for s in ('초안','임시본','시간과 대가','이번 완료 조건'))
