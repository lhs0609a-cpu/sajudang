from datetime import timedelta
from dataclasses import asdict

import pytest
from fastapi import HTTPException
from engine.solar_terms import terms_of_saju_year, sun_signs
from engine.calendar import build_chart
from engine.features import build_features
from routers import long_portrait as portrait


def test_equinox_and_unknown_time():
    ingress = next(t for idx,t in terms_of_saju_year(2000) if idx == 6)
    assert sun_signs(2000, ingress-timedelta(seconds=1), True) == ["물고기자리"]
    assert sun_signs(2000, ingress, True) == ["양자리"]
    assert sun_signs(2000, ingress, False) == ["물고기자리","양자리"]
    assert sun_signs(2000, ingress+timedelta(days=2), False) == ["양자리"]


def test_same_draw_and_birth_sign_in_both_readings(monkeypatch):
    raw=asdict(build_features(build_chart(1994,8,14,10,0,"F",True)))
    captured=[]
    monkeypatch.setattr(portrait,"active",set())
    monkeypatch.setattr(portrait,"load_features",lambda _:raw)
    monkeypatch.setattr(portrait.store,"get_json",lambda _:None)
    monkeypatch.setattr(portrait.store,"set_json",lambda *args,**kwargs:None)
    monkeypatch.setenv("OPENAI_API_KEY","test")
    monkeypatch.setenv("SAJU_READING_ENGINE", "authored")  # 바깥 글쓰기 경로를 재는 검사
    def capture(writer,key,packet):
        captured.append(packet)
        portrait.active.remove(key)
    monkeypatch.setattr(portrait.pool,"submit",capture)
    for paid in (False,True):
        for lens in ("paeseon","seoyeok"):
            topic={"tarot":"4:0,1:13,3:21"} if lens=="paeseon" else {}
            if paid:
                topic["note"]="지금 하는 일을 계속할지 궁금해요."
            req=portrait.PortraitRequest(chart_id="example",lens_id=lens,concern="dir",topic=topic)
            portrait.request_reading(req,paid)
            if lens=="paeseon":
                assert [v["name"] for v in captured[-1]["손님이 뽑은 타로"].values()]==["바보","죽음","세계"]
            else:
                assert captured[-1]["계산한 태양 별자리"]==["사자자리"]
    req=portrait.PortraitRequest(chart_id="example",lens_id="paeseon",concern="dir",topic={"tarot":"0:1,1:1,2:2"})
    with pytest.raises(HTTPException) as exc:
        portrait.request_reading(req,False)
    assert exc.value.status_code==422
