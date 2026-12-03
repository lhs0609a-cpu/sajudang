"""Free content earns a complete answer before any paid continuation."""
from copy import deepcopy
from datetime import date
from dataclasses import replace
import pytest
from engine.calendar import build_chart
from engine.features import build_features
from engine.report import build_report
from engine import rule_reading as r, rule_free_depth as depth
from engine.evidence_packet import LENS_AXES


@pytest.fixture(scope='module')
def f():
    return build_features(build_chart(1993,11,25,None,None,'F',False),as_of=date(2026,10,5))


@pytest.mark.parametrize('concern',r.NAMES)
@pytest.mark.parametrize('lid',LENS_AXES)
def test_free_includes_complete_analysis_before_paid_next(f,concern,lid):
    report=build_report(f,'free-value',lid,'free',concern,extras={'topic':{'choice4':'ready','choice5':'compare'}})
    cuts={x['id']:x for x in report['cuts']}
    assert {'spine_depth','concern_scale','concern_turn','spine_scene','lens_bridge'} <= cuts.keys()
    assert 'data-free-analysis="complete"' in cuts['spine_depth']['html']
    assert cuts['concern_scale']['html'].count('<tr>')==6
    assert not {'concern_scale','concern_turn'} & {x['id'] for x in report['locked']}
    paid=report['free_journey']['paid']
    if report['sells']:
        assert paid and paid['chapter_id']=='daeun_now'
        assert paid['chapter_id'] in {x['id'] for x in report['locked']}
    else:assert paid is None


def test_expressed_and_hidden_facets_are_not_collapsed_into_same_reading(f):
    p=r.analyze(f,'pungun','money')
    assert any(v['roots'] for v in depth.facet_rows(p,'재성').values())
    q=replace(p,facts=deepcopy(p.facts))
    # Keep the same five-group totals, switch an observed subtype only.
    for ident,row in q.facts.items():
        if ident.startswith('natal.') and ident.endswith('.hidden'):
            for h in row['value']:
                if h['ten_god'] in ('정재','편재'):
                    h['ten_god']='편재' if h['ten_god']=='정재' else '정재'
    assert depth.facets(p,'재성')!=depth.facets(q,'재성')
    assert p.facts['role.재성']==q.facts['role.재성']


def test_worked_case_changes_application_with_placement(f,monkeypatch):
    import engine.evidence_packet as ep
    original=ep.role_evidence
    cases=[]
    for stems,roots in [(('월주',),()),((),('월주',))]:
        def altered(chart):
            rows=original(chart)
            rows['재성']=replace(rows['재성'],stems=stems,roots=roots,main_roots=(),season=False)
            return rows
        monkeypatch.setattr(ep,'role_evidence',altered)
        p=r.analyze(f,'pungun','money',{'choice':'pay','choice3':'earn'})
        cases.append(depth.worked_case(p)['paragraphs'])
    assert cases[0][1:]!=cases[1][1:]
    assert '지속할 조건' in cases[0][2]
    assert '평가 항목' in cases[1][2]


@pytest.mark.parametrize('topic',[{'choice5':'pause'},{'choice4':'overloaded'}])
def test_expansion_does_not_assign_tasks_to_someone_asking_to_rest(f,topic):
    p=r.analyze(f,'pungun','money',topic)
    assert not depth.sections(p)
    report=build_report(f,'rest','pungun','free','money',extras={'topic':topic})
    cuts={x['id']:x for x in report['cuts']}
    assert '<table' not in cuts['concern_scale']['html']
    assert '별도의 실행 과제' in cuts['concern_turn']['html']
    assert report['free_journey']['paid'] is None


@pytest.mark.parametrize('concern',r.NAMES)
def test_expanded_claims_keep_real_evidence_and_no_invented_pillar(f,concern):
    p=r.analyze(f,'pungun',concern)
    for row in depth.sections(p):
        assert set(row['evidence_ids'])<=p.facts.keys()
        assert '시주' not in ''.join(row['paragraphs'])
        assert len(row['paragraphs'])>=3
