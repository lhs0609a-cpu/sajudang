# -*- coding: utf-8 -*-
"""
꿈 읽을거리 — 사주와 나뉜 자리 (docs/01 · docs/44).

지키는 것
    ① 꿈 글은 content/dream 에만 있고 사주 읽을거리 목록에 섞이지 않는다
    ② 글머리가 바르고 고민 칸이 정해진 것이다
    ③ 제목·한 줄·본문이 가드를 지난다 (docs/11)
    ④ 예지·단정·시점 확정을 주장으로 쓰지 않는다
    ⑤ 사주로 넘어가는 단추는 글마다 한 곳이고, 값을 말하지 않는다
    ⑥ 꿈 글은 사주 계측에 싣지 않는다 (퍼널과 분리)
    ⑦ 지도와 목록이 꿈 글을 싣고, 닫은 자리를 내놓지 않는다
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "apps" / "web"
DIR = WEB / "content" / "dream"
sys.path.insert(0, str(ROOT / "services" / "api"))

from engine import guard  # noqa: E402

CONCERNS = {"money", "work", "love", "people", "dir", "health", "real_estate"}


def _posts() -> list:
    out = []
    for p in sorted(DIR.glob("*.md")):
        if not re.match(r"^[a-z0-9][a-z0-9-]*\.md$", p.name):
            continue
        src = p.read_text(encoding="utf-8-sig")
        m = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n(.*)$", src, re.S)
        assert m, "%s: 글머리가 없소" % p.name
        head = dict(re.findall(r"(?m)^(\w+):\s*(.*?)\s*$", m.group(1)))
        out.append({"file": p.name, "head": head, "body": m.group(2)})
    return out


POSTS = _posts()


def test_꿈_글이_있고_사주_목록과_섞이지_않는다():
    assert POSTS, "꿈 글 폴더가 비었소"
    journal = (WEB / "content" / "journal")
    for p in POSTS:
        assert not (journal / p["file"]).exists(), "%s 가 사주 읽을거리에도 있소" % p["file"]
    lib = (WEB / "lib" / "journal.ts").read_text(encoding="utf-8")
    assert "content\", \"dream" not in lib and "dream" not in lib, "사주 글 목록이 꿈을 읽소"


@pytest.mark.parametrize("post", POSTS, ids=lambda p: p["file"])
def test_글머리가_바르다(post):
    head = post["head"]
    for k in ("title", "desc", "date", "concern", "ask"):
        assert head.get(k), "%s: %s 가 없소" % (post["file"], k)
    assert head["concern"] in CONCERNS
    assert re.match(r"^\d{4}-\d{2}-\d{2}$", head["date"])
    assert 8 <= len(head["title"]) <= 32, "%s: 제목 %d자" % (post["file"], len(head["title"]))
    assert 40 <= len(head["desc"]) <= 110, "%s: 한 줄 %d자" % (post["file"], len(head["desc"]))


def test_제목이_겹치지_않는다():
    titles = [p["head"]["title"] for p in POSTS]
    assert len(set(titles)) == len(titles)


@pytest.mark.parametrize("post", POSTS, ids=lambda p: p["file"])
def test_글이_가드를_지난다(post):
    lines = [post["head"]["title"], post["head"]["desc"], post["head"]["ask"]]
    lines += [ln for ln in post["body"].splitlines() if ln.strip()]
    for ln in lines:
        ok, hits = guard.check(ln)
        assert ok, "%s: %s <- %s" % (post["file"], ln[:40], hits[:1])


@pytest.mark.parametrize("post", POSTS, ids=lambda p: p["file"])
def test_예지나_단정을_주장으로_쓰지_않는다(post):
    text = " ".join([post["head"]["title"], post["head"]["desc"], post["body"]])
    ban = re.compile(r"예지|적중|맞힌다|맞힐 수|반드시|틀림없|예고합니다|예고한다|일이 생긴다|길몽이다|흉몽이다")
    neg = re.compile(r"아니|않|안 |없|정해 주|말하지|보지 않|맞혀야")
    for m in ban.finditer(text):
        near = text[max(0, m.start() - 30):m.start() + 30]
        assert neg.search(near), "%s: 주장으로 쓰였소: %s" % (post["file"], near)


def test_사주로_넘어가는_단추는_한_곳이고_값을_말하지_않는다():
    page = (WEB / "app" / "dream" / "[slug]" / "page.tsx").read_text(encoding="utf-8")
    assert page.count("<DreamCTA") == 1
    cta = (WEB / "components" / "DreamCTA.tsx").read_text(encoding="utf-8")
    code = re.sub(r"/\*.*?\*/", "", cta, flags=re.S)
    assert not re.search(r"\d[\d,]*\s*원", code), "꿈 글에서 값을 묻지 않소"
    assert '"/?concern="' in code, "읽던 고민을 들고 가야 하오"


def test_꿈_글은_사주_계측에_싣지_않는다():
    cta = (WEB / "components" / "DreamCTA.tsx").read_text(encoding="utf-8")
    assert "track(" not in cta
    assert "track(" not in (WEB / "app" / "dream" / "[slug]" / "page.tsx").read_text(encoding="utf-8")


def test_지도와_목록이_꿈을_싣고_닫은_자리는_안_낸다():
    sm = (WEB / "app" / "sitemap.ts").read_text(encoding="utf-8")
    assert "dreamPosts" in sm
    site = (WEB / "lib" / "site.ts").read_text(encoding="utf-8")
    assert 'path: "/dream"' in site
    robots = (WEB / "app" / "robots.ts").read_text(encoding="utf-8")
    shut = robots.split("disallow", 1)[1].split("]", 1)[0]
    assert "/dream" not in shut, "꿈 읽을거리를 닫으면 검색에 안 잡히오"


def test_꿈_화면은_서버에서_굽는다():
    for rel in ("app/dream/page.tsx", "app/dream/[slug]/page.tsx"):
        src = (WEB / rel).read_text(encoding="utf-8")
        assert '"use client"' not in src, rel
    slug = (WEB / "app" / "dream" / "[slug]" / "page.tsx").read_text(encoding="utf-8")
    assert "generateStaticParams" in slug and "dynamicParams = false" in slug
    assert "Person" not in slug, "없는 글쓴이를 지어 적지 않소"
