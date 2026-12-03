"""Cross-layer contracts: every selected answer and page can reach its consumer."""
from datetime import date
from pathlib import Path
import re
import pytest
from engine.calendar import build_chart
from engine.features import build_features
from engine.character_consultation import INTERVIEWS, enrich_spec
from engine.topic import ask_spec, keep_valid
from engine.report import build_report
from engine.reading_context import ReadingContext


@pytest.fixture(scope='module')
def features():
    return build_features(build_chart(1993,11,25,None,None,'F',False), as_of=date(2026,9,30))


@pytest.mark.parametrize('lens', INTERVIEWS)
@pytest.mark.parametrize('slot', range(1,6))
def test_each_answer_survives_without_the_other_four(features,lens,slot):
    spec=enrich_spec(ask_spec('work'),lens,'work')
    key='choice' if slot==1 else f'choice{slot}'
    option=spec['options' if slot==1 else f'options{slot}'][-1]
    topic={key:option['id']}
    assert keep_valid('work',topic)==topic
    context=ReadingContext(features,lens,'work',topic)
    assert len(context.answers)==1 and context.answers[0]['slot']==slot
    report=build_report(features,'partial-quality',lens,'free','work',extras={'topic':topic})
    assert not report.get('extra_error')
    assert report['reading_basis']['input_answers']==context.answers
    if slot==5:
        assert report['practice']['source_kind']=='selected_answers'


def test_all_declared_page_screens_are_accepted_by_analytics():
    import analytics
    root=Path(__file__).resolve().parents[1]/'apps/web'
    screens=set()
    for path in (root/'app').rglob('*.tsx'):
        screens.update(re.findall(r'<Shell\b[^>]*?\bscreen="([a-z0-9]+)"',path.read_text(encoding='utf-8')))
    assert len(screens)>=25
    for screen in screens:
        event=analytics._clean({'name':'reading_expand','screen':screen,'sid':'quality95anonymousbrowser','stage':6})
        assert event is not None,screen


def test_first_answer_skip_never_becomes_an_invented_default(features):
    topic={'choice':'','choice5':'e'}
    context=ReadingContext(features,'yeondam','love',keep_valid('love',topic))
    assert context.answer_reading is None
    assert [row['slot'] for row in context.answers]==[5]
    assert context.action_source=='answers'


def test_answer_origin_is_exposed_in_the_free_reading(features):
    for topic,source in [(None,'example'),({'choice4':'c'},'answers')]:
        report=build_report(features,'origin-quality','pungun','free','work',extras={'topic':topic} if topic else None)
        core=next(c for c in report['cuts'] if c['id']=='spine_depth')
        assert core['reader_scene_source']==source
