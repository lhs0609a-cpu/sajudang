"""Real decision differences, answer priority and truthful value previews."""
from html import unescape
import json
import pytest
from test_paid_signature import charts
from engine.rule_reading import analyze
from engine.personal_decision_route import build,free_fields
from engine.report import build_report
from engine.guard import SAFE_FALLBACK,scan


@pytest.mark.parametrize('concern,topic',[
    ('money',{}),('money',{'choice':'pay'}),('money',{'choice3':'keep'}),
    ('work',{}),('work',{'choice':'exam'}),('love',{}),('people',{}),('dir',{}),
])
def test_natal_differences_change_actual_preview_and_comparison(charts,concern,topic):
    rows=[build(analyze(f,'haengsu',concern,topic)) for f in charts.values()]
    assert len({x['preview'] for x in rows})>=5
    assert len({x['placement'] for x in rows})>=2
    assert len({x['route'] for x in rows})>=2
    assert all(x['pair'] and x['pair']['decision'] for x in rows)


def test_disclosed_stage_changes_first_check_without_inventing_an_agreement(charts):
    f=next(iter(charts.values()))
    a=build(analyze(f,'baegun','work',{'choice4':'unclear'}))
    b=build(analyze(f,'baegun','work',{'choice4':'ready'}))
    assert a['route']=='A' and b['route']=='B'
    assert a['first_check']!=b['first_check']
    assert a['case'].scene!=b['case'].scene
    assert '합의했다는 뜻으로 읽지는 않습니다' in b['disclosure']
    assert 'input.choice4' in b['evidence_ids'] or 'input.choice4' in a['evidence_ids']


def test_free_projection_contains_no_paid_choices_costs_or_followup(charts):
    p=analyze(next(iter(charts.values())),'haengsu','money')
    whole=build(p);public=free_fields(p)
    assert set(public).isdisjoint({'case','pair','preview'})
    serialized=json.dumps(public,ensure_ascii=False)
    assert whole['case'].a_cost not in serialized
    assert whole['pair']['decision'] not in serialized


@pytest.mark.parametrize('concern,topic',[
    ('money',{}),('money',{'choice3':'keep'}),('money',{'choice':'invest'}),
    ('money',{'choice':'biz'}),('work',{}),('work',{'choice':'exam'}),
    ('love',{}),('people',{}),('dir',{}),('health',{}),('real_estate',{}),
])
def test_selected_reason_gets_topic_specific_comparisons_and_actual_outcomes(charts,concern,topic):
    from engine.self_knowledge import build as self_reading
    from engine.self_current_problem import CASES,topic_key,free,paid,render_paid
    from engine.problem_application import CHECKS
    from engine.problem_followthrough import OUTCOMES
    f=next(iter(charts.values()));p=analyze(f,'pungun',concern,topic);item=self_reading(p)
    key=topic_key(p);situation=next(iter(CASES[key]));case=CASES[key][situation]
    p.packet['self_response']={'id':item['id'],'answer':'unsure','problem':{
        'version':'problem-v1','topic':key,'situation':situation,'reason':'a'}}
    public=free(p,item);private=paid(p,item);body=unescape(render_paid(p,item))
    assert any(question in public['depth']['check'] or action in public['depth']['check'] for question,action in CHECKS[key])
    assert public['reason']==case['reasons'][0]['label']
    assert all(title in body and text in body for title,text in OUTCOMES[key])
    assert '내가 고른 이유로 정리한 실행안' in body
    assert private['preview'] in body
    assert not scan(body)
    # Execution outcomes are entitled, not bundled into the free options payload.
    options=json.dumps(item['problem'],ensure_ascii=False)
    assert all(text not in options for _,text in OUTCOMES[key])


def test_rejection_preserves_the_reason_and_removes_natal_actions(charts):
    from engine.self_knowledge import build as self_reading
    from engine.self_current_problem import free,paid
    p=analyze(next(iter(charts.values())),'pungun','work');item=self_reading(p)
    p.packet['self_response']={'id':item['id'],'answer':'no','problem':{
        'version':'problem-v1','topic':'work','situation':'load','reason':'b'}}
    public=free(p,item)
    assert '제외' in public['depth']['perspective']
    assert '사주 관점' not in public['action']
    assert paid(p,item)['preview']


def test_there_is_one_visible_worked_case_in_specialist_paid_chapter(charts):
    f=next(iter(charts.values()));report=build_report(f,'synthetic-personal-value','haengsu','one','money')
    body=next(c['reader_html'] for c in report['cuts'] if c['id']=='concern_pattern')
    assert SAFE_FALLBACK not in body
    assert body.count('data-counselor-comparison')==1
    assert 'data-paid-brief=' not in body
    assert 'paid-chart-thesis' in body
