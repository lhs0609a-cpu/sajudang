from datetime import date
from html import unescape
import re
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import pytest
from engine.calendar import build_chart
from engine.features import build_features
from engine import rule_reading as r,rule_consultation as c,rule_chapters,rule_depth
from engine.evidence_packet import LENS_AXES
from engine.report import build_report

@pytest.fixture(scope='module')
def f():return build_features(build_chart(1993,11,25,None,None,'F',False),as_of=date(2026,10,5))

@pytest.mark.parametrize('concern',r.NAMES)
def test_character_comparisons_are_visible_and_distinct(f,concern):
    from consultation_quality import paragraphs
    texts=[]
    for lid in LENS_AXES:
        p=r.analyze(f,lid,concern)
        text=' '.join(paragraphs(c.perspective(p)))
        texts.append(text)
        assert p.term(p.lens_group) in text
        assert len(paragraphs(c.perspective(p)))==7
    assert len(set(texts))==20

@pytest.mark.parametrize('concern',r.NAMES)
def test_paid_depth_adds_a_new_comparison_not_free_paragraphs(f,concern):
    from consultation_quality import paragraphs
    report=build_report(f,'depth','pungun','all',concern)
    cuts={x['id']:x for x in report['cuts']}
    free=set(sum((paragraphs(cuts[k]['html']) for k in ('spine_depth','concern_scale','concern_turn','spine_scene','lens_bridge','solace')),[]))
    for key in ('concern_pattern','counter','daeun_now'):
        fresh=set(paragraphs(cuts[key]['html']))-free
        assert len(fresh)>=2,(concern,key)
    assert cuts['concern_scale']['html'].count('<tr>')==6
    assert '이번 고민에 남길 문장' in cuts['concern_pattern']['html']

def test_decade_map_keeps_the_selected_goal(f,monkeypatch):
    seen=[];original=r.analyze
    def capture(*args,**kwargs):
        seen.append(args[3]);return original(*args,**kwargs)
    p=r.analyze(f,'pungun','money',{'choice':'biz','choice3':'debt'})
    monkeypatch.setattr(r,'analyze',capture)
    result=rule_chapters.decade_map(f,p)
    assert result and seen and all(x.get('choice3')=='debt' and x.get('choice')=='biz' for x in seen)

def test_recommended_character_reason_uses_visible_comparison(f):
    report=build_report(f,'next','pungun','free','money')
    from engine.rule_perspective import observation
    for item in report['free_journey']['characters']:
        p=r.analyze(f,item['lens_id'],'money')
        _,finding,meaning=observation(p,LENS_AXES[item['lens_id']][0])
        assert item['reason']==finding+' '+meaning
