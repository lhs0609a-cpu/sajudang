from copy import deepcopy
from html.parser import HTMLParser
from html import escape
import pytest
from test_paid_signature import charts
from engine import rule_reading as r
from engine.free_portrait_reading import render
from engine.paid_signature import build
from engine.report import build_report
from engine.self_knowledge import build as editorial


class Visible(HTMLParser):
    def __init__(self):
        super().__init__(); self.depth=0; self.text=[]
    def handle_starttag(self, tag, attrs):
        if tag=='details':self.depth+=1
    def handle_endtag(self, tag):
        if tag=='details':self.depth-=1
    def handle_data(self, text):
        if not self.depth:self.text.append(text)


@pytest.mark.parametrize('concern,topic', [('money',{}),('money',{'choice':'pay'}),('money',{'choice3':'keep'}),('money',{'choice':'invest'}),('money',{'choice':'estate'}),('work',{}),('work',{'choice':'exam'}),('love',{}),('people',{}),('dir',{}),('health',{})])
def test_all_twenty_pairs_have_complete_visible_free_interpretations(charts,concern,topic):
    for f in charts.values():
        p=r.analyze(f,'pungun',concern,topic); sig=build(p); html=render(p)
        visible=Visible();visible.feed(html);text=' '.join(visible.text)
        item=editorial(p)
        opening=item.get('opening')
        assert (opening['headline'] if opening else item['headline']) in text
        assert (opening['scene'] if opening else item['inner']) in text
        assert (opening['action'] if opening else item['depth']['insight']) in text
        assert item['depth']['question'] not in text
        for option in item['problem']['options']:
            assert option['label'] in text
        assert escape(opening['basis'] if opening else item['basis']) in html
        assert 'data-self-id=' in html
        assert 'id="free-reading-choice"' in html
        assert '시주는 제외' in html


def test_whole_self_reading_replaces_task_workbench_without_exposing_locked_chapters(charts):
    f=next(iter(charts.values()))
    report=build_report(f,'free-qa','pungun','free','love')
    assert report['free_workbench'] is None
    from schemas.api import ReportResponse
    assert ReportResponse(**report).model_dump()['free_workbench']==report['free_workbench']
    assert report['practice'] is None
    assert {c['id'] for c in report['cuts']}=={'chart','spine_depth'}
    assert 'data-self-story="whole-v1"' in next(c for c in report['cuts'] if c['id']=='spine_depth')['html']
    assert report['decision_workbench'] is None
    assert all('html' not in cut for cut in report['locked'])
    for topic in ({'choice5':'pause'},{'choice4':'overloaded'}):
        rest=build_report(f,'free-qa','pungun','free','love',extras={'topic':topic})
        assert rest['free_workbench'] is None
        assert 'free-portrait-action' not in str(rest['cuts'])


def test_missing_second_role_remains_an_honest_partial_reading(charts):
    p=deepcopy(r.analyze(next(iter(charts.values())),'pungun','love'))
    for g in r.GROUPS:p.facts['role.'+g]['value'].update(mode='absent',season=False,stems=[],roots=[],main_roots=[])
    p.facts['role.인성']['value'].update(mode='hidden_only',season=True,roots=['월주'],main_roots=['월주'])
    assert 'data-free-signature' not in render(p)
    assert 'data-self-id=' in render(p)
    assert editorial(p)['headline'] not in [v[0] for v in __import__('engine.self_knowledge',fromlist=['PAIRS']).PAIRS.values()]
