import copy
import itertools
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import ValidationError
import content_review as review
import keyguard
from routers.admin import router

@pytest.fixture
def isolated(monkeypatch):
    rows={}
    counter=itertools.count(1)
    monkeypatch.setattr(review.store,'incr',lambda _:next(counter))
    monkeypatch.setattr(review,'current_revision',lambda:'revision-a')
    monkeypatch.setattr(review.store,'set_json',lambda k,v:rows.__setitem__(k,copy.deepcopy(v)))
    monkeypatch.setattr(review.store,'scan',lambda p:[(k,copy.deepcopy(v)) for k,v in rows.items() if k.startswith(p)])
    monkeypatch.setattr(keyguard,'FUNNEL_KEY','review-test-secret')
    app=FastAPI();app.include_router(router)
    return TestClient(app),rows

def payload():
    return dict(revision='revision-a',page_id='a7',character='풍운도령',concern='부동산',scenario='선택 없음 · 무료 첫 방문',
                viewport='mobile',method='editor',reviewer='검토자 A',
                checks={c['id']:dict(status='pass',evidence='실제 화면을 읽고 확인한 구체적인 근거입니다.') for c in review.CRITERIA})

def test_no_fabricated_reviews_on_first_load(isolated):
    data=review.dashboard()
    assert len(data['criteria'])==21 and len(data['pages'])>=40
    assert {'direct_address','substance','visual_priority'} <= {c['id'] for c in data['criteria']}
    assert not data['cases'] and not data['history']
    assert all(p['status']=='unreviewed' for p in data['pages'])
    assert data['quality95']['overall_score'] is None
    assert data['quality95']['achieved_cases']==0

def test_read_and_write_require_admin(isolated):
    client,rows=isolated
    assert client.get('/v1/admin/content-review').status_code==401
    assert client.post('/v1/admin/content-review',json=payload()).status_code==401
    assert not rows

def test_all_checks_and_concrete_evidence_are_required(isolated):
    p=payload();del p['checks']['grounding']
    with pytest.raises(ValidationError):review.Review(**p)
    p=payload();p['checks']['clarity']['evidence']='좋음'
    with pytest.raises(ValidationError):review.Review(**p)
    for criterion in review.CRITERIA:
        if not criterion['optional']:
            p=payload();p['checks'][criterion['id']]['status']='na'
            with pytest.raises(ValidationError):review.Review(**p)

def test_pending_drafts_and_failed_criteria_do_not_pass(isolated):
    p=payload();p['checks']['relevance']={'status':'pending','evidence':''}
    row=review.save(review.Review(**p),'actual-admin')
    assert row['status']=='pending'
    p['checks']['clarity']['status']='fail'
    assert review.save(review.Review(**p),'actual-admin')['status']=='fail'
    assert next(p for p in review.dashboard()['pages'] if p['id']=='a7')['status']=='fail'

def test_records_are_persistent_separate_scopes_and_keep_history(isolated):
    client,rows=isolated;headers={'x-funnel-key':'review-test-secret'}
    first=client.post('/v1/admin/content-review',json=payload(),headers=headers)
    assert first.status_code==200 and first.json()['actor']=='key'
    p=payload();p['checks']['relevance']['status']='fail'
    assert client.post('/v1/admin/content-review',json=p,headers=headers).status_code==200
    p=payload();p['viewport']='desktop';review.save(review.Review(**p),'admin')
    p=payload();p['character']='행수';review.save(review.Review(**p),'admin')
    p=payload();p['method']='user';review.save(review.Review(**p),'admin')
    d=client.get('/v1/admin/content-review',headers=headers).json()
    assert len(d['history'])==5 and len(d['cases'])==4
    assert len(rows)==5
    assert next(p for p in d['pages'] if p['id']=='a7')['status']=='fail'
    assert next(p for p in d['pages'] if p['id']=='a1')['status']=='unreviewed'
    assert {r['method'] for r in d['cases']}=={'user','editor'}

def test_changed_content_invalidates_old_reviews_and_rejects_stale_save(isolated,monkeypatch):
    client,_=isolated;review.save(review.Review(**payload()),'admin')
    monkeypatch.setattr(review,'current_revision',lambda:'revision-b')
    d=review.dashboard()
    assert d['cases'][0]['status']=='stale'
    assert next(p for p in d['pages'] if p['id']=='a7')['status']=='stale'
    r=client.post('/v1/admin/content-review',json=payload(),headers={'x-funnel-key':'review-test-secret'})
    assert r.status_code==409 and len(review.dashboard()['history'])==1

def test_changed_standards_also_require_review(isolated,monkeypatch):
    review.save(review.Review(**payload()),'admin')
    monkeypatch.setattr(review,'VERSION','reader-design-v2')
    assert review.dashboard()['cases'][0]['status']=='stale'

def test_interpretation_catalog_is_unreviewed_until_linked_evidence(isolated):
    d=review.dashboard();assert len(d['units'])>=30
    assert all(u['status']=='unreviewed' and u['expert_cases']==0 for u in d['units'])
    p=payload();p['unit_ids']=[d['units'][0]['id']];p['method']='expert'
    review.save(review.Review(**p),'admin')
    units=review.dashboard()['units']
    assert units[0]['status']=='recorded' and units[0]['expert_cases']==1
    assert all(u['status']=='unreviewed' for u in units[1:])

def test_unknown_or_repeated_interpretation_ids_are_rejected(isolated):
    for ids in [['not-a-rule'],['role:0:absent']*2]:
        p=payload();p['unit_ids']=ids
        with pytest.raises(ValidationError):review.Review(**p)


def scored_payload():
    p=payload()
    for check in p['checks'].values():
        check.update(score=97,evidence='검토한 실제 문장을 인용하고 선택한 상황과 비교하여 해당 항목을 충족하는 이유를 기록합니다.')
    return p


def test_quality_target_is_the_worst_criterion_not_an_average(isolated):
    p=scored_payload();p['checks']['depth']['score']=94
    result=review.save(review.Review(**p),'reviewer')
    assert result['quality95']['minimum']==94
    assert result['quality95']['below_target']==['depth']
    assert not result['quality95']['met']
    p['checks']['depth']['score']=95
    assert review.save(review.Review(**p),'reviewer')['quality95']['met']


def test_a_pass_without_scores_is_not_95(isolated):
    result=review.save(review.Review(**payload()),'reviewer')
    assert result['status']=='pass'
    assert result['quality95']['minimum'] is None
    assert not result['quality95']['met']
    assert len(result['quality95']['unscored'])==21


def test_stale_or_missing_criterion_cannot_pass_quality_target(isolated,monkeypatch):
    row=review.save(review.Review(**scored_payload()),'reviewer')
    assert not review.target95(row,'changed-revision')['met']
    row['checks'].pop('depth')
    assert not review.target95(row,'revision-a')['met']


@pytest.mark.parametrize('score,status',[(100,'pending'),(100,'na'),(95,'fail'),(101,'pass'),(-1,'pass'),(95.5,'pass')])
def test_invalid_scores_are_rejected(isolated,score,status):
    p=scored_payload();p['checks']['depth'].update(score=score,status=status)
    with pytest.raises(ValidationError):review.Review(**p)
