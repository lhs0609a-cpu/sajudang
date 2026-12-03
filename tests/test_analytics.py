"""
계측 — 개인정보가 안 새는가, 퍼널이 맞게 세는가.

여기가 무너지면 두 가지 중 하나가 일어납니다.
  · 개인정보가 이벤트에 실려 쌓입니다 (돌이킬 수 없습니다)
  · 숫자가 틀린 채로 초반을 고칩니다 (헛수고입니다)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "services" / "api"))


@pytest.fixture()
def an(tmp_path, monkeypatch):
    """DB 없이 JSONL 경로로 돌린다."""
    import analytics
    monkeypatch.setattr(analytics, "EVENT_LOG_PATH", tmp_path / "events.jsonl")
    import db
    monkeypatch.setattr(db, "HAS_DB", False)
    return analytics


# ══════════════════════════════════════════════════════════
# ★ 개인정보 — 서버가 막는가
# ══════════════════════════════════════════════════════════
def test_unknown_event_name_is_dropped(an):
    assert an.record([{"name": "birth_leak", "screen": "a1", "sid": "s" * 20}]) == 0


def test_unknown_screen_is_dropped(an):
    """화면 이름 자리에 개인정보가 실려 와도 통과하지 못한다."""
    assert an.record([
        {"name": "screen", "screen": "이현석 1993-05-15", "sid": "s" * 20},
    ]) == 0


def test_bad_session_key_is_dropped(an):
    for sid in ["", "짧", "../../etc/passwd", "a" * 200,
            "1993-05-15",          # ★ 생년월일이 열쇠로 통과하면 안 된다
            "abcdefgh"]:           # 8자는 너무 짧다
        assert an.record([{"name": "screen", "screen": "a1", "sid": sid}]) == 0


def test_extra_fields_are_never_stored(an):
    """모르는 열쇠는 통째로 버린다 — 문자열 자리를 열어 두면 언젠가 샌다."""
    an.record([{
        "name": "screen", "screen": "a1", "sid": "sess1234567890ab",
        "name_text": "이현석", "birth": "1993-05-15", "chart_id": "abc",
        "ip": "1.2.3.4", "email": "a@b.c",
    }])
    raw = an.EVENT_LOG_PATH.read_text(encoding="utf-8")
    for leaked in ["이현석", "1993-05-15", "abc", "1.2.3.4", "a@b.c"]:
        assert leaked not in raw, leaked
    row = json.loads(raw.strip())
    assert set(row) <= {"name", "screen", "sid", "at", "stage", "ms", "n", "yes"}


def test_number_fields_must_be_numbers(an):
    an.record([{"name": "hook_answer", "screen": "a7", "sid": "sess1234567890ab",
                "stage": "이현석", "yes": 1}])
    row = json.loads(an.EVENT_LOG_PATH.read_text(encoding="utf-8").strip())
    assert "stage" not in row          # 숫자가 아니면 버린다
    assert row["yes"] == 1


def test_event_model_has_no_identifying_columns():
    """
    없는 컬럼이 곧 약속입니다. chart_id 도 없어야 합니다 —
    생년월일시 해시라서 같은 생일이면 같은 값이 나옵니다.
    """
    import models
    cols = {c.name for c in models.Event.__table__.columns}
    for banned in ["chart_id", "user_id", "ip", "email", "birth",
                   "birth_year", "city", "name_text", "phone"]:
        assert banned not in cols, banned


def test_batch_is_capped(an):
    many = [{"name": "screen", "screen": "a1", "sid": "sess1234567890ab"}] * 500
    assert an.record(many) == an.MAX_BATCH


def test_recording_never_raises(an, monkeypatch, tmp_path):
    """
    계측이 서비스를 멈추게 해서는 안 된다.

    ★ '없는 경로' 로는 이걸 시험할 수 없습니다.
      전에는 `/뚫린/경로/없음/x.jsonl` 을 썼는데, 윈도우에서는 그게
      `D:\\뚫린\\경로\\없음\\` 으로 **만들어집니다.** 그래서 이 테스트가
      리눅스에서만 통과하고 개발 기계에서는 늘 실패했습니다.

      쓸 수 없는 자리를 확실히 만들려면 **부모가 파일**이어야 합니다.
      그러면 mkdir 이 두 OS 모두에서 실패합니다.
    """
    blocker = tmp_path / "이건파일이오"
    blocker.write_text("x", encoding="utf-8")
    monkeypatch.setattr(an, "EVENT_LOG_PATH", blocker / "x.jsonl")
    assert an.record([{"name": "screen", "screen": "a1", "sid": "sess1234567890ab"}]) == 0


# ══════════════════════════════════════════════════════════
# 퍼널 — 맞게 세는가
# ══════════════════════════════════════════════════════════
def _walk(an, sid, upto):
    order = [sc for sc, _ in an.FUNNEL]
    an.record([{"name": "flow_started", "screen": "a1", "sid": sid, "n": 3}])
    for sc in order[1:upto]:
        name = "payment_approved" if sc == "d3" else "chart_completed" if sc == "a6" else "screen"
        an.record([{"name": name, "screen": sc, "sid": sid}], server=sc == "d3")


def test_funnel_counts_people_not_visits(an):
    """새로고침 100번이 숫자를 부풀리면 안 된다."""
    an.record([{"name": "flow_started", "screen": "a1", "sid": "sess0000000000a1", "n": 3}])
    for _ in range(100):
        an.record([{"name": "screen", "screen": "a1", "sid": "sess0000000000a1"}])
    f = an.funnel()
    assert f["steps"][0]["sessions"] == 1


def test_funnel_drop_off(an):
    _walk(an, "sess0000000000a1", 11)      # 끝까지
    _walk(an, "sess0000000000a2", 3)       # a3 에서 멈춤
    _walk(an, "sess0000000000a3", 3)
    f = an.funnel()
    step = {s["screen"]: s for s in f["steps"]}
    assert step["a1"]["sessions"] == 3
    assert step["a3"]["sessions"] == 3
    assert step["a4"]["sessions"] == 1
    assert step["a4"]["lost"] == 2
    assert step["a4"]["from_prev"] == pytest.approx(33.3, abs=0.1)
    assert step["a1"]["from_top"] == 100.0


def test_funnel_is_empty_without_data(an):
    f = an.funnel()
    assert f["sessions"] == 0
    assert all(s["sessions"] == 0 for s in f["steps"])


def test_flow_versions_and_optional_question_diagnostics_are_separate(an):
    sid = "newflowbrowser00001"
    old = "oldflowbrowser00001"
    an.record([
        {"name":"flow_started", "screen":"a1", "sid":sid, "n":3},
        {"name":"flow_started", "screen":"a1", "sid":old, "n":2},
        {"name":"situation_answer", "screen":"a5b", "sid":sid, "stage":1},
        {"name":"situation_answer", "screen":"a5b", "sid":sid, "stage":1},
        {"name":"situation_skip", "screen":"a5b", "sid":old},
    ])
    current = an.funnel()
    assert current["version"] == 3
    assert current["sessions"] == an.funnel(version=2)["sessions"] == 1
    assert current["journey_events"] == [{"name":"situation_answer", "stage":1, "n":None, "browsers":1, "mature_browsers":0}]
    assert an._clean({"name":"situation_answer", "screen":"a5b", "sid":sid, "stage":6}) is None
    assert an._clean({"name":"situation_skip", "screen":"d1", "sid":sid}) is None


def test_browser_cannot_forge_server_approval(an):
    assert an.record([{"name":"payment_approved","screen":"d3","sid":"s"*20}]) == 0
    assert an.record([{"name":"payment_approved","screen":"d3","sid":"s"*20}],server=True) == 1


def test_direct_or_out_of_order_visits_do_not_complete_funnel(an):
    sid="s"*20
    an.record([{"name":"flow_started","screen":"a1","sid":sid,"n":3},
               {"name":"screen","screen":"d1","sid":sid},
               {"name":"screen","screen":"a3","sid":sid},
               {"name":"screen","screen":"a5","sid":sid}])
    f=an.funnel()
    stages={x["screen"]:x for x in f["steps"]}
    assert stages["a5"]["sessions"] == 1
    assert stages["a3"]["sessions"] == stages["d1"]["sessions"] == 0
    assert f["screen_totals"]["d1"] == 1


def test_completion_screen_is_not_a_paid_conversion(an):
    sid="s"*20
    _walk(an,sid,len(an.FUNNEL)-1)
    an.record([{"name":"screen","screen":"d3","sid":sid}])
    assert an.funnel()["steps"][-1]["sessions"] == 0
    an.record([{"name":"payment_approved","screen":"d3","sid":sid}],server=True)
    assert an.funnel()["steps"][-1]["sessions"] == 1


def test_repeat_hook_answers_cannot_inflate_rates(an):
    sid="s"*20
    an.record([{"name":"flow_started","screen":"a1","sid":sid,"n":3}])
    for _ in range(5):
        an.record([{"name":"hook_shown","screen":"a7","sid":sid,"stage":0},
                   {"name":"hook_answer","screen":"a7","sid":sid,"stage":0,"yes":1}])
    assert an.funnel()["hook"][0]["answered"] == 1


def test_payment_after_seven_days_is_outside_conversion_window(an):
    from datetime import datetime,timezone,timedelta
    sid="s"*20
    _walk(an,sid,len(an.FUNNEL)-1)
    rows=[json.loads(x) for x in an.EVENT_LOG_PATH.read_text(encoding="utf-8").splitlines()]
    for row in rows:
        row["at"]=(datetime.now(timezone.utc)-timedelta(days=8)).isoformat()
    an.EVENT_LOG_PATH.write_text("\n".join(json.dumps(r) for r in rows)+"\n",encoding="utf-8")
    an.record([{"name":"payment_approved","screen":"d3","sid":sid}],server=True)
    assert an.funnel()["steps"][-1]["sessions"] == 0


def test_old_visitor_does_not_become_a_new_cohort_after_thirty_days(an):
    from datetime import datetime,timezone,timedelta
    old={"name":"flow_started","screen":"a1","sid":"s"*20,"n":3,
         "at":(datetime.now(timezone.utc)-timedelta(days=31)).isoformat()}
    an.EVENT_LOG_PATH.write_text(json.dumps(old)+"\n",encoding="utf-8")
    _walk(an,"s"*20,len(an.FUNNEL))
    assert an.funnel()["sessions"] == 0


def test_hook_stage_rates(an):
    for suffix in ("a1", "a2", "a3"):
        an.record([{"name": "flow_started", "screen": "a1", "sid": "sess0000000000"+suffix, "n": 3}])
    an.record([
        {"name": "hook_shown", "screen": "a7", "sid": "sess0000000000a1", "stage": 0},
        {"name": "hook_answer", "screen": "a7", "sid": "sess0000000000a1", "stage": 0, "yes": 1},
        {"name": "hook_shown", "screen": "a7", "sid": "sess0000000000a2", "stage": 0},
        {"name": "hook_answer", "screen": "a7", "sid": "sess0000000000a2", "stage": 0, "yes": 0},
        {"name": "hook_shown", "screen": "a7", "sid": "sess0000000000a3", "stage": 0},
    ])
    h = {x["stage"]: x for x in an.funnel()["hook"]}
    assert h[0]["shown"] == 3
    assert h[0]["answered"] == 2
    assert h[0]["answer_rate"] == pytest.approx(66.7, abs=0.1)
    assert h[0]["yes_rate"] == 50.0


def test_funnel_order_matches_the_real_flow():
    """차례가 실제 화면 순서와 어긋나면 '어디서 새는지' 가 거짓이 된다."""
    import analytics
    assert [s for s, _ in analytics.FUNNEL] == [
        "a1", "a5", "a3", "a4", "a6", "a7", "d0", "d1", "d3"]
    assert set(s for s, _ in analytics.FUNNEL) <= analytics.SCREENS


# ══════════════════════════════════════════════════════════
# API
# ══════════════════════════════════════════════════════════
@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("EVENT_LOG_PATH", str(tmp_path / "e.jsonl"))
    monkeypatch.setenv("FUNNEL_KEY", "k" * 24)
    # routers 패키지가 events 를 속성으로 붙들고 있어 패키지째 비웁니다.
    #
    # ★ keyguard 도 같이 비웁니다. 문지기가 한 자리로 모이면서 열쇠를
    #   그 모듈이 읽습니다 — 안 비우면 처음 불러올 때 읽은 값이 남아
    #   여기서 setenv 한 열쇠가 안 먹습니다. 혼자 돌리면 통과하고
    #   전량에서만 터져서 찾기가 고약합니다.
    for m in [k for k in list(sys.modules)
              if k in ("analytics", "main", "keyguard")
              or k.startswith("routers")]:
        sys.modules.pop(m, None)
    from fastapi.testclient import TestClient
    import main
    return TestClient(main.app)


def test_post_events_filters_and_reports(client):
    r = client.post("/v1/events", json={"events": [
        {"name": "screen", "screen": "a1", "sid": "sess1234567890ab"},
        {"name": "screen", "screen": "비밀", "sid": "sess1234567890ab"},
    ]})
    assert r.status_code == 200
    assert r.json() == {"ok": True, "recorded": 1, "sent": 2}


def test_funnel_needs_the_key(client):
    assert client.get("/v1/funnel").status_code == 401
    assert client.get("/v1/funnel",
                      headers={"x-funnel-key": "wrong"}).status_code == 401
    assert client.get("/v1/funnel",
                      headers={"x-funnel-key": "k" * 24}).status_code == 200


def test_funnel_is_closed_when_no_key_is_set(tmp_path, monkeypatch):
    """열어 두는 쪽이 기본이면 언젠가 그대로 배포된다."""
    monkeypatch.setenv("EVENT_LOG_PATH", str(tmp_path / "e.jsonl"))
    monkeypatch.delenv("FUNNEL_KEY", raising=False)
    # routers 패키지가 events 를 속성으로 붙들고 있어 패키지째 비웁니다.
    #
    # ★ keyguard 도 같이 비웁니다. 문지기가 한 자리로 모이면서 열쇠를
    #   그 모듈이 읽습니다 — 안 비우면 처음 불러올 때 읽은 값이 남아
    #   여기서 setenv 한 열쇠가 안 먹습니다. 혼자 돌리면 통과하고
    #   전량에서만 터져서 찾기가 고약합니다.
    for m in [k for k in list(sys.modules)
              if k in ("analytics", "main", "keyguard")
              or k.startswith("routers")]:
        sys.modules.pop(m, None)
    from fastapi.testclient import TestClient
    import main
    assert TestClient(main.app).get("/v1/funnel").status_code == 503


def test_goal_counts_mature_server_buyers_without_missing_screen_bias(an):
    from datetime import datetime, timezone, timedelta
    now = datetime.now(timezone.utc)
    rows = []
    for i in range(100):
        sid = f"mature_browser_{i:08d}"
        rows.append(dict(name="flow_started", screen="a1", sid=sid, n=3,
                         at=(now-timedelta(days=8)).isoformat()))
        if i < 4:
            # Missing intermediate screen events must not erase a real approval.
            for _ in range(2):
                rows.append(dict(name="payment_approved",screen="d3",sid=sid,
                                 at=(now-timedelta(days=7)).isoformat()))
    rows += [dict(name="flow_started",screen="a1",sid="new_browser_00000001",n=3,
                  at=(now-timedelta(hours=2)).isoformat()),
             dict(name="payment_approved",screen="d3",sid="new_browser_00000001",
                  at=(now-timedelta(hours=1)).isoformat()),
             dict(name="pay_done",screen="d2",sid="mature_browser_00000099",
                  at=(now-timedelta(days=7)).isoformat())]
    an.EVENT_LOG_PATH.write_text("\n".join(json.dumps(row) for row in rows)+"\n",encoding="utf8")
    goal = an.funnel()["goal"]
    assert goal["visitors"] == 100
    assert goal["buyers"] == 4
    assert goal["conversion"] == 4
    assert goal["additional_buyers_needed"] == 1


def test_goal_without_mature_visitors_is_not_zero_percent(an):
    _walk(an, "new_browser_00000001", len(an.FUNNEL))
    goal = an.funnel()["goal"]
    assert goal["visitors"] == 0
    assert goal["conversion"] is None


def test_release_qa_and_timing_cohorts(an):
    from datetime import datetime, timezone, timedelta
    start = datetime.now(timezone.utc) - timedelta(days=8)
    rows = []
    for sid, qa, arm in [('normal_browser_0001', 0, 0), ('qa_browser_00000001', 1, 1)]:
        for ev in [dict(name='visit_context', n=26093001, yes=qa),
                   dict(name='flow_started', n=3),
                   dict(name='situation_exposed', n=1, stage=arm),
                   dict(name='payment_approved')]:
            rows.append(dict(screen='a1' if ev['name'] != 'payment_approved' else 'd3',
                             sid=sid, at=start.isoformat(), **ev))
    an.EVENT_LOG_PATH.write_text('\n'.join(json.dumps(r) for r in rows), encoding='utf8')
    result = an.funnel()
    assert result['qa_browsers'] == 1
    assert result['goal']['visitors'] == result['goal']['buyers'] == 1
    assert len(result['comparisons']) == 2
    assert all(r['visitors'] == r['buyers'] == 1 for r in result['comparisons'])


def test_diagnostic_events_are_bounded_and_assignment_is_server_verified(an):
    sid = 'normal_browser_0001'
    base = dict(sid=sid, screen='a1')
    a = an._clean(dict(base, name='situation_exposed', n=1, stage=0))
    b = an._clean(dict(base, name='situation_exposed', n=1, stage=1))
    assert a['stage'] == b['stage']
    assert an._clean(dict(base, name='visit_context', n=26093001, yes=1))
    assert an._clean(dict(base, name='visit_context', n=26093001, yes=2)) is None
    assert an._clean(dict(base, name='checkout_stage', stage=99, n=1)) is None
    assert an._clean(dict(base, name='checkout_stage', stage=4, n=99)) is None
    cleaned = an._clean(dict(base, name='checkout_stage', stage=4, n=1, message='private detail'))
    assert cleaned['stage'] == 4 and cleaned['n'] == 1
    assert 'message' not in cleaned


@pytest.mark.parametrize('screen', ['a5b', 'd0', 'c2'])
def test_question_progress_before_and_after_reading(an, screen):
    for stage in range(1, 6):
        assert an.record([dict(name='situation_answer', screen=screen,
                              sid='normal_browser_0001', stage=stage)]) == 1
    assert an.record([dict(name='situation_answer', screen=screen,
                           sid='normal_browser_0001', stage=6)]) == 0
