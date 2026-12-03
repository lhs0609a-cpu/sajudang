from datetime import date
import re
import pytest
from engine.calendar import build_chart
from engine.features import build_features
from engine.reading_context import ReadingContext,FOCUS
from engine.reading_story import portrait,PORTRAITS
from engine.reading_intent import orientation,meaning,closing
from engine.character_speech import render
from engine.lens import you_of
from engine.concern_reading import NAMES

@pytest.fixture(scope='module')
def f():return build_features(build_chart(1993,11,25,None,None,'F',False),as_of=date(2026,10,2))

@pytest.mark.parametrize('lens',FOCUS)
@pytest.mark.parametrize('concern',NAMES)
def test_character_addresses_the_reader_in_portrait_and_actual_concern(f,lens,concern):
    ctx=ReadingContext(f,lens,concern)
    address=you_of(lens,'민서','F')
    for part in (portrait(ctx),orientation(ctx),meaning(ctx),closing(ctx)):
        voiced=render(part,lens,concern,'F','민서')
        assert address in voiced or (address=='너' and '네가' in voiced),(lens,concern,voiced)
        if address!='그대':
            assert not re.search(r'(?<![가-힣])그대(?:가|는|를|와|의|에게|도)?(?=$|[^가-힣])',voiced)
    assert '너가' not in render(portrait(ctx),lens,concern,'F','민서')

@pytest.mark.parametrize('group',PORTRAITS)
def test_each_authored_portrait_paragraph_has_a_reader_subject(group):
    for line in PORTRAITS[group]:
        assert line.startswith('그대')
        assert line.count('그대')<=5  # direct speech, not a repeated filler before every clause

def test_new_review_standards_cannot_pass_without_evidence():
    import content_review as review
    rules={c['id']:c for c in review.CRITERIA}
    for key in ('direct_address','substance','visual_priority'):
        assert rules[key]['good'] and rules[key]['reject']
    assert rules['visual_priority']['optional'] is False
