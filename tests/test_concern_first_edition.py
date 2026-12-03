"""Regressions for the full-page audit: meaning, partial answers and provenance."""
import copy,json,re
from pathlib import Path
from datetime import date
import pytest
from engine.calendar import build_chart
from engine.features import build_features
from engine.reading_context import ReadingContext
from engine.concern_reading import NAMES,subject,questions
from engine.report import build_report,_plain
from engine.plain_reading import text,html
from engine.display_copy import present

ROOT=Path(__file__).resolve().parents[1]
LENSES=json.loads((ROOT/'apps/web/lib/character-profiles.json').read_text(encoding='utf-8'))

@pytest.fixture(scope='module')
def f():return build_features(build_chart(1993,11,25,None,None,'F',hour_known=False),as_of=date(2026,10,1))

@pytest.mark.parametrize('lens',LENSES)
@pytest.mark.parametrize('concern',NAMES)
def test_all_supported_pairs_have_a_complete_current_edition(f,lens,concern):
    ctx=ReadingContext(f,lens,concern)
    rep=build_report(f,'complete-edition',lens,'all',concern)
    assert rep['extra_error'] is None
    from engine.character_speech import render
    assert render(ctx.action,lens,concern,f.sex)==rep['practice']['action']
    for c in rep['cuts']:
        assert c['html']==c['reader_html']
        assert c['reader_title']
        assert not any(s in c['reader_html'] for s in ('무쇠로 났','성격을 물려받','값을 깎아 준 적','돈 셈을 자주 했','다 알아보고도 첫 발','이십 년을 끌고')),(lens,concern,c['id'])
    first=next(c for c in rep['cuts'] if c['id']=='spine_depth')
    from engine.reading_intent import orientation
    assert render(orientation(ctx),lens,concern,f.sex) in first['html']
    assert '여덟 글자' not in ''.join(c['html'] for c in rep['cuts'])

@pytest.mark.parametrize('concern',NAMES)
def test_new_optional_questions_use_the_requested_concern(f,concern):
    spec=questions('pungun',concern)
    assert NAMES[concern] in spec['q4'] and NAMES[concern] in spec['q5']
    assert not {'a','b','c','d','e'} & {o['id'] for o in spec['options4']+spec['options5']}
    ctx=ReadingContext(f,'pungun',concern,{'choice5':'pause'})
    assert [a['slot'] for a in ctx.answers]==[5]
    assert '쉬어도' in ctx.action
    assert NAMES[concern] in ctx.action
    ctx.revise()
    assert '쉬어도' in ctx.action

@pytest.mark.parametrize('lens',LENSES)
def test_no_answer_and_partial_answers_do_not_change_birth_calculation(f,lens):
    before=copy.deepcopy(f)
    for concern in NAMES:
        plain=ReadingContext(f,lens,concern)
        answered=ReadingContext(f,lens,concern,{'choice4':'shared','choice5':'compare'})
        assert len(answered.answers)==2
        assert answered.action!=plain.action
        assert '비교' in answered.action
    assert f==before

def test_second_answer_mapping_is_independent_of_first(f):
    from engine.topic import table
    for option,group in table()['SUB2_GRP']['work'].items():
        ctx=ReadingContext(f,'pungun','work',{'choice2':option})
        assert ctx.primary==group
        assert [a['slot'] for a in ctx.answers]==[2]

def test_fifth_legacy_option_keeps_no_contact_and_rest_boundaries(f):
    assert '다른 계정' in ReadingContext(f,'yeondam','love',{'choice5':'e'}).action
    assert '쉬어도' in ReadingContext(f,'dongja','work',{'choice5':'e'}).action
    assert '쉬어도' in ReadingContext(f,'dongja','work',{'choice4':'c'}).action

def test_summary_daily_and_hook_use_current_concern(f):
    from engine.summary import build_summary
    from engine.daily import build_daily
    from engine.concern_reading import hook_segment
    chart=build_chart(1993,11,25,None,None,'F',hour_known=False)
    headlines=[];actions=[]
    for concern in NAMES:
        ctx=ReadingContext(f,'pungun',concern)
        summary=build_summary(chart,f,concern,topic={'choice5':'pause'})
        assert '쉬어도' in summary['three_lines'][1]
        assert '끝까지 해낼 힘이 없' not in str(summary)
        daily=build_daily(f,date(2026,10,1),concern)
        assert daily['lines']==daily['reader_lines']
        actions.append(daily['reader_lines'][-1])
        headlines.append(hook_segment(ctx,'0')['html'])
    assert len(set(headlines))==7
    assert len(set(actions))==7

def test_preview_comes_from_the_current_paid_body(f):
    for lens in ('pungun','nopa','yeondam'):
        free=build_report(f,'preview',lens,'free','real_estate')
        paid=build_report(f,'preview',lens,'all','real_estate')
        body={c['id']:_plain(c['html']) for c in paid['cuts']}
        for locked in free['locked']:
            sample=_plain(locked['teaser']).rstrip(' —…')
            assert sample in body[locked['id']],(lens,locked['id'],sample)
            assert len(sample)<=52
            assert 'html' not in locked and 'reader_html' not in locked

def test_names_identifiers_numbers_and_ordinary_words_survive_plain_language():
    payload={'name':'정인','features':{'strength':'신강','flow':'식상'},'source':'정인님, 상관 2개를 그대로 봅니다.'}
    got=present(payload)
    assert got['name']=='정인' and got['features']==payload['features']
    assert '정인님' in got['source'] and '그대로' in got['source']
    source='<p data-kind="상관">상관 2개 · 2026년</p><table><tr><td>甲 2.3</td></tr></table>'
    converted=html(source)
    assert 'data-kind="상관"' in converted
    assert re.findall(r'\d+(?:\.\d+)?',source)==re.findall(r'\d+(?:\.\d+)?',converted)

def test_quality_checks_do_not_claim_to_measure_meaning():
    from quality_dashboard import measure
    rubric=json.loads((ROOT/'seed/quality95-rubric.json').read_text(encoding='utf-8'))
    keys={k for _,ks in rubric['quality'] for k in ks}
    result=measure(rubric,{'metrics':{k:100 for k in keys}})
    rows={r['name']:r for r in result['quality']}
    for name in ('고민 적합성','개인화','일관성','추가 해석 가치','유료 가치'):
        assert rows[name]['score'] is None and 'meaning_review' in rows[name]['unmeasured']

def test_member_save_keeps_partial_answers_and_invalidates_its_local_cache():
    source=(ROOT/'apps/web/lib/member.ts').read_text(encoding='utf-8')
    assert 'topicAnswers(s.topicPick)' in source
    assert 'JSON.stringify(topic??{})' in source
    assert 'topicPick?.choice?' not in source


def test_older_saved_answers_are_recovered_without_inventing_missing_slots():
    from routers.account import saved_topic
    from engine.character_consultation import INTERVIEWS
    old={'concern':'love','lens_id':'yeondam','report':{'reading_basis':{'answers':[INTERVIEWS['yeondam'][4][-1]['label']]}}}
    assert saved_topic(old)=={'choice5':'e'}
    old['topic']={'choice5':'pause','unknown':'private text'}
    assert saved_topic(old)=={'choice5':'pause'}


def test_older_shares_do_not_repeat_withdrawn_claims(monkeypatch):
    from routers.share import get_share
    import store
    snapshot={'headline':'끝까지 해낼 힘이 없다는 말','three_lines':['old'],'sections':[{'html':'old'}]}
    monkeypatch.setattr(store,'get_json',lambda _:snapshot)
    monkeypatch.setattr(store,'get_int',lambda _:0)
    got=get_share('old-share')
    assert got['sections']==[]
    assert '다시 계산할 수 없어요' in got['three_lines'][1]
    assert snapshot['headline']=='끝까지 해낼 힘이 없다는 말'


def test_current_visual_choices_do_not_assume_a_work_or_relationship_problem():
    from engine.visual import choices,scene_cut
    for lens in LENSES:
        row=choices(lens)['scene']
        if not row:continue
        assert '이번 고민' in row['title']
        for option in row['options']:
            assert option['id'].startswith('v2_')
            cut=scene_cut(lens,{'lens_id':lens,'pick':option['id']})
            assert option['label'] in cut['source']


@pytest.mark.parametrize('code',['INFP','ESTJ',None])
def test_personality_input_never_creates_a_type_from_birth(f,code):
    report=build_report(f,'personality-input','pungun','all','real_estate',axis4=code)
    for cut in report['cuts']:
        assert '사주 ENFP' not in cut['source']
        assert '여섯 글자에서 뽑은 넉 자' not in cut['source']
        assert '겹친 글자가' not in cut['html']
    if code:
        assert any('mbti-reading' in cut['html'] and code in cut['html'] for cut in report['cuts'])
