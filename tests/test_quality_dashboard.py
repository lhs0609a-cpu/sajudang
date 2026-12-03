import copy
import json

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

import quality_dashboard as q


@pytest.fixture
def sample():
    rubric = json.loads(q.RUBRIC.read_text(encoding='utf-8'))
    evidence = json.loads(q.EVIDENCE.read_text(encoding='utf-8'))
    evidence.get('metrics', {}).pop('load_timing', None)
    return rubric, evidence


def test_all_definitions_and_page_dimensions(sample):
    result = q.measure(*sample)
    assert len(result['dropout']) == 28
    assert len(result['quality']) == 12
    assert all(len(p['quality']) == 12 for p in result['pages'])
    assert set(result['source_routes']) <= {p['name'] for p in result['pages']}
    assert result['dropout'][1]['score'] is None  # Load timing has never been measured.
    assert result['target_met'] is False


def test_recalculates_dom_instead_of_trusting_score(sample):
    rubric, evidence = copy.deepcopy(sample)
    evidence['metrics']['load_timing'] = 100
    page = evidence['pages'][0]
    page['score'] = 100
    page['evidence'][0]['criteria'] = [False] * 6
    result = q.measure(rubric, evidence)
    measured = next(p for p in result['pages'] if p['name'] == page['name'])
    assert measured['dom_score'] == 83.33
    assert measured['status'] == 'fail'


def test_loading_failure_affects_entry_and_overall(sample):
    rubric, evidence = copy.deepcopy(sample)
    evidence['metrics']['load_timing'] = 80
    result = q.measure(rubric, evidence)
    assert result['overall_score'] is None
    assert result['counts']['fail']>0
    assert next(p for p in result['pages'] if p['name'] == '/')['status'] == 'fail'
    assert next(p for p in result['pages'] if p['name'] == '/?step=a1')['status'] == 'fail'


def test_dynamic_page_includes_linked_dropout_failures(sample):
    rubric, evidence = copy.deepcopy(sample)
    evidence['metrics']['test_sinsal_share'] = 60
    result = q.measure(rubric, evidence)
    page = next(p for p in result['pages'] if p['name'] == '/report/[id]')
    assert page['score'] is None and page['status']=='fail'
    assert any(r['route'] == '/report/pungun?tab=c5' for r in page['dropout'])


def test_missing_width_and_new_page_are_unmeasured(sample):
    rubric, evidence = copy.deepcopy(sample)
    page = evidence['pages'][0]
    page['evidence'].pop()
    result = q.measure(rubric, evidence, ['/new-feature'])
    for name in (page['name'], '/new-feature'):
        row = next(p for p in result['pages'] if p['name'] == name)
        assert row['score'] is None
        assert row['status'] == 'unmeasured'


def test_missing_or_invalid_metric_is_not_zero_or_pass(sample):
    rubric, evidence = copy.deepcopy(sample)
    evidence['metrics']['test_conversion_contracts'] = float('nan')
    assert q.measure(rubric, evidence)['quality'][0]['score'] is None
    evidence['metrics']['test_conversion_contracts'] = 0
    assert q.measure(rubric, evidence)['quality'][0]['status'] == 'fail'


def test_source_pages_aggregate_query_states(sample):
    result = q.measure(*sample)
    lobby = next(p for p in result['pages'] if p['name'] == '/lobby')
    assert lobby['dom_score'] is not None
    dynamic = next(p for p in result['pages'] if p['name'] == '/report/[id]')
    assert dynamic['dom_score'] is not None


def test_duplicate_observations_do_not_count_as_complete(sample):
    rubric, evidence = copy.deepcopy(sample)
    page = evidence['pages'][0]
    page['evidence'][-1] = copy.deepcopy(page['evidence'][0])
    result = q.measure(rubric, evidence)
    assert next(p for p in result['pages'] if p['name'] == page['name'])['score'] is None


def test_unavailable_evidence_still_lists_every_requirement(sample):
    rubric, _ = sample
    result = q.measure(rubric, {}, ['/new'])
    assert len(result['dropout']) == 28
    assert len(result['quality']) == 12
    assert len(result['pages'][0]['quality']) == 12
    assert result['counts']['pass'] == 0


def test_authenticated_admin_requires_full_interaction_checks(sample):
    rubric, evidence = copy.deepcopy(sample)
    page = next(p for p in evidence['pages'] if p['name'] == '/admin')
    page['authenticated'] = True
    page['additional_checks'] = [True] * 71
    result = q.measure(rubric, evidence)
    assert next(p for p in result['pages'] if p['name'] == '/admin')['score'] is None
    page['additional_checks'] = [False] * 12 + [True] * 60
    result = q.measure(rubric, evidence)
    admin = next(p for p in result['pages'] if p['name'] == '/admin')
    assert admin['score'] is None
    assert admin['dom_score']==83.33
    assert admin['status'] == 'fail'


def test_changed_rubric_invalidates_old_evidence(sample, tmp_path, monkeypatch):
    rubric, evidence = sample
    rubric_path = tmp_path / 'rubric.json'
    evidence_path = tmp_path / 'evidence.json'
    rubric_path.write_text(json.dumps(rubric), encoding='utf-8')
    evidence_path.write_text(json.dumps(evidence), encoding='utf-8')
    monkeypatch.setattr(q, 'RUBRIC', rubric_path)
    monkeypatch.setattr(q, 'EVIDENCE', evidence_path)
    result = q.dashboard()
    assert result['warning']
    assert all(r['score'] is None for r in result['quality'] + result['dropout'] + result['pages'])


def test_admin_authentication_precedes_measurement(monkeypatch):
    import keyguard
    from routers.admin import router
    monkeypatch.setattr(keyguard, 'FUNNEL_KEY', 'quality-test-secret')
    monkeypatch.setattr(q, 'dashboard', lambda: {'checked': True})
    app = FastAPI()
    app.include_router(router)
    with TestClient(app) as client:
        assert client.get('/v1/admin/quality').status_code == 401
        assert client.get('/v1/admin/quality', headers={'x-funnel-key': 'wrong'}).status_code == 401
        response = client.get('/v1/admin/quality', headers={'x-funnel-key': 'quality-test-secret'})
        assert response.status_code == 200
        assert response.json() == {'checked': True}
