# -*- coding: utf-8 -*-
"""
꿰뚫는 풀이(engine/insight) — 지키는 것

  · 스무 캐릭터 × 맡은 고민 × 여러 명식에서 첫풀이·리포트가 **늘 선다**
    (바깥 글쓰기 서버 없이). 2026-12-04 배포에서 첫 화면이 503 이었습니다.
  · 모든 글이 가드를 통과한다 (질병·투자 시점·절망 단정 없음)
  · 잠긴 장은 **실제 첫 문장**과 분량을 갖는다 — 빈 맛보기(teaser="") 금지
  · 첫풀이 끝에는 셈이 박힌 **남는 물음**이 있다
  · 시각 미상이면 시주를 셈에 안 넣는다
  · 하오체가 아닌 캐릭터에게서 하오체 어미가 새지 않는다
"""
from __future__ import annotations

import re
import sys
from datetime import date
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "services" / "api"))

from engine import insight, lens          # noqa: E402
from engine.calendar import build_chart   # noqa: E402
from engine.features import build_features  # noqa: E402
from engine.guard import check            # noqa: E402

LENSES = ["pungun", "baegun", "cheongam", "sigye", "eunbyeol", "jeokhyeol", "monghwa", "seoyeok",
          "paeseon", "myeonsang", "wolha", "hongmae", "yeondam", "hwagyeong", "haengsu", "hunjang",
          "yakcho", "ilgwan", "nopa", "dongja"]
BIRTHS = [(1993, 5, 15, 10, 20, "F", True), (1990, 6, 1, None, None, "M", False),
          (1966, 5, 5, 12, 30, "M", True), (2003, 9, 17, 7, 55, "F", True),
          (1982, 11, 8, 3, 40, "M", True), (1974, 1, 30, 21, 5, "F", True)]
TAG = re.compile(r"<[^>]+>")


def _f(b):
    y, m, d, h, mi, sex, known = b
    return build_features(build_chart(y, m, d, h, mi, sex, hour_known=known), as_of=date(2026, 12, 5))


FEATS = [_f(b) for b in BIRTHS]


def _texts(segs):
    for s in segs:
        for k in ("html", "yes", "no", "question"):
            if s.get(k):
                yield TAG.sub("", s[k])


@pytest.mark.parametrize("lens_id", LENSES)
def test_첫풀이와_리포트가_스무_사람_모두_선다(lens_id):
    for concern in lens.view(lens_id)["concerns"]:
        for f in FEATS:
            you = lens.you_word(lens_id)
            segs = insight.hook(f, lens_id, concern, you)
            assert [s["stage"] for s in segs] == ["portrait", "0", "2", "next"]
            for t in _texts(segs):
                assert check(t)[0], (lens_id, concern, t)
                assert "{" not in t and "**" not in t, t
            cliff = TAG.sub("", segs[-1]["html"])
            assert re.search(r"\d", cliff), "남는 물음에 센 수가 없음"
            for tier in ("free", "one"):
                r = insight.report(f, "c", lens_id, tier, concern, you)
                for c in r["cuts"]:
                    assert check(TAG.sub("", c["html"]))[0], (lens_id, c["id"])
                if tier == "one":
                    assert not r["locked"]
                for l in r["locked"]:
                    assert l["teaser"] and l["chars"] > len(l["teaser"]), l["id"]
                    assert l["reader_question"].endswith("?")


def test_시각_미상이면_시주를_안_센다():
    f = FEATS[1]
    x = insight.Facts(f)
    assert x.n_chars == 6
    assert all(lab != "시주" for lab, *_ in x.slots)


@pytest.mark.parametrize("lens_id", [l for l in LENSES if lens.view(l).get("voice") not in (None, "hao")])
def test_하오체가_다른_말투로_새지_않는다(lens_id):
    concern = lens.view(lens_id)["concerns"][0]
    text = " ".join(_texts(insight.hook(FEATS[0], lens_id, concern, lens.you_word(lens_id))))
    leaks = re.findall(r"[가-힣]+(?:하오|이오|있소|없소|겠소)[.]", text)
    assert not leaks, leaks


def test_켜지는_해는_사건을_말하지_않는다():
    f = FEATS[0]
    chs, _ = insight.chapters(f, "wolha", "love")
    when = next(c for c in chs if c["id"] == "when")
    assert any("생긴다는 말이 아니" in p for p in when["paragraphs"])


@pytest.mark.parametrize("lens_id", LENSES)
def test_첫화면은_핵심_한_줄을_가리고_값을_치르면_연다(lens_id):
    for concern in lens.view(lens_id)["concerns"]:
        for f in FEATS[:3]:
            you = lens.you_word(lens_id)
            first = insight.first_portrait(f, lens_id, concern, you)
            assert first["state"] == "ready" and len(first["chapters"]) >= 3
            core = first["chapters"][1]
            assert any(p.startswith("🔒") for p in core["paragraphs"]), "핵심 한 줄이 무료로 샘"
            assert core["question"].endswith("?")
            qs = first["offer"]["questions"]
            assert len(qs) >= 5 and all(q["question"].endswith("?") for q in qs)
            assert sum(bool(re.search(r"\d", q.get("answer", ""))) for q in qs) >= 2, "남는 물음에 센 수가 없음"
            for ch in first["chapters"]:
                for p in ch["paragraphs"]:
                    assert check(p)[0], p
            paid = insight.paid_portrait(f, lens_id, concern, you)
            body = " ".join(p for c in paid["chapters"] for p in c["paragraphs"])
            assert "🔒" not in body
            assert len(body) > 3000
            # 가린 한 줄이 유료 본문에는 실제로 있다
            chs, _ = insight.chapters(f, lens_id, concern)
            key = re.sub(r"\*\*", "", chs[1]["paragraphs"][chs[1]["key"]])
            piece = max(re.split(r"그대[가-힣]?", key), key=len).strip()[:8]
            assert piece in body, (lens_id, concern, piece)


@pytest.mark.parametrize("lens_id", LENSES)
def test_호칭이_두_번_겹치지_않는다(lens_id):
    """「자네의 자네의 기운 칸」 — 고민 이름에 호칭을 넣어 두면 문장 틀의 호칭과 겹칩니다 (2026-12-07 배포본)."""
    you = lens.you_word(lens_id)
    dup = re.compile(r"(그대|자네|당신|손님|너)(의)?\s+\1")
    for concern in lens.view(lens_id)["concerns"]:
        for f in FEATS:
            for paid in (False, True):
                doc = (insight.paid_portrait if paid else insight.first_portrait)(f, lens_id, concern, you, None)
                for ch in doc["chapters"]:
                    for p in ch["paragraphs"]:
                        t = TAG.sub("", p)
                        assert not dup.search(t), (lens_id, concern, t[:120])


def test_이름씨_해가_말투를_탄다():
    """「들어오는 해요」 — 하게·합쇼·반말 손님에게 하오체/해요체로 새던 자리 (2026-12-07 배포본)."""
    bad = re.compile(r"\s해요[.,]")
    for lens_id in LENSES:
        if lens.view(lens_id).get("voice") in ("hao", "haeyo"):
            continue
        you = lens.you_word(lens_id)
        for concern in lens.view(lens_id)["concerns"]:
            for f in FEATS:
                doc = insight.paid_portrait(f, lens_id, concern, you, None)
                for ch in doc["chapters"]:
                    for p in ch["paragraphs"]:
                        assert not bad.search(TAG.sub("", p)), (lens_id, p[:120])
