from datetime import date
from html import unescape
import re
import pytest
from engine.calendar import build_chart
from engine.features import build_features
from engine.rule_reading import analyze
from engine import portrait_consultation_sets as sets,personal_portrait as portrait,portrait_lived_reading as lived
from engine.rule_consultation import core

@pytest.fixture(scope='module')
def f():return build_features(build_chart(1993,11,25,None,None,'F',False),as_of=date(2026,10,7))

@pytest.mark.parametrize('key',sets.FRAMES)
@pytest.mark.parametrize('concern',sets.CONCERNS)
def test_consultation_is_complete_and_context_specific(key,concern):
    row=sets.select(concern,key)
    assert len(row)==5 and all(len(part)>12 for part in row)
    assert row[1]+' '+row[2]==sets.LINKS[key][sets.CONCERNS.index(concern)]
    if concern in ('love','people'):
        assert not any(x in row[3] for x in ('초안','수익','업무','접수','교재','급여'))

def test_understanding_before_speaking_does_not_get_talk_too_much_heading(f):
    p=analyze(f,'pungun','love');q=portrait.select(p)
    assert (q.primary,q.secondary)==('식상','인성')
    row=lived.select(p,q)['scene']
    assert '늦어집니다' in row[0]
    assert '많이 표현' not in row[0]
    assert '네 사정은 더 듣고 싶어' in row[3]
    assert '내가 서운했던 건' in row[3]
    assert row[0] in portrait.render(p)
    assert portrait.application(p).action==row[3]+' '+row[4]

def test_responsibility_without_authority_gets_authority_response():
    f=build_features(build_chart(1984,4,19,None,None,'F',False),as_of=date(2026,10,7))
    p=analyze(f,'pungun','people');q=portrait.select(p)
    assert (q.primary,q.secondary)==('관성','비겁')
    row=lived.select(p,q)['scene']
    assert '권한' in row[0]
    assert '제가 결정할 범위' in row[3]
    assert '맡기 어렵습니다' not in row[3]

def test_old_primary_only_advice_cannot_leak_into_the_open_argument(f):
    p=analyze(f,'pungun','love');q=portrait.select(p)
    body=core(p);open_body=unescape(re.sub('<[^>]*>','',body.split('<details')[0]))
    row=lived.select(p,q)['scene']
    assert all(part in open_body for part in row)
    assert '많이 표현하는데' not in open_body
    assert 'reading-additional-cases' in body
    assert 'data-free-casebook="complete"' in body
    assert 'data-free-decision-depth' in body
    assert 'data-free-casebook' not in body.split('reading-additional-cases')[0]
    audit=portrait.audit(p)['turning_point']
    assert audit['consultation_key']=='love:식상:인성'
    assert audit['action']==row[3]

def test_rest_does_not_receive_consultation_tasks(f):
    p=analyze(f,'pungun','love',{'choice5':'pause'})
    assert 'data-lived-reading' not in core(p)
    assert 'reading-additional-cases' not in core(p)
