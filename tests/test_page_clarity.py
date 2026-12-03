"""Reader contracts: no invented situation, clear questions, real next actions."""
import re
from datetime import date
import pytest
from engine.calendar import build_chart
from engine.features import build_features
from engine.reading_context import ReadingContext
from engine.concern_reading import present_hook_segments,insight
from engine.character_speech import DATA
from engine.reading_journey import OPENINGS

@pytest.fixture(scope='module')
def f():
    return build_features(build_chart(1993,11,25,None,None,'F',False),as_of=date(2026,10,2))

def segments(ctx):
    return present_hook_segments(ctx,[{'stage':s,'statement_id':'clarity:'+s} for s in ('portrait','0','1','2','2.5','3')])

@pytest.mark.parametrize('lid',DATA['characters'])
@pytest.mark.parametrize('concern',OPENINGS)
def test_unanswered_first_page_orients_instead_of_assuming_a_situation(f,lid,concern):
    result=segments(ReadingContext(f,lid,concern))
    assert [s['stage'] for s in result]==['portrait','0','2']
    first=result[0]
    assert first['response_kind']=='continue' and not first['question']
    assert not first['source']
    assert first['html'].count('<p>')==2 and '<h3>' not in first['html']
    assert all(word not in first['html'] for word in ('근로계약서','대출 이자','마감 날짜와 출근 시간','계산표에서','계산한 범위'))
    assert result[1]['response_kind']=='experience' and result[1]['question'].endswith('?')
    assert '?' not in re.sub('<[^>]+>','',result[1]['html']), 'Ask one question beneath one example'
    assert result[2]['response_kind']=='continue'

@pytest.mark.parametrize('lid',DATA['characters'])
def test_exam_and_rest_do_not_turn_into_an_employment_contract(f,lid):
    exam=ReadingContext(f,lid,'work',{'choice':'exam'})
    rest=ReadingContext(f,lid,'work',{'choice':'rest'})
    reading=insight(exam)
    assert '시험' in reading['headline'] and '공부' in reading['scene']
    assert '틀린 문제' in exam.action
    assert '쉬' in rest.action and '근로계약서' not in rest.action
    assert '사주로 겪은 일을 알아냈다는 뜻은 아니오' in reading['mechanism']
    assert exam.action!=rest.action
    assert exam.action_source=='answers'

@pytest.mark.parametrize('lid',DATA['characters'])
def test_explicit_rest_overrides_the_selected_situation(f,lid):
    ctx=ReadingContext(f,lid,'work',{'choice':'exam','choice5':'pause'})
    assert '쉬' in ctx.action and '틀린 문제' not in ctx.action

def test_http_preserves_the_kind_of_each_button():
    from fastapi.testclient import TestClient
    from main import app
    with TestClient(app) as c:
        chart=c.post('/v1/chart',json=dict(year=1993,month=11,day=25,sex='F',hour_known=False)).json()
        r=c.post('/v1/hook',json={'chart_id':chart['chart_id'],'lens_id':'pungun','concern':'work','topic':{'choice':'exam'}})
        assert r.status_code==200
        rows=r.json()['segments']
        assert [s['response_kind'] for s in rows]==['continue','experience','continue']
        assert '공부' in rows[1]['html'] and '근로계약서' not in str(rows)


from engine.reading_journey import SITUATIONS

@pytest.mark.parametrize('lid', DATA['characters'])
@pytest.mark.parametrize('concern,choice', [(c,k) for c,rows in SITUATIONS.items() for k in rows])
def test_each_selectable_situation_reaches_the_example(f,lid,concern,choice):
    ctx=ReadingContext(f,lid,concern,{'choice':choice})
    got=insight(ctx)
    assert SITUATIONS[concern][choice][0] in got['scene']
    assert got['scene_source']=='answers'
    assert ctx.action_source=='answers'


def test_calculation_notes_are_not_presented_as_action_steps():
    from pathlib import Path
    ui=(Path(__file__).resolve().parents[1]/'apps/web/components/PracticeCard.tsx').read_text('utf8')
    assert 'practice.steps.map' not in ui
    assert 'practice.review' in ui
