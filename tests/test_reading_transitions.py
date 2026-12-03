"""Reader-visible continuity: their question survives, unrequested work stays shut."""
from html.parser import HTMLParser
from datetime import date
import pytest
from engine.calendar import build_chart
from engine.features import build_features
from engine.reading_context import ReadingContext,FOCUS
from engine.concern_reading import NAMES,hook_segment
from engine.reading_insight import opening
from engine.interpretation_plan import overview
from engine.reading_intent import suggestion,orientation
from engine.report import build_report
from engine.summary import build_summary

class Visible(HTMLParser):
    def __init__(self,html):
        super().__init__();self.hidden=0;self.parts=[];self.feed(html)
    def handle_starttag(self,t,a):
        if t=='details':self.hidden+=1
    def handle_endtag(self,t):
        if t=='details':self.hidden-=1
    def handle_data(self,s):
        if not self.hidden:self.parts.append(s)
    @property
    def text(self):return ' '.join(self.parts)

@pytest.fixture(scope='module')
def f():return build_features(build_chart(1993,11,25,None,None,'F',False),as_of=date(2026,10,2))

@pytest.mark.parametrize('lens',FOCUS)
def test_reported_salary_growth_exhaustion_case_has_no_spending_homework(f,lens):
    topic={'choice':'pay','choice2':'spread','choice3':'earn','choice4':'overloaded','choice5':'pause'}
    ctx=ReadingContext(f,lens,'money',topic)
    assert (ctx.primary,ctx.secondary)==('식상','재성')
    text=' '.join(Visible(hook_segment(ctx,s)['html']).text for s in ('portrait','0','2'))
    assert '수입을 늘리는' in text and '쉬고 싶다' in text
    assert not any(w in text for w in ('나란히 적','부담되는 지출은','소극적인','오늘 해볼 일','아래 글자 속'))
    assert suggestion(ctx)==''
    report=build_report(f,'synthetic-reported-case',lens,'free','money',extras={'topic':topic})
    assert report['practice']['suggestion_available'] is False
    first=next(c for c in report['cuts'] if c['id']=='spine_depth')
    assert '수입' in Visible(first['reader_html']).text
    assert '나란히 적' not in Visible(first['reader_html']).text

@pytest.mark.parametrize('lens',FOCUS)
@pytest.mark.parametrize('concern',NAMES)
def test_all_readers_can_finish_initial_reading_without_agreeing_or_getting_homework(f,lens,concern):
    ctx=ReadingContext(f,lens,concern,{'choice5':'pause'})
    for stage in ('portrait','0','2'):
        seg=hook_segment(ctx,stage)
        assert seg['response_kind']=='continue'
        visible=Visible(seg['html']).text
        assert not any(word in visible for word in ('적으시오','물어보시오','말해 보','해볼 일 하나'))
    assert '쉬어도' in Visible(opening(ctx)).text
    assert 'reading-suggestion' not in opening(ctx)

@pytest.mark.parametrize('concern',NAMES)
def test_unanswered_visit_does_not_invent_a_problem_or_assign_action(f,concern):
    ctx=ReadingContext(f,'pungun',concern)
    assert '세부 상황은 듣지 못' in orientation(ctx)
    assert ctx.action not in Visible(opening(ctx)).text
    assert ctx.action in suggestion(ctx)  # still available by deliberate expansion

def test_money_goal_changes_actual_explanation_and_rest_does_not_erase_goal(f):
    texts=[]
    for g in ('earn','keep','debt','decision'):
        ctx=ReadingContext(f,'pungun','money',{'choice':'pay','choice3':g})
        texts.append(Visible(overview(ctx)).text)
    assert len(set(texts))==4
    assert '일을 더 하는 것' in texts[0] and '반복되는 부담' in texts[2]
    ctx=ReadingContext(f,'pungun','money',{'choice3':'earn','choice5':'pause'})
    assert '수입을 늘리는' in orientation(ctx)

def test_summary_keeps_rest_and_does_not_reintroduce_mission(f):
    result=build_summary(None,f,'money',topic={'choice':'pay','choice3':'earn','choice5':'pause'})
    assert '수입을 늘리는' in result['headline']
    assert '쉬어도' in result['three_lines'][1]
    body=' '.join(Visible(s['html']).text for s in result['sections'])
    assert '나란히 적' not in body and '오늘 해볼 일 하나' not in body

def test_rejection_does_not_require_explaining_why_the_reading_failed(f):
    ctx=ReadingContext(f,'pungun','money');ctx.revise()
    body=Visible(overview(ctx)).text
    assert '보류' in body and '고르' not in body and '적으' not in body

@pytest.mark.parametrize('lens',FOCUS)
def test_free_story_opens_with_chart_portrait_before_context_and_has_substance(f,lens):
    from engine.reading_story import PORTRAITS
    ctx=ReadingContext(f,lens,'money',{'choice':'pay','choice3':'earn','choice5':'pause'})
    body=opening(ctx);visible=Visible(body).text
    leader=max(ctx.roles.values(),key=lambda r:r.counted)
    assert visible.startswith(PORTRAITS[leader.group][0])
    assert len(visible)>=1100
    assert visible.index('수입을 늘리는')>visible.index(PORTRAITS[leader.group][0])
    assert '일이 늘어난 만큼 월급도 늘어나는지 보오' in visible
    assert '급여에 반영하기로 한 경우' in visible
    assert 'reading-suggestion' not in body

def test_free_story_records_the_calculated_portrait_in_review_units(f):
    from engine.interpretation_plan import build,role_id
    ctx=ReadingContext(f,'pungun','money',{'choice3':'earn'})
    most=max(r.counted for r in ctx.roles.values())
    assert all(role_id(r.group,r.mode) in build(ctx)['unit_ids'] for r in ctx.roles.values() if r.counted==most)
