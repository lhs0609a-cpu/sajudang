from html import escape
import pytest
from test_paid_signature import charts
from engine.rule_reading import RuleContext,analyze
from engine.first_reading_teaser import segment
from engine.paid_signature import build
from engine.portrait_lived_reading import select as lived
from engine.personal_portrait import select as portrait
from engine.concern_reading import present_hook_segments
from engine.guard import SAFE_FALLBACK
from engine.self_knowledge import build as editorial,PAIRS
from engine.free_portrait_reading import render as continuation
from test_free_portrait_reading import Visible

def visible(html):
    parser=Visible();parser.feed(html);return ' '.join(parser.text)

@pytest.mark.parametrize('concern,topic',[('money',{}),('money',{'choice':'pay'}),('money',{'choice3':'keep'}),('money',{'choice':'invest'}),('money',{'choice':'estate'}),('work',{}),('work',{'choice':'exam'}),('love',{}),('people',{}),('dir',{}),('health',{})])
def test_first_reading_gives_real_answers_for_twenty_pairs_and_exact_concern(charts,concern,topic):
    for f in charts.values():
        p=analyze(f,'pungun',concern,topic);ctx=RuleContext(f,'pungun',concern,topic)
        item=editorial(p)
        rows=[segment(ctx,s)['html'] for s in ('portrait','0','2')]
        opening=item.get('opening')
        assert escape(opening['headline'] if opening else item['headline']) in rows[0]
        assert (opening['scene'] if opening else item['inner']) in visible(rows[0])
        from engine.self_knowledge_synthesis import position_reading
        assert position_reading(p,portrait(p)) in visible(rows[1])
        if opening:assert opening['action'] in visible(rows[2])
        assert all(o['label'] in visible(rows[2]) for o in item['problem']['options'])
        assert item['depth']['question'] not in ' '.join(visible(row) for row in rows)
        assert item['recognition']['question'] not in ' '.join(visible(row) for row in rows)
        assert sum(len(visible(row)) for row in rows)<1000
        free=continuation(p)
        for row,anchor in zip(rows,('free-reading-reason',)*3):
            assert f'/pay?step=d0#{anchor}' in row
            assert f'id="{anchor}"' in free
            assert f'data-self-id="{item["id"]}"' in row
        assert f'data-self-id="{item["id"]}"' in free
        assert (opening['scene'] if opening else item['inner']) in visible(free)
        assert item['depth']['question'] not in visible(free)
        assert escape(opening['action'] if opening else item['depth']['insight']) in free and escape(item['caveat']) in free
        assert all('teaser-mask' not in row and '••••' not in row for row in rows)
        delivered=present_hook_segments(ctx,[])
        assert len(delivered)==3 and SAFE_FALLBACK not in str(delivered)
        assert all('data-complete-first-reading' in row['reader_html'] for row in delivered)
        assert all(o['label'] in visible(delivered[2]['reader_html']) for o in item['problem']['options'])

def test_same_person_has_stable_identity_but_different_reflection_questions(charts):
    for f in charts.values():
        items=[editorial(analyze(f,'pungun',c,t)) for c,t in [('money',{}),('work',{}),('love',{})]]
        assert len({x['headline'] for x in items})==1
        assert len({x['id'] for x in items})==1
        assert len({x['reflection'] for x in items})==3
        assert all(x['evidence_ids'] for x in items)
    assert len({x[0] for x in PAIRS.values()})==20
    for pair in PAIRS:
        assert PAIRS[pair]!=PAIRS[tuple(reversed(pair))]


def test_deeper_questions_and_explanations_are_distinct_across_twenty_pairs(charts):
    from engine.self_knowledge_depth import DEPTH
    assert set(DEPTH)==set(PAIRS)
    items=[editorial(analyze(f,'pungun','money',{})) for f in charts.values()]
    assert len({x['depth']['question'] for x in items})==20
    assert len({x['depth']['title'] for x in items})==20
    assert len({o['text'] for x in items for o in x['depth']['options']})==40
    for item in items:
        a,b=item['depth']['options']
        assert [a['id'],b['id']]==['a','b']
        assert a['label']!=b['label'] and a['text']!=b['text']


def test_browser_payload_preserves_authored_explanations_and_escaping(charts):
    import json
    from html.parser import HTMLParser
    class Payload(HTMLParser):
        def handle_starttag(self,tag,attrs):
            attrs=dict(attrs)
            if 'data-self-reading' in attrs:self.value=json.loads(attrs['data-self-reading'])
    for f in charts.values():
        ctx=RuleContext(f,'pungun','money',{})
        expected=editorial(analyze(f,'pungun','money',{}))['depth']
        for row in present_hook_segments(ctx,[]):
            parser=Payload();parser.feed(row['reader_html'])
            assert parser.value['depth']==expected


def test_rest_and_rejection_do_not_gain_a_task(charts):
    f=next(iter(charts.values()))
    for topic in ({'choice5':'pause'},{'choice4':'overloaded'}):
        ctx=RuleContext(f,'pungun','money',topic)
        assert all('data-complete-first-reading' not in segment(ctx,s)['html'] for s in ('portrait','0','2'))
    ctx=RuleContext(f,'pungun','love');ctx.revise()
    assert '앞선 결론을 보류' in segment(ctx,'portrait')['html']
