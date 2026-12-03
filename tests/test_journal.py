# -*- coding: utf-8 -*-
"""
읽을거리 — 검색으로 들어오는 길 (docs/15 §7).

글은 `apps/web/content/journal/*.md` 에 삽니다. 사람이 쓰는 글이라
**쓰는 사람이 규칙을 잊어도 검사가 잡아야** 합니다.

여기서 지키는 것
    ① 글머리 칸이 다 있고 고민·날짜·번호가 바르다
    ② 글 번호가 안 겹친다 (계측이 이 수로 글을 가른다)
    ③ 제목·한 줄·본문이 이 집의 가드를 지난다 (docs/11)
    ④ 맞힌다는 말·입증됐다는 말을 주장으로 쓰지 않는다
    ⑤ 글 끝 단추는 한 곳이고 값을 말하지 않는다
    ⑥ 계측에 글 번호 말고는 싣지 않는다
    ⑦ 지도·피드가 글을 싣는다
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "apps" / "web"
DIR = WEB / "content" / "journal"
sys.path.insert(0, str(ROOT / "services" / "api"))

import analytics                                        # noqa: E402
from engine import guard                                # noqa: E402

CONCERNS = {"money", "work", "love", "people", "dir", "health", "real_estate"}
NEED = ("no", "title", "desc", "date", "concern", "ask")


def _posts() -> list:
    out = []
    for p in sorted(DIR.glob("*.md")):
        if not re.match(r"^[a-z0-9][a-z0-9-]*\.md$", p.name):
            continue                                    # _template.md
        src = p.read_text(encoding="utf-8-sig")
        m = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n(.*)$", src, re.S)
        assert m, "%s: 글머리가 없소" % p.name
        head = dict(re.findall(r"(?m)^(\w+):\s*(.*?)\s*$", m.group(1)))
        out.append({"file": p.name, "head": head, "body": m.group(2)})
    return out


POSTS = _posts()


def test_글이_한_편은_있다():
    assert POSTS, "글 폴더가 비었소 — 목록 화면이 빈 채로 색인되오"


@pytest.mark.parametrize("post", POSTS, ids=lambda p: p["file"])
def test_글머리가_바르다(post):
    head = post["head"]
    for k in NEED:
        assert head.get(k), "%s: 글머리에 %s 가 없소" % (post["file"], k)
    assert head["concern"] in CONCERNS, head["concern"]
    assert re.match(r"^\d{4}-\d{2}-\d{2}$", head["date"]), head["date"]
    assert int(head["no"]) >= 1
    assert len(head["title"]) >= 8 and len(head["desc"]) >= 20


def test_글_번호가_안_겹친다():
    nos = [p["head"]["no"] for p in POSTS]
    assert len(set(nos)) == len(nos), "글 번호가 겹치오: %s" % nos
    titles = [p["head"]["title"] for p in POSTS]
    assert len(set(titles)) == len(titles), "제목이 겹치오"


@pytest.mark.parametrize("post", POSTS, ids=lambda p: p["file"])
def test_글이_가드를_지난다(post):
    """질병·수명·시점 확정·투자 지시 — 리포트와 같은 자로 잽니다."""
    lines = [post["head"]["title"], post["head"]["desc"], post["head"]["ask"]]
    lines += [ln for ln in post["body"].splitlines() if ln.strip()]
    for ln in lines:
        ok, hits = guard.check(ln)
        assert ok, "%s: %s ← %s" % (post["file"], ln[:40], hits[:1])


@pytest.mark.parametrize("post", POSTS, ids=lambda p: p["file"])
def test_맞힌다는_말을_주장으로_쓰지_않는다(post):
    """표시광고법 (docs/11 §1). 부정문은 세지 않습니다 (test_launch 와 같은 규칙)."""
    text = " ".join([post["head"]["title"], post["head"]["desc"], post["body"]])
    ban = re.compile(r"적중률|과학적으로 (?:입증|증명)|통계학|반드시|틀림없이|100%")
    neg = re.compile(r"아니|않|안 쓰|못 쓰|없|금지|쓰지")
    for m in ban.finditer(text):
        near = text[max(0, m.start() - 40):m.start() + 44]
        assert neg.search(near), "%s: 금지어가 주장으로 쓰였소: %s" % (post["file"], near[:60])


def test_글_끝_단추는_한_곳이고_값을_말하지_않는다():
    page = (WEB / "app" / "journal" / "[slug]" / "page.tsx").read_text(encoding="utf-8")
    assert page.count("<JournalCTA") == 1, "한 글에 권하는 자리는 하나요"
    cta = (WEB / "components" / "JournalCTA.tsx").read_text(encoding="utf-8")
    code = re.sub(r"/\*.*?\*/", "", cta, flags=re.S)
    assert not re.search(r"\d[\d,]*\s*원", code), "유입 화면에서는 값을 묻지 않소 (docs/15 §4)"
    assert '"/?concern="' in code, "읽던 고민을 들고 가야 하오"


def test_계측에는_글_번호만_싣는다():
    for name in ("journal_read", "journal_cta"):
        assert name in analytics.EVENTS, name
    assert {"j1", "j2"} <= analytics.SCREENS
    cta = (WEB / "components" / "JournalCTA.tsx").read_text(encoding="utf-8")
    calls = re.findall(r"track\(([^)]*)\)", cta)
    assert len(calls) == 2
    for call in calls:
        assert re.search(r"\{\s*n:\s*no\s*\}", call), "글 번호 말고는 싣지 않소: %s" % call
        assert "slug" not in call and "concern" not in call and "title" not in call
    hint = (WEB / "lib" / "journal-hint.ts").read_text(encoding="utf-8")
    assert "track(" not in hint, "건너온 고민은 계측에 안 싣소"


def test_건너온_고민을_진입이_받는다():
    page = (WEB / "app" / "page.tsx").read_text(encoding="utf-8")
    assert "rememberJournalConcern" in page and "takeJournalConcern" in page
    hint = (WEB / "lib" / "journal-hint.ts").read_text(encoding="utf-8")
    for c in CONCERNS:
        assert '"%s"' % c in hint, "%s 를 못 받소" % c


def test_지도와_피드가_글을_싣는다():
    for rel in ("app/sitemap.ts", "app/rss.xml/route.ts"):
        assert "journalPosts" in (WEB / rel).read_text(encoding="utf-8"), rel
    robots = (WEB / "app" / "robots.ts").read_text(encoding="utf-8")
    shut = robots.split("disallow", 1)[1].split("]", 1)[0]
    assert "/journal" not in shut, "읽을거리를 닫아 두면 검색에 안 잡히오"


def test_글_화면은_서버에서_굽는다():
    """`"use client"` 면 크롤러가 본문을 못 읽습니다 — 이 길을 낸 까닭이 그것이오."""
    for rel in ("app/journal/page.tsx", "app/journal/[slug]/page.tsx"):
        src = (WEB / rel).read_text(encoding="utf-8")
        assert '"use client"' not in src, rel
    slug = (WEB / "app" / "journal" / "[slug]" / "page.tsx").read_text(encoding="utf-8")
    assert "generateStaticParams" in slug and "generateMetadata" in slug
