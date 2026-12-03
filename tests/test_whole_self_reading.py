import json
from html.parser import HTMLParser
import pytest
from test_paid_signature import charts
from engine.rule_reading import analyze,RuleContext
from engine.self_knowledge import build,PAIRS
from engine.self_knowledge_story import STORIES
from engine.self_knowledge_mbti import AXES
from engine.mbti_reading import TYPES
from engine.concern_reading import present_hook_segments
from engine.report import build_report
from engine.guard import enforce,SAFE_FALLBACK

class Payload(HTMLParser):
    def handle_starttag(self,tag,attrs):
        d=dict(attrs)
        if 'data-self-reading' in d:self.value=json.loads(d['data-self-reading'])

def test_every_pair_has_substantive_distinct_lower_chapters(charts):
    assert set(STORIES)==set(PAIRS)
    for key in ('loop','relationship','strength','question'):
        rows=[]
        for f in charts.values():
            item=build(analyze(f,'pungun','work',{}))
            a,b=item['story']['a'][key],item['story']['b'][key]
            assert a!=b and len(a)>20 and len(b)>20
            rows.extend((a,b))
        assert len(set(rows))==40

@pytest.mark.parametrize('mbti',list(TYPES))
def test_all_mbti_types_affect_first_and_whole_reading_without_altering_natal_identity(charts,mbti):
    for f in charts.values():
        p=analyze(f,'pungun','money',{});plain=build(p)
        p.packet['self_mbti']=mbti;item=build(p)
        assert item['id']==plain['id'] and item['basis']==plain['basis']
        assert [x['code'] for x in item['mbti']['axes']]==list(mbti)
        ctx=RuleContext(f,'pungun','money',{});ctx.axis4=mbti
        rows=present_hook_segments(ctx,[])
        for row in rows:
            assert SAFE_FALLBACK not in row['reader_html']
            parser=Payload();parser.feed(row['reader_html'])
            assert parser.value['mbti']['type']==mbti
        assert AXES[mbti[2]][1] in rows[0]['reader_html']

@pytest.mark.parametrize('concern',['money','work','love','people','dir','health'])
def test_entire_free_report_has_no_old_advice_tables_and_keeps_entitlements(charts,concern):
    f=next(iter(charts.values()))
    reports=[build_report(f,'whole-test','pungun','free',concern,axis4=t) for t in ('INFP','ESTJ',None)]
    for rep,t in zip(reports,('INFP','ESTJ',None)):
        assert {c['id'] for c in rep['cuts']}=={'chart','spine_depth'}
        assert rep['practice'] is None and rep['free_workbench'] is None
        core=next(c for c in rep['cuts'] if c['id']=='spine_depth')['reader_html']
        assert SAFE_FALLBACK not in core
        assert all(word not in core for word in ('비교할 역할','이 역할의 실제 쓰임','reading-additional-cases'))
        parser=Payload();parser.feed(core)
        assert (parser.value['mbti']['type'] if parser.value['mbti'] else None)==t
        assert all('html' not in c and 'reader_html' not in c for c in rep['locked'])
        assert rep['free_journey']['paid']['chapter_id'] in {c['id'] for c in rep['locked']}
    assert reports[0]['cuts']!=reports[1]['cuts']!=reports[2]['cuts']

def test_partial_birth_and_rest_do_not_invent_scope(charts):
    f=next(iter(charts.values()))
    p=analyze(f,'pungun','money',{});item=build(p)
    assert '시주' not in item['basis'] or '제외' in item['basis']
    assert all(x['span'] and x['gz'] for x in item['periods'])
    for topic in ({'choice5':'pause'},{'choice4':'overloaded'}):
        rep=build_report(f,'whole-rest','pungun','free','money',extras={'topic':topic})
        assert 'data-self-story' not in str(rep['cuts'])
        assert rep['free_journey']['paid'] is None

def test_paid_preview_is_real_interpretation_in_the_paid_body(charts):
    from html import unescape
    for f in charts.values():
        free=build_report(f,'preview','pungun','free','money')
        paid=build_report(f,'preview','pungun','all','money')
        preview=next(c for c in free['locked'] if c['id']=='concern_pattern')
        actual=next(c for c in paid['cuts'] if c['id']=='concern_pattern')
        assert '실제로 겪은 일인지 확인한 진단' not in preview['reader_teaser']
        assert unescape(preview['teaser']) in unescape(actual['reader_html'])
