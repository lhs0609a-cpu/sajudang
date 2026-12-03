"""Meaning stays concrete while all twenty speakers keep their own voices."""
import json,re
from pathlib import Path
from datetime import date
import pytest
from engine.character_speech import render,DATA,focus,VERSION
from engine.calendar import build_chart
from engine.features import build_features
from engine.reading_context import ReadingContext
from engine.concern_reading import NAMES,present_hook_segments
from engine.report import build_report
from engine.summary import build_summary,share_payload
from engine.display_copy import present
from engine import lens

ROOT=Path(__file__).resolve().parents[1]
LENSES=list(DATA['characters'])

@pytest.fixture(scope='module')
def f():return build_features(build_chart(1993,11,25,None,None,'F',False),as_of=date(2026,10,1))

def test_shared_public_copy_and_all_five_voices():
    assert len(LENSES)==20
    assert (ROOT/'seed/character-speech.json').read_bytes()==(ROOT/'apps/web/lib/character-speech.json').read_bytes()
    assert len({lens.view(l)['voice'] for l in LENSES})==5
    for concern in NAMES:
        assert len(set(DATA['questions'][concern].values()))==20
    for row in DATA['characters'].values():
        assert all(row.values())
        assert not re.search(r'통근|용신|십신|기운|그릇|판세|격국',str(row))

@pytest.mark.parametrize('lid',LENSES)
@pytest.mark.parametrize('concern',NAMES)
def test_every_character_and_concern_keep_specific_topic_and_voice(f,lid,concern):
    ctx=ReadingContext(f,lid,concern)
    segs=present_hook_segments(ctx,[{'stage':'portrait','statement_id':'example'}])
    rep=build_report(f,'character-easy',lid,'free',concern)
    expected=render(focus(ctx),lid,concern,f.sex)
    assert 'first-reading-teaser' in segs[0]['html']
    assert rep['opening'] is None
    assert rep['speech_version']==VERSION
    assert present(rep)==rep, 'HTTP middleware must not flatten character speech'
    from engine.rule_reading import analyze
    from engine.rule_consultation import action
    from engine.rule_speech import render as rule_speech
    assert rep['practice']['action']==rule_speech(action(analyze(f,lid,concern)),lid)
    assert segs[0]['html']==segs[0]['reader_html']
    assert '여덟 글자' not in str(rep['cuts'])
    assert all('html' not in c and 'reader_html' not in c for c in rep['locked'])

@pytest.mark.parametrize('lid',LENSES)
def test_summary_saved_share_and_rest_keep_the_same_speaker(f,lid):
    topic={'choice5':'pause'}
    ctx=ReadingContext(f,lid,'real_estate',topic)
    rep=build_report(f,'rest',lid,'all','real_estate',extras={'topic':topic})
    summary=build_summary(None,f,'real_estate',lens_id=lid,topic=topic)
    from engine.reading_intent import orientation,closing
    assert rep['opening'] is None
    assert summary['interpretation']['fingerprint']==rep['reading_basis']['interpretation']['fingerprint']
    assert rep['practice']['suggestion_available'] is False
    shared=share_payload(summary)
    assert present(shared)==shared
    assert not any(s['id']=='pillars' for s in shared['sections'])

@pytest.mark.parametrize('lid',LENSES)
def test_preserve_quotes_names_html_and_calculation_numbers(lid):
    source='<p data-kind="신강">“오늘은 결정하지 않고 쉬고 싶어요” · <q>그대가 좋아요</q> · <code>신강</code> · 2026년 2.3</p>'
    got=render(source,lid,name='정인')
    for value in ('data-kind="신강"','“오늘은 결정하지 않고 쉬고 싶어요”','<q>그대가 좋아요</q>','<code>신강</code>','2026년 2.3'):assert value in got
    assert '정인' in render('정인님, 확인해 보세요.',lid,name='정인')

def test_register_is_not_flattened_and_questions_are_questions():
    text='대출 이자와 관리비를 확인해 보세요. 생활비가 남나요?'
    endings={'pungun':('보시오.','남소?'),'cheongam':('보게.','남나?'),
             'sigye':('보십시오.','남습니까?'),'jeokhyeol':('봐.','남아?'),
             'eunbyeol':('보세요.','남나요?')}
    for lid,parts in endings.items():
        got=render(text,lid)
        assert all(p in got for p in parts),(lid,got)

def test_api_middleware_keeps_voiced_hook_and_summary():
    from fastapi.testclient import TestClient
    from main import app
    with TestClient(app) as client:
        chart=client.post('/v1/chart',json=dict(year=1993,month=11,day=25,hour=None,minute=None,sex='F',hour_known=False,birth_city='서울')).json()
        for lid in LENSES:
            payload=dict(chart_id=chart['chart_id'],lens_id=lid,concern='real_estate')
            hook=client.post('/v1/hook',json=payload)
            assert hook.status_code==200
            first=hook.json()['segments'][0]
            assert first['no']==render(DATA['characters'][lid]['no'],lid,'real_estate','F')
            summary=client.post('/v1/summary',json=payload)
            assert summary.status_code==200 and summary.json()['speech_version']==VERSION

            report=client.post('/v1/report',json=payload)
            assert report.status_code==200
            data=report.json()
            assert data['speech_version']==VERSION
            assert data['opening'] is None
            from engine.rule_reading import VERSION as RULE_VERSION
            assert data['reading_basis']['interpretation']['version']==RULE_VERSION
            assert not any('html' in c or 'reader_html' in c for c in data['locked'])
            assert '풀이이' not in str(data)


@pytest.mark.parametrize('lid',LENSES)
@pytest.mark.parametrize('concern',NAMES)
def test_paid_chapters_keep_readable_particles_and_partial_previews(f,lid,concern):
    full=build_report(f,'word-regression',lid,'all',concern)
    free=build_report(f,'word-regression',lid,'free',concern)
    for cut in full['cuts']:
        visible=re.sub(r'<[^>]+>','',cut['reader_html'])
        assert not re.search(r'일”으로|글자이 |글자을 |풀이이|충·합',visible),(lid,cut['id'])
        for match in re.finditer(r'([가-힣])”(?:와|를) ',visible):
            assert (ord(match[1])-0xAC00)%28==0,(lid,cut['id'],match.group())
    for cut in free['locked']:
        assert 'html' not in cut and 'reader_html' not in cut
        teaser=re.sub(r'<[^>]+>','',cut['reader_teaser'])
        assert len(teaser)<=100,(lid,cut['id'])
