import pytest
import re
from engine.calendar import build_chart
from engine.features import build_features
from engine.lens_cuts import _counted
from engine.report import build_report
from engine.bank import build_hook
from engine.reading_facts import visible_elements

@pytest.mark.parametrize('known', [True, False])
def test_display_counts_do_not_round_hidden_stem_weights_into_characters(known):
    f = build_features(build_chart(1993,11,25,15 if known else None,0,'F',hour_known=known))
    counts = visible_elements(f)
    assert sum(counts.values()) == (8 if known else 6)
    assert counts['화'] == 0 and f.elements['화'] > 0
    line = _counted(f, ['weak_el'])
    assert ('나무가 0' if known else '불이 0') in line
    assert ('여덟 자' if known else '여섯 자') in line

def test_report_and_hook_use_known_pillars_and_actual_category_counts():
    f = build_features(build_chart(1993,11,25,None,0,'F',hour_known=False))
    report = build_report(f,'reading-scope-regression','dongja','free','money')
    rows = report['cuts'] + report['locked']
    assert all('여덟 글자' not in row.get('html','') for row in rows)
    assert all('여덟 자' not in (row.get('source') or '') for row in rows)
    place = next(c for c in report['cuts'] if c['id']=='place')
    assert f.sik == 3
    from engine.reading_context import ReadingContext
    from engine.character_speech import render
    ctx=ReadingContext(f,'dongja','money')
    assert ctx.roles['식상'].counted==3
    assert '말하거나 직접 만드는 일에 해당하는 글자 3개' in re.sub(r'<[^>]+>', '', place['html'])
    rarity = next(c for c in report['cuts'] if c['id']=='rarity')
    assert '비교 표본 40,000건' in rarity['html']
    assert '성격이나 살아온 일이 같은 사람을 센 것은 아니' in rarity['html']
    assert all('여덟 글자' not in s['html'] for s in build_hook(f,'money'))
