"""
API 계층 테스트 — docs/02 §5

여기서 지키는 것
    · 문장 원문·뱅크 키·조건식이 응답에 새지 않는다
    · 계산할 수 없으면 지어내지 않고 거절한다
    · 브레이크가 실제로 막는다
    · 공감률은 100건 전에는 숫자를 주지 않는다
"""
from __future__ import annotations

import os
import tempfile

import pytest

os.environ.setdefault("STATEMENT_LOG_PATH",
                      os.path.join(tempfile.gettempdir(), "sajudang_test_log.jsonl"))

from fastapi.testclient import TestClient          # noqa: E402

import store                                       # noqa: E402
from engine import character_consultation          # noqa: E402
from main import app                               # noqa: E402

BIRTH = {"year": 1993, "month": 5, "day": 15, "hour": 10, "minute": 20,
         "hour_known": True, "sex": "F", "birth_city": "서울"}


@pytest.fixture(scope="module")
def client():
    return TestClient(app)


@pytest.fixture(scope="module")
def chart_id(client):
    return client.post("/v1/chart", json=BIRTH).json()["chart_id"]


# ── /health ────────────────────────────────────────────────
def test_hook_agreement_is_bound_to_the_displayed_text(client, chart_id):
    import hashlib
    response=client.post('/v1/hook',json={'chart_id':chart_id,'concern':'work','lens_id':'pungun'})
    assert response.status_code==200
    for segment in response.json()['segments']:
        digest=hashlib.sha256(segment['reader_html'].encode()).hexdigest()[:16]
        assert segment['statement_id'].endswith(':text:'+digest)
        assert len(segment['statement_id'])<=200


def test_health(client):
    r = client.get("/health").json()
    assert r["ok"] is True
    assert r["tz_source"].startswith("tzdata"), "tzdata 없이 돌고 있습니다"


# ── /v1/chart ──────────────────────────────────────────────
def test_chart_returns_features(client):
    r = client.post("/v1/chart", json=BIRTH)
    assert r.status_code == 200
    f = r.json()["features"]
    assert [p["gz"] for p in f["pillars"]] == ["癸酉", "丁巳", "丙申", "癸巳"]


def test_chart_is_cached(client):
    client.post("/v1/chart", json=BIRTH)
    assert client.post("/v1/chart", json=BIRTH).json()["cached"] is True


def test_chart_rejects_hour_known_without_hour(client):
    bad = dict(BIRTH, hour=None, minute=None, hour_known=True)
    assert client.post("/v1/chart", json=bad).status_code == 422


def test_chart_rejects_out_of_range_year(client):
    assert client.post("/v1/chart", json=dict(BIRTH, year=1850)).status_code == 422


def test_chart_without_hour_returns_three_pillars(client):
    r = client.post("/v1/chart",
                    json=dict(BIRTH, hour=None, minute=None, hour_known=False))
    f = r.json()["features"]
    assert len(f["pillars"]) == 3
    assert f["correction"]["hour_used"] is False


# ── /v1/hook ───────────────────────────────────────────────
def test_hook_returns_segments(client, chart_id):
    r = client.post("/v1/hook", json={"chart_id": chart_id, "concern": "love",
                                      "axis4": "INFP", "lens_id": "pungun"})
    assert r.status_code == 200
    segs = r.json()["segments"]
    # ★ 「어떤 사람인가」 가 맨 앞에 섭니다 (2026-09-24). 손님이 먼저
    #   바라는 것은 판정이 아니라 **알아봐 주는 것**이오.
    assert [s["stage"] for s in segs] == ["portrait", "0", "2"]
    assert all(s["statement_id"] for s in segs)


@pytest.mark.parametrize('topic', [{'choice4':'c'}, {'choice5':'e'}, {'choice':'','choice5':'e'}])
@pytest.mark.parametrize('misses',[0,2])
def test_partial_answers_survive_first_reading_and_report(client, chart_id, topic, misses):
    hook = client.post('/v1/hook', json={'chart_id':chart_id,'lens_id':'yeondam','concern':'love','topic':topic,'misses':misses})
    assert hook.status_code == 200, hook.text
    report = client.post('/v1/report', json={'chart_id':chart_id,'lens_id':'yeondam','concern':'love','tier':'free','extras':{'topic':topic}})
    assert report.status_code == 200, report.text
    result = report.json()
    assert not result.get('extra_error')
    assert len(result['reading_basis']['input_answers']) == 1
    if topic.get('choice5'):
        action = next(row for row in hook.json()['segments'] if row['stage']=='2')
        assert '연락' in action['reader_html']
        assert result['practice']['action'] in action['reader_html']
        assert result['practice']['source_kind']=='selected_answers'


def test_topic_spec_is_available_before_chart_and_love_is_specific(client):
    response=client.get('/v1/report/topic/love')
    assert response.status_code==200
    labels={row['label'] for row in response.json()['options']}
    assert {'짝사랑·썸','연애 중','연인과 갈등 중','결혼을 고민 중',
            '부부 관계','이별 중·이별 후','재회를 고민 중'} <= labels


@pytest.mark.parametrize('concern',['money','work','love','people','dir','health'])
def test_every_concern_asks_situation_problem_and_wanted_answer(client,concern):
    spec=client.get('/v1/report/topic/'+concern).json()
    assert all(spec.get(key) for key in ('q','options','q2','options2','q3','options3'))


@pytest.mark.parametrize('character', character_consultation.INTERVIEWS)
def test_each_character_adds_two_distinct_expert_questions(client, character):
    response=client.get('/v1/report/topic/work',params={'lens_id':character})
    assert response.status_code==200,response.text
    spec=response.json()
    assert all(spec.get(key) for key in ('character_axis','q4','options4','q5','options5'))


def test_all_three_answers_reach_the_first_reading(client,chart_id):
    response=client.post('/v1/hook',json={
        'chart_id':chart_id,'concern':'love','lens_id':'pungun',
        'topic':{'choice':'married','choice2':'trust','choice3':'marry'}})
    assert response.status_code==200,response.text
    asked=next(s for s in response.json()['segments'] if s['stage']=='portrait')
    assert all(word in asked['html'] for word in ('부부 관계','믿음·거짓말 문제','결혼 생활이 맞을지'))
    assert asked['response_kind'] == 'continue'
    assert asked['question'] == ''


def test_character_answers_are_acknowledged_without_duplicate_confirmation(client,chart_id):
    response=client.post('/v1/hook',json={
        'chart_id':chart_id,'concern':'love','lens_id':'pungun',
        'topic':{'choice':'married','choice2':'trust','choice3':'marry',
                 'choice4':'a','choice5':'b'}})
    assert response.status_code==200,response.text
    segments=response.json()['segments']
    specialist=next(row for row in segments if row['stage']=='portrait')
    assert '거의 나 혼자' in specialist['html']
    assert '감정과 관계' in specialist['html']
    assert '거의 나 혼자' in specialist['html'] and '감정과 관계' in specialist['html']
    assert specialist['response_kind'] == 'continue' and specialist['question'] == ''
    action = next(row for row in segments if row['stage'] == '2')
    assert 'first-reading-teaser' in action['html']
    assert '이번 주에 각자 맡은 일' not in action['html']
    assert '직급' not in action['html']


def test_unknown_hour_hook_never_claims_eight_known_characters(client):
    birth = {**BIRTH, 'hour_known':False, 'hour':None, 'minute':None}
    cid = client.post('/v1/chart', json=birth).json()['chart_id']
    spec = client.get('/v1/report/topic/work?lens_id=pungun').json()
    topic = {('choice' if n == 1 else f'choice{n}'):spec[('options' if n == 1 else f'options{n}')][0]['id']
             for n in range(1, 6)}
    result = client.post('/v1/hook', json={'chart_id':cid, 'concern':'work', 'lens_id':'pungun',
        'topic':topic})
    assert result.status_code == 200
    text = str(result.json()['segments'])
    assert '여덟 글자' not in text
    report = client.post('/v1/report',json={'chart_id':cid,'concern':'work','lens_id':'pungun','tier':'free'}).json()
    assert '여섯 글자' in str(report['reading_basis'])


def test_consultation_edition_invalidates_hook_cache(client, chart_id, monkeypatch):
    payload = {'chart_id':chart_id, 'concern':'work', 'lens_id':'pungun'}
    client.post('/v1/hook', json=payload)
    assert client.post('/v1/hook', json=payload).json()['cached']
    monkeypatch.setattr(character_consultation, 'VERSION', 'test-new-consultation-edition')
    response = client.post('/v1/hook', json=payload)
    assert response.status_code == 200
    assert not response.json()['cached']


@pytest.mark.parametrize('choice',[
    'alone','dating','conflict','marriage','married','broke','reunion','long'])
def test_love_situation_changes_the_first_reading(client,chart_id,choice):
    response=client.post('/v1/hook',json={
        'chart_id':chart_id,'concern':'love','lens_id':'pungun',
        'topic':{'choice':choice}})
    assert response.status_code==200,response.text
    segments=response.json()['segments']
    assert [s['stage'] for s in segments]==['portrait','0','2']
    from engine.topic import ask_spec
    label=next(x['label'] for x in ask_spec('love')['options'] if x['id']==choice)
    assert label in segments[0]['html']
    assert all('first-reading-teaser' in row['html'] for row in segments)
    assert all(row['response_kind']=='continue' for row in segments)


def test_unknown_situation_is_rejected_instead_of_guessed(client,chart_id):
    response=client.post('/v1/hook',json={
        'chart_id':chart_id,'concern':'love','topic':{'choice':'fortune'}})
    assert response.status_code==422


def test_hook_unknown_chart_id(client):
    r = client.post("/v1/hook", json={"chart_id": "nope", "concern": "love"})
    assert r.status_code == 404


def test_hook_response_carries_no_bank_internals(client, chart_id):
    """뱅크 표 이름·조건식이 응답에 새면 안 된다."""
    raw = client.post("/v1/hook",
                      json={"chart_id": chart_id, "concern": "love"}).text
    for leak in ("STAB", "IGNITE", "BLAME", "NAME2", "MYTH_TG", "IGKEY",
                 "priority", "condition"):
        assert leak not in raw, leak


def test_a_stale_situation_does_not_break_the_hook(client, chart_id):
    """
    ★ 손님이 돈에서 「사업·장사」 를 골라 두고, 고민을 사랑으로 바꿨습니다.

      고른 갈래는 돈 목록에서 온 것이라 사랑에는 없습니다. 그때 훅이
      422 로 넘어졌습니다 — 화면에는 「훅을 만들지 못했소」 만 뜨고,
      까닭은 손님이 본 적도 없는 갈래 목록이오. 리포트는 이미 같은
      자리에서 갈래를 내려놓고 있었습니다. 두 자리가 갈리면 한쪽만
      터집니다.

    ★ 2026-09-24 — 캐릭터가 고민을 갈아치우는 일은 없어졌습니다
      (`lens.concern_for`). 그래서 어긋남은 **고민을 바꿀 때** 납니다.
    """
    stale = client.post("/v1/hook", json={
        "chart_id": chart_id, "concern": "love", "lens_id": "jeokhyeol",
        "topic": {"choice": "biz"}})
    assert stale.status_code == 200, stale.text
    stages = [s["stage"] for s in stale.json()["segments"]]
    assert "topic" not in stages, "안 맞는 갈래를 그대로 폈소"
    # 맞는 갈래는 그대로 섭니다.
    ok = client.post("/v1/hook", json={
        "chart_id": chart_id, "concern": "love", "lens_id": "jeokhyeol",
        "topic": {"choice": "alone"}})
    assert ok.status_code == 200, ok.text
    assert "짝사랑·썸" in ok.json()["segments"][0]["html"]
    assert "사업·장사" not in str(stale.json()["segments"])


# ── /v1/report ─────────────────────────────────────────────
def _mark_paid(session_id, tier, lens_id="pungun"):
    """이 세션이 값을 치른 것으로 기록한다. pay/confirm 이 쓰는 그 모양."""
    oid = "test-order-%s-%s-%s" % (session_id, tier, lens_id)
    store.set_json("order:" + oid, {
        "session_id": session_id, "chart_id": "x", "lens_id": lens_id,
        "tier": tier, "concern": "love", "amount": 1, "status": "paid",
        "payment_key": "t"})
    store.set_json("orders:" + session_id, [oid])


def test_report_tier_gating(client, chart_id):
    """티어가 오르면 더 열린다 — **값을 치렀을 때** 얘기다."""
    _mark_paid("t-gate-paid", "all")
    free = client.post("/v1/report", json={
        "chart_id": chart_id, "lens_id": "pungun", "tier": "free",
        "concern": "love"}).json()
    all_ = client.post("/v1/report", json={
        "chart_id": chart_id, "lens_id": "pungun", "tier": "all",
        "session_id": "t-gate-paid", "concern": "love"}).json()
    assert free["locked"] and not all_["locked"]
    assert len(all_["cuts"]) > len(free["cuts"])


def test_report_without_paying_stays_free(client, chart_id):
    """
    ★ 여기가 비어 있었습니다.

      리포트 본체가 클라이언트가 보낸 tier 를 그대로 믿어서, 값을 한 푼도
      안 치른 요청에 tier="one" 을 실으면 19컷 8,339자가 그대로 나갔습니다.
      화면은 그 값을 localStorage 에서 읽어 보냅니다 — 브라우저에서 한
      글자만 고치면 스무 캐릭터가 전부 열렸습니다.
    """
    free = client.post("/v1/report", json={
        "chart_id": chart_id, "lens_id": "pungun", "tier": "free",
        "concern": "love"}).json()
    for tier in ("one", "all", "sub"):
        got = client.post("/v1/report", json={
            "chart_id": chart_id, "lens_id": "pungun", "tier": tier,
            "session_id": "t-never-paid", "concern": "love"}).json()
        # 거절이 아니라 **낮춰서** 냅니다. 무료 구간은 보여야 합니다.
        assert got["tier"] == "free", tier
        assert len(got["cuts"]) == len(free["cuts"]), tier
        assert got["locked"], tier
        for c in got["locked"]:
            assert not c.get("html"), (tier, c["id"])


def test_report_without_session_stays_free(client, chart_id):
    """열쇠를 아예 안 보내도 마찬가지."""
    got = client.post("/v1/report", json={
        "chart_id": chart_id, "lens_id": "pungun", "tier": "all",
        "concern": "love"}).json()
    assert got["tier"] == "free"


def test_one_tier_opens_only_the_lens_that_was_paid(client, chart_id):
    """
    「이 자리 하나」는 그 캐릭터 값입니다. 4,900원짜리를 치르고
    19,900원짜리를 열 수는 없습니다.
    """
    _mark_paid("t-one-lens", "one", lens_id="paeseon")
    mine = client.post("/v1/report", json={
        "chart_id": chart_id, "lens_id": "paeseon", "tier": "one",
        "session_id": "t-one-lens", "concern": "love"}).json()
    other = client.post("/v1/report", json={
        "chart_id": chart_id, "lens_id": "pungun", "tier": "one",
        "session_id": "t-one-lens", "concern": "love"}).json()
    assert mine["tier"] == "one"
    assert other["tier"] == "free"


def test_all_tier_opens_every_lens(client, chart_id):
    """'여덟 글자 전부' 는 캐릭터를 안 가립니다."""
    _mark_paid("t-all-any", "all", lens_id="paeseon")
    for lens in ("paeseon", "pungun", "nopa"):
        got = client.post("/v1/report", json={
            "chart_id": chart_id, "lens_id": lens, "tier": "all",
            "session_id": "t-all-any", "concern": "love"}).json()
        assert got["tier"] == "all", lens


def test_unpaid_order_does_not_open_anything(client, chart_id):
    """주문만 만들고 승인 안 한 건은 자격이 아니다."""
    oid = "test-order-pending"
    store.set_json("order:" + oid, {
        "session_id": "t-pending", "lens_id": "pungun", "tier": "all",
        "status": "pending"})
    store.set_json("orders:t-pending", [oid])
    got = client.post("/v1/report", json={
        "chart_id": chart_id, "lens_id": "pungun", "tier": "all",
        "session_id": "t-pending", "concern": "love"}).json()
    assert got["tier"] == "free"


def test_report_unknown_lens(client, chart_id):
    r = client.post("/v1/report", json={
        "chart_id": chart_id, "lens_id": "없는캐릭터", "tier": "free",
        "concern": "love"})
    assert r.status_code == 404


# ── /v1/relay ──────────────────────────────────────────────
def test_relay_recommends_and_blocks(client, chart_id):
    store.clear_all()
    cid = client.post("/v1/chart", json=BIRTH).json()["chart_id"]
    body = {"chart_id": cid, "session_id": "t-block", "read": ["pungun"]}

    first = client.post("/v1/relay", json=body).json()
    assert first["blocked"] is False
    assert 1 <= len(first["recommend"]) <= 3

    limit = first["breaks"]["per_session_relay"]
    for _ in range(limit):
        client.post("/v1/relay/consume", params={"session_id": "t-block"})

    after = client.post("/v1/relay", json=body).json()
    assert after["blocked"] is True
    assert after["recommend"] == []
    assert after["block_reason"]


def test_relay_response_carries_no_condition(client, chart_id):
    raw = client.post("/v1/relay", json={"chart_id": chart_id,
                                         "session_id": "t-leak"}).text
    assert '"condition"' not in raw
    assert '"op"' not in raw


# ── /v1/feedback · /v1/agreement ───────────────────────────
def test_feedback_records(client, chart_id):
    r = client.post("/v1/feedback", json={
        "statement_id": "stab:love:목", "chart_id": chart_id,
        "answer": 1, "stage": "0", "concern": "love"})
    assert r.status_code == 200 and r.json()["ok"] is True


def test_agreement_hidden_below_threshold(client, chart_id):
    r = client.get("/v1/agreement", params={"statement_id": "seed:none"}).json()
    assert r["shown"] is False
    assert "rate" not in r
    assert r["min_responses"] >= 100


def test_feedback_rejects_bad_answer(client, chart_id):
    r = client.post("/v1/feedback", json={
        "statement_id": "x", "chart_id": chart_id, "answer": 7})
    assert r.status_code == 422


# ── /v1/daily ──────────────────────────────────────────────
def test_daily(client, chart_id):
    r = client.get("/v1/daily", params={"chart_id": chart_id}).json()
    assert len(r["gz"]) == 2
    assert 12 <= r["score"] <= 96
    assert r["text"]


# ── 가드 미들웨어 ───────────────────────────────────────────
def test_guard_middleware_catches_a_leaking_route(client):
    """새 라우터가 enforce 를 빠뜨려도 미들웨어가 잡는다."""
    from fastapi import APIRouter

    r = APIRouter()

    @r.get("/_test/leak")
    def leak() -> dict:
        return {"text": "적중률 92% 입니다"}

    app.include_router(r)
    try:
        got = client.get("/_test/leak").json()
        assert "적중률 92%" not in got["text"]
    finally:
        app.router.routes = [
            x for x in app.router.routes
            if getattr(x, "path", None) != "/_test/leak"]


# ══════════════════════════════════════════════════════════
# 잠긴 컷의 첫 줄 — 맛보기가 본문이 되지 않는가
# ══════════════════════════════════════════════════════════
#
# ★ 여기가 무방비였습니다.
#   페이월이 자리표시 문자열(`가가가가 가가가가가 가가가`)을 그리다가
#   서버가 진짜 첫 줄을 내려보내게 바뀌었는데, **얼마나 주는지를
#   아무도 안 세고 있었습니다.** 맛보기는 값을 치를지 정하게 하는
#   것이지 값을 안 치르고도 되게 하는 것이 아닙니다.
def _locked(client, chart_id, lens_id="pungun"):
    r = client.post("/v1/report", json={
        "chart_id": chart_id, "lens_id": lens_id, "tier": "free",
        "concern": "love"}).json()
    assert r["locked"], "무료로 보면 잠긴 자리가 있어야 합니다"
    return r["locked"]


def test_locked_cut_never_carries_the_body(client, chart_id):
    """본문은 여전히 안 내려간다. 블러로 가린 게 아니라 서버가 안 준다."""
    for l in _locked(client, chart_id):
        assert "html" not in l, l


def test_teaser_is_real_text_from_the_cut(client, chart_id):
    """
    맛보기는 **그 컷에 진짜 있는 글**이어야 한다 — 지어낸 문장이면 안 된다.

    본문에 없는 말을 맛보기로 내면 그건 값을 치르기 전에 하는 약속인데,
    치른 뒤에 그 문장이 없습니다.

    ★ 앞머리가 아니어도 됩니다 (2026-09-05).

      관점 컷은 「여는 말 → 센 값 → 고민 → …」 차례로 섭니다. 앞의
      둘은 **무엇을 물었든 같습니다** — 사랑을 물어도 돈을 물어도
      「나는 십신을 세지 않소. 여덟 자에 물이 3.」 이었습니다.

      본문은 갈리는데(263 · 266 · 269자) 값을 치를지 정하는 자리에서만
      다 같아 보였습니다. 그래서 여는 말과 센 값을 건너뛰고 **고민
      부터** 자릅니다 (report._after_lead).

      지켜야 할 것은 «앞머리인가» 가 아니라 «본문에 진짜 있는가» 입니다.
    """
    from engine.features import Features
    from engine.report import _plain, build_report
    from routers.chart import load_features

    f = Features(**load_features(chart_id))
    full = build_report(f, chart_id, "pungun", "all", "love")
    body = {c["id"]: _plain(_bare(c["html"])) for c in full["cuts"]}

    seen = 0
    for l in _locked(client, chart_id):
        if not l.get("teaser"):
            continue
        seen += 1
        head = _plain(_bare(l["teaser"])).rstrip(" —")
        assert head in body[l["id"]], l["id"]
    assert seen, "맛보기가 한 줄도 안 나왔습니다"


def test_the_teaser_shows_what_the_customer_asked(client, chart_id):
    """
    ★ 값을 치를지 정하는 자리에서 **고른 것이 보여야** 합니다.

      전에는 관점 컷의 맛보기가 여는 말(화자가 제 보는 법을 말하는
      자리)만 보여, 여섯 칸에서 무엇을 고르든 한 글자도 안 달랐습니다.
      본문은 갈리는데 페이월에서만 「다 똑같아」로 보였습니다.
    """
    from engine.features import Features
    from engine.report import _plain, build_report
    from routers.chart import load_features

    f = Features(**load_features(chart_id))
    got = {}
    for concern in ("love", "money", "health", "work"):
        rep = build_report(f, chart_id, "baegun", "free", concern)
        for l in rep.get("locked") or []:
            # ★ 첫 고민 컷은 이제 **무료로 열립니다** (2026-09-17).
            #   그래서 잠긴 쪽에 남는 것은 둘째 고민 컷(_ask2)입니다.
            #   보는 것은 그대로요 — 페이월 맛보기가 고른 칸마다 갈리는가.
            if l["id"].rsplit("_", 1)[-1].startswith("ask") and l.get("teaser"):
                got[concern] = _plain(_bare(l["teaser"]))
    assert len(got) == 4, got
    assert len(set(got.values())) == 4, (
        "여섯 칸에서 골랐는데 맛보기가 %d가지뿐이오" % len(set(got.values())))


def test_teaser_never_gives_away_the_cut(client, chart_id):
    """
    맛보기가 본문의 40%를 넘지 않는다.

    ★ 짧은 컷이 위험합니다. 100자짜리 컷에 44자를 주면 그건 맛보기가
      아니라 본문의 절반입니다. 한도가 두 개인 이유입니다 —
      글자 수(TEASER_MAX)와 **비율**(TEASER_SHARE).
    """
    from engine.report import TEASER_MAX, TEASER_SHARE, _plain

    for l in _locked(client, chart_id):
        if not l.get("teaser"):
            continue
        # ★ 길이는 **풀이를 뺀** 글로 잽니다. 풀이는 그 컷의 내용이
        #   아니라 어려운 말을 도운 것이라, 넘겨준 분량에 안 셉니다.
        bare = _plain(_bare(l["teaser"]))
        assert l["chars"] > 0, l
        assert len(bare) <= TEASER_MAX + 8, (bare, l)
        assert len(bare) <= l["chars"] * TEASER_SHARE + 8, (bare, l)


def test_teaser_does_not_break_mid_particle(client, chart_id):
    """
    조사에서 끊긴 채로 내보내지 않는다.

    "그대의 대운이" 에서 끊기면 문장이 잘린 게 아니라 망가진 것처럼
    보입니다. 맛보기가 성의 없어 보이면 값을 치를 마음이 사라집니다.
    """
    from engine.report import _BAD_TAIL

    for l in _locked(client, chart_id):
        t = (l.get("teaser") or "").rstrip(" —")
        if not t or t[-1] in ".!?…":
            continue
        assert t[-1] not in _BAD_TAIL, l["teaser"]


def test_locked_cut_names_the_tier_in_the_words_the_shop_uses(client, chart_id):
    """
    ★ 이름이 두 벌이면 어긋납니다.

      `all` 을 "여덟 글자 전부" 에서 "스무 사람 전부" 로 고쳤을 때
      목패는 따라왔는데 페이월은 옛 이름을 계속 불렀습니다. 같은 상품을
      두 화면이 다른 이름으로 부르고 있었던 것입니다.
      이제 이름은 payments.TIER_NAME 한 곳에 있고 서버가 실어 보냅니다.
    """
    import payments

    for l in _locked(client, chart_id):
        assert l["need_tier_name"] == payments.TIER_NAME[l["need_tier"]], l


# ══════════════════════════════════════════════════════════
# /v1/review — 받는 척만 하고 버리던 자리
# ══════════════════════════════════════════════════════════
@pytest.fixture
def review_log(tmp_path, monkeypatch):
    import repo
    p = tmp_path / "reviews.jsonl"
    monkeypatch.setattr(repo, "REVIEW_PATH", p)
    return p


def test_review_is_actually_stored(client, review_log):
    r = client.post("/v1/review", json={
        "lens_id": "pungun", "rating": 4, "body": "재미있게 읽었소."})
    assert r.status_code == 200, r.text
    assert r.json()["ok"] is True
    assert review_log.exists(), "후기가 저장되지 않았습니다"
    assert "재미있게" in review_log.read_text(encoding="utf-8")


def test_review_needs_a_star_or_a_word(client, review_log):
    r = client.post("/v1/review", json={"lens_id": "pungun", "body": "   "})
    assert r.status_code == 422


def test_review_rejects_an_unknown_lens(client, review_log):
    r = client.post("/v1/review", json={"lens_id": "없는사람", "rating": 5})
    assert r.status_code == 404


def test_review_is_verified_only_when_the_order_was_paid(client, review_log):
    """
    '결제 확인됨' 은 **치른 주문**이 정한다. 화면이 하는 말이 아니다.
    (표시광고법 · docs/11)
    """
    unpaid = client.post("/v1/review", json={
        "lens_id": "pungun", "rating": 5, "session_id": "rv-unpaid",
        "body": "좋소"}).json()
    assert unpaid["verified"] is False

    _mark_paid("rv-paid", "one", "pungun")
    paid = client.post("/v1/review", json={
        "lens_id": "pungun", "rating": 5, "session_id": "rv-paid",
        "body": "좋소"}).json()
    assert paid["verified"] is True


def test_review_scrubs_contact_details(client, review_log):
    """
    ★ 자유 입력이라 손님이 무심코 적습니다. 보관할 이유가 없습니다.
    """
    client.post("/v1/review", json={
        "lens_id": "pungun", "rating": 5,
        "body": "연락 주시오 010-1234-5678 me@example.com"})
    saved = review_log.read_text(encoding="utf-8")
    assert "1234-5678" not in saved
    assert "example.com" not in saved
    assert "[번호]" in saved and "[메일]" in saved


def test_review_that_trips_the_guard_is_kept_but_hidden(client, review_log):
    """
    지우지는 않습니다 — 손님이 실제로 한 말이라 우리 쪽에서는 읽어야
    합니다. 다만 화면에는 안 나갑니다. 그 사실을 손님에게도 말합니다.
    """
    r = client.post("/v1/review", json={
        "lens_id": "pungun", "rating": 1,
        "body": "적중률 99% 라더니 아니었소"}).json()
    assert r["ok"] is True
    assert r["visible"] is False
    assert r["say"]
    assert "적중률" in review_log.read_text(encoding="utf-8")


def test_review_stats_count_what_was_left(client, review_log):
    import repo

    for n in (5, 3):
        client.post("/v1/review", json={"lens_id": "yeondam", "rating": n})
    st = repo.review_stats("yeondam")
    assert st["count"] == 2
    assert st["average"] == 4.0


# ══════════════════════════════════════════════════════════
# /v1/daily — 부정만 하고 정의를 안 주던 수
# ══════════════════════════════════════════════════════════
def test_daily_score_shows_its_arithmetic(client, chart_id):
    """
    ★ 화면이 "적중률이 아니라 배치 점수요" 라고만 적고 있었습니다.
      아닌 것만 말하고 무엇인지는 안 말하면, 손님에게 76은 아무 뜻도
      없는 수입니다. 여기는 근거 대는 집이니 셈법을 펴 보입니다.

      **더한 것이 그대로 점수여야 합니다.** 안 그러면 펴 보인 셈법이
      거짓말이 됩니다.
    """
    r = client.get("/v1/daily", params={"chart_id": chart_id}).json()
    assert r["score_says"]
    assert r["score_why"], "셈법이 비어 있습니다"
    assert sum(w["v"] for w in r["score_why"]) == r["score"]
    for w in r["score_why"]:
        assert w["k"] and w["t"], w
        # 근거 줄에 연산자·문턱값을 쓰지 않습니다 (CLAUDE.md)
        assert "<=" not in w["t"] and "≤" not in w["t"], w


# ══════════════════════════════════════════════════════════
# 훅이 응답에 따라 방향을 트는가
# ══════════════════════════════════════════════════════════
#
# ★ 여기가 비어 있었습니다.
#   손님의 응답이 즉답 한 줄만 바꾸고, 다음 단의 본문은 응답과 무관하게
#   똑같이 나왔습니다. 세 번 "아니오" 를 눌러도 도령이 한 번도 방향을
#   안 틀었습니다 — 그 순간 손님은 이게 녹음이라는 걸 압니다.
def _hook(client, chart_id, misses=0):
    r = client.post("/v1/hook", json={
        "chart_id": chart_id, "concern": "love", "axis4": "INFP",
        "misses": misses})
    assert r.status_code == 200, r.text
    return {s["stage"]: s for s in r.json()["segments"]}


def test_hook_turns_the_axis_after_two_misses(client, chart_id):
    from engine import bank

    before = _hook(client, chart_id, 0)["2"]
    after = _hook(client, chart_id, bank.TURN_AT)["2"]

    assert before["html"] != after["html"], "방향을 안 틀었습니다"
    assert after['statement_id'] != before['statement_id']
    assert '앞선 결론을 보류' in after['html']
    assert before['source']==after['source']==''
    assert all('first-reading-teaser' in row['html'] for row in _hook(client,chart_id,bank.TURN_AT).values())


def test_one_rejected_example_changes_the_following_action(client, chart_id):
    from engine import bank

    plain = _hook(client, chart_id, 0)["2"]
    one = _hook(client, chart_id, bank.TURN_AT - 1)["2"]
    assert one["html"] != plain["html"]
    assert "앞선 결론을 보류" in one["html"]
    assert one["source"] == plain["source"], "Feedback must not rewrite birth facts"


def test_turned_hook_does_not_poison_the_cache(client, chart_id):
    """
    ★ 캐시 열쇠에 misses 가 없으면 방향을 튼 훅이 안 튼 훅을 덮어씁니다.
      다음 손님이 **남의 응답으로 고쳐진 훅**을 받습니다.
    """
    from engine import bank

    _hook(client, chart_id, bank.TURN_AT)
    assert "@turn" not in _hook(client, chart_id, 0)["2"]["statement_id"]


# ══════════════════════════════════════════════════════════
# 「글쎄올시다」 — 이분법이 공감률을 오염시키던 자리
# ══════════════════════════════════════════════════════════
def test_neutral_answer_is_counted_as_exposure_not_agreement(client, chart_id,
                                                             tmp_path,
                                                             monkeypatch):
    """
    답을 미룬 사람은 **노출로만** 셉니다.

    ★ 그렇소·아니오 둘뿐이라 애매한 사람이 거짓 '그렇소' 를 눌렀습니다.
      그 표가 공감률의 분자로 들어갑니다. 미룬 것은 분모에서도 뺍니다.
    """
    import repo

    monkeypatch.setattr(repo, "LOG_PATH", tmp_path / "log.jsonl")
    sid = "stab:love:목"

    client.post("/v1/feedback", json={
        "statement_id": sid, "chart_id": chart_id, "answer": 1})
    client.post("/v1/feedback", json={          # 글쎄올시다 — answer 없음
        "statement_id": sid, "chart_id": chart_id})

    hit, total, shown = repo._counts(sid)
    assert shown == 2, "노출은 둘 다 세야 합니다"
    assert total == 1, "미룬 답이 공감률 분모에 들어갔습니다"
    assert hit == 1


def test_agreement_reports_exposure_even_below_the_threshold(client, chart_id,
                                                             tmp_path,
                                                             monkeypatch):
    """
    ★ 공감률이 비어 있는 동안 그 자리가 **그냥 비어** 있었습니다.
      사회적 증거가 0인 채로 결제 갈림길까지 갑니다. 숫자를 지어내지
      않고 낼 수 있는 것이 노출 수입니다 — 정확도 주장이 아닙니다.
    """
    import repo

    monkeypatch.setattr(repo, "LOG_PATH", tmp_path / "log.jsonl")
    sid = "seen:only"
    for _ in range(3):
        client.post("/v1/feedback", json={
            "statement_id": sid, "chart_id": chart_id, "answer": 1})

    r = client.get("/v1/agreement", params={"statement_id": sid}).json()
    assert r["shown"] is False, "100건 전에는 공감률을 주지 않습니다"
    assert "rate" not in r
    assert r["seen"] == 3


# ══════════════════════════════════════════════════════════
# 값을 치르고도 조용히 잃던 자리들
# ══════════════════════════════════════════════════════════
def _bare(text: str) -> str:
    """
    풀이 괄호를 걷어낸 글.

    ★ 어려운 말 풀이 층(engine/terms.py)이 붙으면서 「십신으로」가
      「십신(여덟 글자 사이의…)으로」가 됩니다. 글자를 그대로 견주는
      검사는 그때 깨집니다 — 검사가 보려는 성질은 풀이가 아니라
      그 아래 문장이므로, 걷어내고 봅니다.
    """
    import re as _re
    return _re.sub(r'<i class="gl">\([^)]*\)</i>', "", text)


def _cut_ids(client, chart_id, lens_id, tier, axis4=None, session=None):
    body = {"chart_id": chart_id, "lens_id": lens_id, "tier": tier,
            "concern": "love"}
    if axis4:
        body["axis4"] = axis4
    if session:
        body["session_id"] = session
    r = client.post("/v1/report", json=body)
    assert r.status_code == 200, r.text
    return {c["id"] for c in r.json()["cuts"]}, r.json()


def test_the_axis_slot_is_never_empty(client, chart_id):
    """
    ★ 넉 자 컷이 넉 자를 안 적은 사람에게는 **아예 안 생겼습니다.**
      재보니 45.1%입니다. 그것도 15,900원 이상에서만 열리는 자리라,
      **값을 치른 사람이 잃고** 있었습니다.

    ★ 그때 메운 방식이 이번에 또 걸렸습니다 (2026-09-04).

      넉 자 컷과 **한 자리를 다투게** 해 두었더니, 이번에는 반대로
      넉 자를 적은 사람에게서 **고민 컷이 사라졌습니다.** 재 보니
      유료 본문 스물두 컷 중 고민으로 갈리는 컷이 하나였고, 「일」을
      고르든 「사랑」을 고르든 글이 99.2% 같았습니다. 손님이
      짚었습니다 — "잡아 줄 틀이 없다, 다 똑같아."

      둘은 다른 것을 봅니다. 자리를 나눴습니다 —
        axis     그대가 적은 넉 자와 여덟 글자가 어긋난 데
        concern  그대가 물으러 온 자리와 글자가 센 자리
    """
    _mark_paid("t-axis", "all")
    with_a4, rep_a = _cut_ids(client, chart_id, "pungun", "all", "INFP", "t-axis")
    without, rep = _cut_ids(client, chart_id, "pungun", "all", None, "t-axis")

    assert "axis" in with_a4, "넉 자를 적었는데 대조 컷이 없습니다"
    # ★ 고민 컷은 **둘 다** 있어야 합니다. 어느 쪽도 빈 자리가 없습니다.
    assert "spine_depth" in without, "넉 자가 없다고 그 자리가 통째로 비었습니다"
    assert "spine_depth" in with_a4, "넉 자를 적었다고 고민이 사라졌습니다"

    cut = next(c for c in rep["cuts"] if c["id"] == "spine_depth")
    from engine.rule_reading import VERSION as RULE_VERSION
    assert cut["statement_id"].startswith(RULE_VERSION+":"), cut["statement_id"]
    assert cut["source"], "고민 컷에도 근거가 붙어야 합니다"


def test_the_concern_actually_changes_the_report(client, chart_id):
    """
    ★ 손님이 짚은 것 (2026-09-04)

      "지금 일이든 사랑 선택하든 뭐 잡아 줄 틀이 없다, 다 똑같아.
       이게 맞아?"

      맞지 않았습니다. 화면은 a5 에서 「고른 하나가 뒤의 5마디를 다
      바꾸오」 「고르신 것이 여덟 글자의 어느 자리를 볼지 정하오」 라
      적어 두었는데, 실물은 —

        훅 5단     다섯 단 중 **둘**만 갈림
        유료 본문  스물두 컷 중 **하나**만 갈림 (99.2% 같은 글)

      이 검사가 그 약속을 지킵니다. 고른 것이 글을 안 바꾸면 그건
      고르게 한 것이 아니라 고르는 시늉을 시킨 것입니다.
    """
    _mark_paid("t-con", "all")
    seen = {}
    for c in ("work", "love", "money"):
        body = {"chart_id": chart_id, "lens_id": "pungun",
                "tier": "all", "concern": c, "session_id": "t-con"}
        r = client.post("/v1/report", json=body)
        assert r.status_code == 200, r.text
        cuts = {x["id"]: x["html"] for x in r.json()["cuts"]}
        assert "spine_depth" in cuts, "고민 컷이 없소"
        seen[c] = cuts["spine_depth"]
    assert len(set(seen.values())) == 3, "고민을 셋 다르게 골랐는데 같은 글이오"


def test_the_free_character_never_sells(client, chart_id):
    """
    ★ 청동자는 **브레이크**입니다 — 무거운 리포트 뒤에 강제로 붙는
      안전망이고(relay.FALLBACK_LENS · forced), 값이 붙어 있지 않습니다.
      그런데 그 자리에 잠긴 컷 여섯이 서 있었고 「이 자리 하나」 목패는
      값이 없어 안 떠서, **살 수 있는 것이 달삯뿐**이었습니다.
      방금 무거운 것을 읽고 온 사람에게 그 자리에서 파는 셈이었습니다.
    """
    _, rep = _cut_ids(client, chart_id, "dongja", "free")
    assert rep["sells"] is False
    assert rep["locked"] == [], "안 파는 자리에서 잠긴 것을 내보이고 있습니다"

    _, paid = _cut_ids(client, chart_id, "pungun", "free")
    assert paid["sells"] is True
    assert paid["locked"], "파는 자리에서는 무엇이 잠겼는지 말해야 합니다"


def test_the_monthly_tier_is_breadth_not_depth(client, chart_id):
    """
    ★ sub 이 all 과 **글자 그대로 같은 목록**이었습니다. 9,900원/월이
      24,900원을 덮었고 「이 자리 하나」까지 덮었습니다.
      이제 sub 은 넓이만 팝니다 — 깊이는 값 사다리와 all 의 몫입니다.
    """
    _mark_paid("t-breadth", "sub", "pungun")
    ids, rep = _cut_ids(client, chart_id, "pungun", "sub", "INFP", "t-breadth")
    assert rep["tier"] == "sub"
    assert "daeun_now" in ids and "yongsin" in ids, "기본 층은 열려야 합니다"
    assert "daeun_map" not in ids, "달삯이 대운 맵을 열고 있습니다"
    assert "axis" not in ids, "달삯이 성향 대조를 열고 있습니다"


def test_the_monthly_tier_does_not_buy_the_price_ladder(client, chart_id):
    """
    ★ one 과 sub 이 같은 등급(1)이 되면서 생긴 구멍입니다.
      달삯만 낸 사람이 tier="one" 을 실어 보내면 등급 비교를 그냥
      통과합니다. 화면의 tier 는 localStorage 에서 오는 값입니다.
    """
    _mark_paid("t-ladder", "sub", "pungun")
    ids, rep = _cut_ids(client, chart_id, "pungun", "one", "INFP", "t-ladder")
    assert rep["tier"] == "sub", "달삯이 「이 자리 하나」로 올라섰습니다"
    assert "daeun_map" not in ids and "axis" not in ids


def test_the_extra_input_is_asked_for_not_silently_dropped(client, chart_id):
    """
    ★ 서버가 `needs_input` 으로 무엇이 필요한지 말하는데 **화면이 그걸
      한 번도 안 읽었습니다.** 그래서 그 컷이 조용히 사라졌습니다 —
      51.3%가 그렇습니다.

      여기서는 서버 쪽 계약만 지킵니다: 요구가 있으면 이름을 대고,
      채워 주면 컷이 실제로 늘어난다.
    """
    from pathlib import Path
    web = Path(__file__).resolve().parents[1] / "apps" / "web"
    page = (web / "app" / "report" / "[id]" / "page.tsx").read_text("utf-8")
    assert "<ExtraAsk" in page, "화면이 추가 입력을 묻지 않습니다"
    assert (web / "components" / "ExtraAsk.tsx").exists()

    r = client.post("/v1/report", json={
        "chart_id": chart_id, "lens_id": "jeokhyeol", "tier": "free",
        "concern": "love"}).json()
    if not r["needs_input"]:
        return                      # 이 캐릭터가 안 물으면 여기서 끝
    before = len(r["cuts"]) + len(r["locked"])
    filled = client.post("/v1/report", json={
        "chart_id": chart_id, "lens_id": "jeokhyeol", "tier": "free",
        "concern": "love", "extras": {"blood": {"type": "A"}}}).json()
    assert len(filled["cuts"]) + len(filled["locked"]) > before, "채워 줬는데 컷이 안 늘었습니다"
    # ★ 답한 값이 **문을 여는 열쇠가 되면** 안 됩니다 — 적어 보냈다고
    #   값 치른 자리가 열리면 그건 값이 아니오.
    #   다만 **제가 적어 보낸 그 컷 하나**는 보여야 합니다. 묻고 나서
    #   답을 값 뒤에 두면 그건 받아 내는 것이오 (report._all_cuts 의
    #   `answered`). 무료로 서는지 아닌지는 그 컷이 제 손으로 적어 둔
    #   `min_level` 이 정하고(혈액형 0 · 상대 사주 1), 짧은 무료 구간이
    #   그걸 덮어쓰지 않습니다.
    opened = {c["id"] for c in filled["cuts"]} - {c["id"] for c in r["cuts"]}
    assert opened <= {"blood"}, opened
    assert all("html" not in c for c in filled["locked"])
    assert filled["needs_input"] is None


# ══════════════════════════════════════════════════════════
# 거절할 때 — 우리 말로, 받은 것을 되돌려 주지 않고
# ══════════════════════════════════════════════════════════
def test_a_bad_request_never_echoes_the_birth_data(client):
    """
    ★ 오류 응답에 생년월일이 통째로 실려 나가고 있었습니다.

        {"input":{"year":1997,"month":3,"day":22,"hour":14,
                  "minute":10,"birth_city":"서울"}}

      필드 하나만 빠뜨려도 pydantic 이 받은 본문을 그대로 되돌려 줍니다.
      생년월일시와 고을은 준식별자입니다 — 계측에 안 싣기로 해 놓고
      오류 응답으로 내보내고 있었습니다.

      더 나쁜 자리: /v1/report 는 extras 로 **상대 사주**(제3자의
      생년월일)를 받습니다. 본인 동의도 없는 남의 생년월일이 에코됐습니다.
    """
    r = client.post("/v1/chart", json={
        "year": 1997, "month": 3, "day": 22, "hour": 14, "minute": 10,
        "hour_known": True, "birth_city": "서울"})          # sex 없음
    assert r.status_code == 422
    body = r.text
    for leak in ("1997", "서울", "input"):
        assert leak not in body, ("오류 응답에 %r 이(가) 샜습니다" % leak)
    assert "성별" in body, "무엇이 빠졌는지는 말해야 합니다"


def test_the_third_party_birthday_never_echoes_either(client, chart_id):
    """상대 사주는 본인 동의가 없는 제3자의 생년월일입니다."""
    r = client.post("/v1/report", json={
        "chart_id": chart_id, "lens_id": "yeondam", "tier": "free",
        "concern": "love",
        "extras": {"partner": {"year": 1988, "month": 7, "day": 3}}})
    assert "1988" not in r.text, "상대 생년월일이 응답에 샜습니다"


def test_the_server_refuses_in_the_house_voice(client):
    """
    ★ "Method Not Allowed" · "Not Found" 는 파이썬이 하는 말이지
      이 집이 하는 말이 아닙니다. (CLAUDE.md — 서버가 파이썬 원문으로
      대답하지 말 것)
    """
    assert client.get("/v1/pay/tiers").json()["detail"].endswith("다시 시도해 주세요.")
    assert client.get("/v1/그런것없소").json()["detail"] == "요청한 내용을 찾지 못했어요. 주소를 확인해 주세요."


def test_the_webhook_address_can_be_checked_in_a_browser(client):
    """
    ★ 토스에 주소를 넣기 전에 사람이 브라우저로 열어 봅니다. 그런데
      POST 만 열려 있어 「Method Not Allowed」 만 떴습니다 — 맞게 넣은
      건지 알 수가 없었습니다. 여기서 상태는 바꾸지 않습니다.
    """
    r = client.get("/v1/pay/webhook")
    assert r.status_code == 200
    assert r.json()["accepts"] == "POST"
    assert r.json()["say"]
