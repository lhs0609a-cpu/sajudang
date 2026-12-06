from dataclasses import asdict

from engine.calendar import build_chart
from engine.features import build_features
from routers import long_portrait as portrait


def test_situation_changes_free_and_paid_generation(monkeypatch):
    raw = asdict(build_features(build_chart(1993, 11, 25, 12, 0, "F", True)))
    jobs = {}
    monkeypatch.setattr(portrait, "active", set())
    monkeypatch.setattr(portrait, "load_features", lambda _: raw)
    monkeypatch.setattr(portrait.store, "get_json", lambda _: None)
    monkeypatch.setattr(portrait.store, "set_json", lambda *args, **kwargs: None)
    monkeypatch.setenv("OPENAI_API_KEY", "test-only")
    monkeypatch.setenv("SAJU_READING_ENGINE", "authored")  # 바깥 글쓰기 경로를 재는 검사

    def capture(writer, key, packet):
        jobs[key] = (writer, packet)
        portrait.active.remove(key)

    monkeypatch.setattr(portrait.pool, "submit", capture)
    topic = portrait.specialty_topics[0]
    for paid in (False, True):
        for note in ("평가 기준을 듣지 못했어요", "권한 없이 책임만 늘었어요"):
            req = portrait.PortraitRequest(chart_id="local", lens_id=topic["lens"],
                concern=topic["concern"], mbti="ENFP",
                topic={"choice": "detail_" + topic["id"], "note": note})
            portrait.request_reading(req, paid)
            writer, packet = list(jobs.values())[-1]
            assert writer is (portrait.write if paid else portrait.write_preview)
            assert ("직접 들려준 상황", note) in packet["직접 고른 문답"]
            assert packet["본인이 고른 MBTI"] == "ENFP"
            assert packet["직접 고른 상담 분야"] == topic["label"]
    assert len(jobs) == 4

def test_each_counselor_carries_the_free_distinction_into_paid(monkeypatch):
    raw = asdict(build_features(build_chart(1993, 11, 25, 12, 0, "F", True)))
    saved, jobs = {}, []
    monkeypatch.setattr(portrait, "active", set())
    monkeypatch.setattr(portrait, "load_features", lambda _: raw)
    monkeypatch.setattr(portrait.store, "get_json", saved.get)
    monkeypatch.setattr(portrait.store, "set_json", lambda key, value, **kwargs: saved.update({key: value}))
    monkeypatch.setenv("OPENAI_API_KEY", "test-only")
    monkeypatch.setenv("SAJU_READING_ENGINE", "authored")  # 바깥 글쓰기 경로를 재는 검사

    def capture(writer, key, packet):
        jobs.append((key, packet))
        portrait.active.remove(key)

    monkeypatch.setattr(portrait.pool, "submit", capture)
    import json
    from pathlib import Path
    views = json.loads((Path(__file__).resolve().parents[1] / "seed/lens_view.json").read_text("utf8"))
    observed = set()
    for lens_id, view in views.items():
        if not isinstance(view, dict):
            continue
        concern = view["concerns"][0]
        question = portrait.reading_questions[f"{lens_id}:{concern}"][0]
        note = question + " 제 상황에서 어떤 쪽을 택할지 망설이고 있어요."
        req = portrait.PortraitRequest(chart_id="test", lens_id=lens_id, concern=concern, topic={"intent": question, "note": note})
        portrait.request_reading(req, False)
        key, free = jobs[-1]
        observed.add(free["성향을 구별할 기준"]["상담자의 관찰 기준"])
        assert ("직접 들려준 상황", note) in free["직접 고른 문답"]
        saved[key] = {"state": "ready", "question": question, "questions": [question],
                      "chapters": [{"distinction": lens_id + " 구별 기준", "highlight": "근거"}]}
        portrait.request_reading(req, True)
        _, paid = jobs[-1]
        assert paid["무료에서 제시한 구별 기준"] == lens_id + " 구별 기준"
        promises = paid["결제 전 안내한 질문"]
        topics, required, _ = portrait.paid_topics(paid)
        assert len(promises) == len({item["question"] for item in promises}) == 6
        assert promises == portrait.decision_questions[lens_id]
        assert required >= len(promises)
        for item, topic in zip(promises, topics):
            assert item["question"] in topic and note in topic
        assert any(question in topic for topic in topics[6:required])
        if lens_id == "sigye":
            assert [item["연도"] for item in paid["입춘 기준 후보 연도"]] == list(range(raw["year_num"], raw["year_num"] + 5))
    assert len(observed) == 20
