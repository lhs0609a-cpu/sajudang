"""Housing questions must stay about housing on the actual customer surfaces."""
from datetime import date
import hashlib
import pytest
from fastapi.testclient import TestClient
from main import app
from engine.calendar import build_chart
from engine.features import build_features
from engine.reading_context import ReadingContext
from engine.reading_insight import insight
from engine.report import build_report
from engine.guard import scan, SAFE_FALLBACK


@pytest.fixture(scope='module')
def features():
    return build_features(build_chart(1993, 11, 25, None, None, 'F', False),
                          as_of=date(2026, 10, 1))


def test_housing_headline_reason_and_action_are_not_work_advice(features):
    housing = ReadingContext(features, 'pungun', 'real_estate')
    work = ReadingContext(features, 'pungun', 'work')
    a, b = insight(housing), insight(work)
    assert a['headline'] != b['headline']
    assert '주거 비용' in a['headline']
    assert '주거 비용' in a['mechanism']
    assert '글자' in a['proof']
    assert housing.action != work.action and '비용' in housing.action
    assert not scan(a)


@pytest.mark.parametrize('known', [True, False])
@pytest.mark.parametrize('topic', [None, {'choice2': 'contract'}, {'choice': 'buy', 'choice2': 'price', 'choice4': 'a', 'choice5': 'c'}])
def test_live_hook_has_no_unrelated_portrait_or_office_copy(known, topic):
    client = TestClient(app)
    birth = dict(year=1993, month=11, day=25, sex='F', hour_known=known,
                 hour=15 if known else None, minute=55 if known else None)
    chart = client.post('/v1/chart', json=birth).json()['chart_id']
    payload = dict(chart_id=chart, concern='real_estate', lens_id='pungun', topic=topic)
    response = client.post('/v1/hook', json=payload)
    assert response.status_code == 200
    segments = response.json()['segments']
    assert segments[0]['label'] == '부동산에서 먼저 볼 것'
    visible = ' '.join(s['reader_html'] + s['source'] + s['yes'] for s in segments)
    for unrelated in ['단톡방', '욱할 때', '게으른 자리', '시작할 자신보다', '문서만 맡았는데']:
        assert unrelated not in visible
    assert all(any(word in (s['label'] + s['reader_html']) for word in ('부동산', '주거', '집', '계약', '매도')) for s in segments)
    assert SAFE_FALLBACK not in visible
    assert not scan(visible)
    if not known:
        report=client.post('/v1/report',json={'chart_id':chart,'lens_id':'pungun','concern':'real_estate','tier':'free'}).json()
        assert '여섯 글자' in str(report['reading_basis'])
        assert '여덟 글자' not in visible
    for s in segments:
        assert s['statement_id'].endswith(':text:' + hashlib.sha256(s['reader_html'].encode()).hexdigest()[:16])
    cached = client.post('/v1/hook', json=payload).json()
    assert cached['cached'] and cached['segments'] == segments


def test_housing_partial_answer_changes_question_and_evidence(features):
    budget = ReadingContext(features, 'pungun', 'real_estate', {'choice2': 'price'})
    contract = ReadingContext(features, 'pungun', 'real_estate', {'choice2': 'contract'})
    assert budget.primary == '재성'
    assert contract.primary == '관성'
    assert insight(budget)['headline'] != insight(contract)['headline']
    assert insight(budget)['proof'] != insight(contract)['proof']
    assert '계약' in contract.action


def test_housing_disagreement_withdraws_example_without_returning_to_office_advice(features):
    ctx = ReadingContext(features, 'pungun', 'real_estate')
    original = insight(ctx)
    ctx.revise()
    revised = insight(ctx)
    assert revised['headline'] != original['headline']
    assert original['scene'] not in revised['scene']
    assert revised['scene_source'] == 'feedback'
    assert '부동산' in ctx.action and ctx.action_source == 'feedback'


@pytest.mark.parametrize('topic', [None, {'choice': 'buy', 'choice4': 'a', 'choice5': 'c'}])
def test_housing_free_report_and_practice_follow_the_same_question(features, topic):
    result = build_report(features, 'housing-regression', 'pungun', 'free', 'real_estate',
                          extras={'topic': topic} if topic else None)
    core = next(c for c in result['cuts'] if c['id'] == 'spine_depth')
    assert ('계속 내야 할 비용' if topic else '주거 비용') in core['reader_summary']
    assert '시작할 자신보다' not in core['reader_html']
    assert '비용' in result['practice']['action']
    assert not result['extra_error']
    assert all('reader_html' not in c and 'html' not in c for c in result['locked'])
