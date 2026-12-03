import json
from html import unescape
import pytest
from test_paid_signature import charts
from engine.rule_reading import analyze
from engine.self_knowledge import build
from engine.self_recognition import VERSION
from engine.self_knowledge_paid import sections
from engine.self_personal_protocol import PLANS,SELF_DIRECTED
from engine.guard import scan
from engine.report import build_report


@pytest.mark.parametrize('concern,topic',[('money',{'choice':'pay'}),('work',{'choice':'exam'}),('money',{'choice':'invest'}),('love',{})])
def test_personal_plans_are_delivered_without_free_copy_or_leak(charts,concern,topic):
    questions=[];openings=[]
    for pair,f in charts.items():
        p=analyze(f,'pungun',concern,topic);item=build(p)
        assert pair in PLANS and pair in SELF_DIRECTED
        questions.append(item['recognition']['branches']['a']['eases']['question'])
        for reason in ('a','b'):
            for outcome in ('eases','persists','mixed','unknown'):
                response=dict(choice=reason,recognition=dict(version=VERSION,reason=reason,outcome=outcome))
                opening,panels,points=sections(p,item,response)
                assert len(opening)<=220, 'Preview must include the actual choice cost, not only the first sentence.'
                text=json.dumps(panels,ensure_ascii=False)
                observed=item['recognition']['branches'][reason][outcome]
                assert observed['insight'] not in text
                assert observed['summary'] not in text
                assert item['application'][reason]['reason'] in text
                assert all(title in text for title in points)
                assert not scan(text)
                assert PLANS[pair][4] not in json.dumps(item,ensure_ascii=False)
                assert SELF_DIRECTED[pair][1] not in json.dumps(item,ensure_ascii=False)
                if outcome in ('eases','persists'):openings.append(opening)
    assert len(set(questions))==20
    assert len(set(openings))==80


def test_new_protocol_survives_guard_in_entitled_body(charts):
    for pair in [('비겁','재성'),('식상','비겁'),('식상','인성')]:
        f=charts[pair];item=build(analyze(f,'pungun','money',{'choice':'pay'}))
        raw=dict(id=item['id'],answer='yes',choice='b',recognition=dict(version=VERSION,reason='b',outcome='persists'))
        report=build_report(f,'protocol','pungun','all','money',extras={'topic':{'choice':'pay'},'self_knowledge':raw})
        body=unescape(next(c['html'] for c in report['cuts'] if c['id']=='concern_pattern'))
        assert SELF_DIRECTED[pair][1] in body
        assert '선택 전에 남길 내 기준' in body
        assert not scan(report)
