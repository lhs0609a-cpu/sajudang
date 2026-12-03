"""The topics offered at entry and the public consultation endpoints must agree."""
import json
from pathlib import Path

import pytest

from test_api import client, chart_id
from engine import lens
from routers.specialties import require_specialty
from fastapi import HTTPException

ROOT = Path(__file__).resolve().parents[1]

def test_all_specialties_match_the_picker_and_have_portraits():
    profiles = json.loads((ROOT / "apps/web/lib/character-profiles.json").read_text(encoding="utf8"))
    topics = {"money", "work", "love", "people", "dir", "health", "real_estate"}
    covered = set()
    for person in lens.released():
        key = person["id"]
        allowed = set(profiles[key]["concerns"])
        assert allowed == set(lens.view(key)["concerns"])
        assert allowed and allowed < topics
        assert (ROOT / "apps/web/public/char" / key / "bust.webp").is_file()
        covered.update(allowed)
        for topic in topics:
            if topic in allowed:
                require_specialty(key, topic)
            else:
                with pytest.raises(HTTPException) as error:
                    require_specialty(key, topic)
                assert error.value.status_code == 422
    assert covered == topics

def test_report_and_quote_reject_off_specialty(client, chart_id):
    data = dict(chart_id=chart_id, lens_id="wolha", concern="money", tier="free")
    assert client.post("/v1/report", json=data).status_code == 422
    assert client.post("/v1/pay/tiers", json=data).status_code == 422
    data["concern"] = "love"
    assert client.post("/v1/report", json=data).status_code == 200
