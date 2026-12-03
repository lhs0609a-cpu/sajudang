from datetime import date
import pytest
from engine.calendar import build_chart
from engine.features import build_features
from engine.rule_reading import analyze, GROUPS
from engine.report import build_report
from engine.rule_consultation import frame
from engine.rule_free_depth import situation
from engine.free_reading_cases import choose, KEEP, INVEST, CASES
from engine.paid_reading_offer import offer, preview
from engine.reading_next_step import FOLLOW_THROUGH

@pytest.fixture(scope='module')
def features():
    return build_features(build_chart(1978,7,31,None,None,'F',False),as_of=date(2026,10,7))

@pytest.mark.parametrize('source',['pay','biz','none'])
def test_saving_does_not_revert_to_work_objects(features,source):
    p=analyze(features,'pungun','money',{'choice':source,'choice3':'keep'})
    for g in GROUPS:
        text=str(frame(p,g))+str(situation(p,g))
        assert not any(x in text for x in ('결과물','작업','상품','급여에 반영','평가 항목'))
    assert choose(p)==KEEP

@pytest.mark.parametrize('source,case',[('invest',INVEST),('estate',CASES['real_estate'])])
def test_specialist_choice_has_precedence_over_keep(features,source,case):
    p=analyze(features,'pungun','money',{'choice':source,'choice3':'keep'})
    assert choose(p)==case
    assert '저축' not in str(frame(p,'재성'))+str(situation(p,'재성'))

@pytest.mark.parametrize('concern,extra,key',[
 ('money',{},'money'),('money',{'choice3':'keep'},'saving'),
 ('money',{'choice':'invest'},'invest'),('money',{'choice':'estate'},'real_estate'),
 ('work',{},'work'),('work',{'choice':'exam'},'exam'),('love',{},'love'),
 ('people',{},'people'),('dir',{},'dir'),('health',{},'health'),('real_estate',{},'real_estate')])
def test_purchase_promise_is_fulfilled_in_locked_chapter(features,concern,extra,key):
    p=analyze(features,'pungun',concern,extra)
    free=build_report(features,'follow-through-review','pungun','free',concern,extras={'topic':extra})
    paid=build_report(features,'follow-through-review','pungun','all',concern,extras={'topic':extra})
    body=next(c['html'] for c in paid['cuts'] if c['id']=='concern_pattern')
    from engine.paid_decision_brief import select as select_case
    case=select_case(p)['case']
    from engine.rule_speech import render as speech
    for text in (case.question,case.scene,case.a_when,case.a_cost,case.b_when,case.b_cost,case.result):
        assert speech(text,'pungun',concern,features.sex,'') in body
    from engine.paid_pair_decisions import select
    personal=select(p)
    if personal:
        assert personal['reversal'] in offer(p)[1]
        assert preview(p)==personal['preview']
        assert speech(personal['decision'],'pungun',concern,features.sex,'') in body
    else:
        assert case.question in offer(p)[1]
        assert preview(p)
    assert all('class="paid-follow-through"' not in c['html'] for c in free['cuts'])

def test_declined_reading_does_not_add_sales_tasks(features):
    from engine.paid_decision_comparison import render
    assert render(analyze(features,'pungun','love',revised=True))==''
    assert render(analyze(features,'pungun','love',{'choice5':'pause'}))==''
