# -*- coding: utf-8 -*-
"""
검색엔진에 내놓는 자리 — 주소가 한 벌인가, 닫은 자리를 내놓지 않는가.

★ 2026-09-24. 고유 도메인으로 들어온 손님의 페이지가 **정본은 저쪽이라고**
  말하고 있었습니다 —

      saju.megaload.co.kr 의 canonical → sajudang-three.vercel.app
      saju.megaload.co.kr/sitemap.xml  → vercel.app 주소만 나열
      robots.txt 의 Host·Sitemap      → vercel.app

  같은 예비 주소가 세 파일에 박혀 있었고 `NEXT_PUBLIC_SITE_URL` 이 배포에
  안 걸려 있었습니다. 검색엔진은 그걸 「이 주소는 사본이오」 로 읽습니다 —
  소유 확인을 해도 색인은 저쪽으로 갑니다.

★ 그리고 다섯 화면의 제목이 전부 같았습니다(「성신당 星辰堂」 한 줄).
  사이트맵과 RSS 를 내도 중복으로 접힙니다 — 지도를 그려 놓고 자리마다
  같은 이름을 붙인 셈이오.

여기서 지키는 것
    ① 주소는 `lib/site.ts` 한 자리에서만 온다
    ② 피드·지도는 그 한 벌(`PUBLIC_PAGES`)을 본다
    ③ robots 가 닫은 자리를 지도·피드에 적지 않는다
    ④ 화면마다 제목이 다르다
    ⑤ 피드에 나가는 글도 이 집의 가드를 지난다 (docs/15)
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "apps" / "web"
sys.path.insert(0, str(ROOT / "services" / "api"))

from engine import guard                                # noqa: E402

SITE_TS = (WEB / "lib" / "site.ts").read_text(encoding="utf-8")
FILES = {
    "layout": WEB / "app" / "layout.tsx",
    "robots": WEB / "app" / "robots.ts",
    "sitemap": WEB / "app" / "sitemap.ts",
    "rss": WEB / "app" / "rss.xml" / "route.ts",
}


def _code(src: str) -> str:
    """주석을 걷은 코드만. 머리말은 옛 주소를 **역사로** 적으니 셈에서 뺍니다."""
    src = re.sub(r"/\*.*?\*/", "", src, flags=re.S)
    return re.sub(r"(?m)^\s*//.*$", "", src)


#: 이 집의 주소 — 코드에서 이 둘을 손으로 들면 두 벌이 됩니다.
OURS = re.compile(r"vercel\.app|megaload\.co\.kr")


def _pages() -> list:
    """`lib/site.ts` 의 PUBLIC_PAGES 를 읽는다 — 자가 제품 표를 본다."""
    body = SITE_TS.split("PUBLIC_PAGES", 1)[1]
    out = []
    for block in re.finditer(r"\{(.*?)\},", body, re.S):
        chunk = block.group(1)
        path = re.search(r'path:\s*"([^"]+)"', chunk)
        title = re.search(r'title:\s*"([^"]+)"', chunk)
        desc = re.search(r'desc:\s*(?:"([^"]*)"|SITE_DESC)', chunk)
        in_map = re.search(r"inSitemap:\s*(true|false)", chunk)
        if not (path and title):
            continue
        out.append({
            "path": path.group(1),
            "title": title.group(1),
            "desc": (desc.group(1) if desc and desc.group(1) else ""),
            "inSitemap": bool(in_map and in_map.group(1) == "true"),
        })
    assert out, "PUBLIC_PAGES 를 못 읽었소"
    return out


def test_주소는_한_자리에서만_온다():
    """예비 주소 리터럴은 `lib/site.ts` 에만 있어야 하오."""
    bad = []
    for name, path in FILES.items():
        code = _code(path.read_text(encoding="utf-8"))
        if OURS.search(code):
            bad.append(name)
        if "NEXT_PUBLIC_SITE_URL" in code:
            bad.append(name + "(환경변수 직접 읽음)")
        assert "@/lib/site" in code, "%s 가 한 자리에서 안 받소" % name
    assert not bad, "주소를 제 손으로 든 파일: %s" % bad


def test_정본은_고유_도메인이다():
    m = re.search(r'NEXT_PUBLIC_SITE_URL \?\? "([^"]+)"', SITE_TS)
    assert m, "예비 주소를 못 찾겠소"
    assert m.group(1) == "https://saju.megaload.co.kr", m.group(1)
    assert "vercel.app" not in _code(SITE_TS), "예비값이 미리보기 주소요"


def test_지도와_피드가_같은_표를_본다():
    for name in ("sitemap", "rss"):
        src = FILES[name].read_text(encoding="utf-8")
        assert "PUBLIC_PAGES" in src, "%s 가 목록을 제 손으로 적소" % name


def test_닫은_자리를_내놓지_않는다():
    """robots 가 막은 자리가 지도·피드에 있으면 닫아 놓고 안내판을 세운 것이오."""
    robots = FILES["robots"].read_text(encoding="utf-8")
    shut = re.findall(r'"(/[^"]*)"', robots.split("disallow", 1)[1].split("]", 1)[0])
    for page in _pages():
        for closed in shut:
            base = closed.rstrip("/")
            assert not (page["path"] == base or page["path"].startswith(base + "/")), \
                "%s 는 robots 에서 막아 둔 자리요" % page["path"]


def test_화면마다_제목이_다르다():
    titles = [p["title"] for p in _pages()]
    assert len(set(titles)) == len(titles), "제목이 겹치오: %s" % titles
    for p in _pages():
        assert len(p["title"]) >= 4, p
        assert p["desc"] == "" or len(p["desc"]) >= 20, "한 줄이 너무 짧소: %s" % p


@pytest.mark.parametrize("page", _pages(), ids=lambda p: p["path"])
def test_공개_화면에_제목을_다는_자리가_있다(page):
    """`"use client"` 화면은 metadata 를 못 내놓으니 라우트 layout 이 있어야 하오."""
    if page["path"] == "/":
        assert (WEB / "app" / "layout.tsx").exists()
        return
    folder = WEB / "app" / page["path"].strip("/")
    assert (folder / "layout.tsx").exists(), "%s 에 제목을 달 자리가 없소" % page["path"]
    src = (folder / "layout.tsx").read_text(encoding="utf-8")
    assert "export const metadata" in src and "PUBLIC_PAGES" in src


@pytest.mark.parametrize("page", _pages(), ids=lambda p: p["path"])
def test_피드에_나가는_글도_가드를_지난다(page):
    """유입 화면에서 적중률·과학·통계 같은 말을 쓰지 않습니다 (docs/15)."""
    for text in (page["title"], page["desc"]):
        ok, hits = guard.check(text)
        assert ok, "%s: %s ← %s" % (page["path"], text, hits[:1])


def test_피드가_RSS_규격을_갖춘다():
    src = FILES["rss"].read_text(encoding="utf-8")
    for need in ('<rss version="2.0"', "<channel>", "<title>", "<link>",
                 "<description>", "<pubDate>", "<guid", "lastBuildDate",
                 "application/rss+xml"):
        assert need in src, "피드에 %s 가 없소" % need
    assert "esc(" in src, "XML 을 안 감싸면 & 하나에 피드가 깨지오"


# ══════════════════════════════════════════════════════════
# 색인 설계 (docs/15 §8 · 2026-12-03)
# ══════════════════════════════════════════════════════════

PUBLIC_LAYOUTS = ("lobby", "fortune", "daily", "legal", "journal")
SLUG = (WEB / "app" / "journal" / "[slug]" / "page.tsx").read_text(encoding="utf-8")


@pytest.mark.parametrize("name", PUBLIC_LAYOUTS)
def test_아랫자리_공유_카드에_그림이_있다(name):
    """
    Next 의 metadata 는 얕게 합쳐집니다 — 아랫자리가 `openGraph` 를 적으면
    뿌리의 og:image · og:site_name 이 통째로 빠집니다. 다섯 화면이 그랬소.
    """
    src = (WEB / "app" / name / "layout.tsx").read_text(encoding="utf-8")
    assert "...OG_BASE" in src, "%s: og:image · 집 이름이 빠지오" % name
    assert "twitterCard(" in src, "%s: 트위터 카드에 뿌리 제목이 남소" % name


def test_글_한_편이_기계가_읽는_글머리를_갖춘다():
    assert "...OG_BASE" in SLUG and "twitterCard(" in SLUG
    for need in ("publishedTime", "modifiedTime", "canonical",
                 '"Article"', "datePublished", "dateModified", "author",
                 "publisher", "mainEntityOfPage", '"BreadcrumbList"'):
        assert need in SLUG, "글 화면에 %s 가 없소" % need
    assert "+09:00" in SLUG, "날짜만 적으면 UTC 로 읽혀 아홉 시간 어긋나오"
    assert '"Person"' not in SLUG, "없는 글쓴이를 지어 적지 않소"


def test_뿌리가_집_이름을_기계에_말한다():
    src = FILES["layout"].read_text(encoding="utf-8")
    assert '"WebSite"' in src and '"Organization"' in src
    assert "SearchAction" not in _code(src), "찾기 칸이 없는데 있다고 적지 않소"
    assert "naver-site-verification" in src, "네이버 소유 확인이 풀리오"
    assert "GOOGLE_SITE_VERIFICATION" in src, "구글 소유 확인을 걸 자리가 없소"
    assert "NEXT_PUBLIC_GOOGLE_SITE_VERIFICATION" in SITE_TS


def test_고친_날은_글머리에서만_온다():
    """지도의 lastmod 를 빌드 시각으로 두면 배포마다 전 글이 「바뀌었다」고 하오."""
    lib = (WEB / "lib" / "journal.ts").read_text(encoding="utf-8")
    assert "updated" in lib and "journalStamp" in lib
    sm = FILES["sitemap"].read_text(encoding="utf-8")
    assert "lastModified: journalStamp(p)" in sm
    for post in sorted((WEB / "content" / "journal").glob("[a-z0-9]*.md")):
        head = post.read_text(encoding="utf-8-sig").split("---")[1]
        date = re.search(r"(?m)^date:\s*(\S+)", head).group(1)
        up = re.search(r"(?m)^updated:\s*(\S+)", head)
        if up:
            assert re.match(r"^\d{4}-\d{2}-\d{2}$", up.group(1)), post.name
            assert up.group(1) >= date, "%s: 쓴 날보다 앞서 고칠 수는 없소" % post.name


def test_글_제목과_한_줄이_검색_결과에_안_잘린다():
    """제목 뒤에 「 · 사주당」 이 붙습니다. 길면 검색하는 말이 잘려 나가오."""
    for post in sorted((WEB / "content" / "journal").glob("[a-z0-9]*.md")):
        head = dict(re.findall(r"(?m)^(\w+):\s*(.*?)\s*$",
                               post.read_text(encoding="utf-8-sig").split("---")[1]))
        assert len(head["title"]) <= 32, "%s: 제목 %d자" % (post.name, len(head["title"]))
        assert 40 <= len(head["desc"]) <= 110, "%s: 한 줄 %d자" % (post.name, len(head["desc"]))


def test_내_서재도_닫는다():
    robots = FILES["robots"].read_text(encoding="utf-8")
    shut = robots.split("disallow", 1)[1].split("]", 1)[0]
    for closed in ("/me", "/pay", "/report/", "/s/", "/library", "/admin", "/api/"):
        assert '"%s"' % closed in shut, "%s 가 열려 있소" % closed


def test_IndexNow_열쇠가_한_벌이고_기본은_안_보낸다():
    keys = [p for p in (WEB / "public").glob("*.txt")
            if re.match(r"^[a-f0-9]{32}\.txt$", p.name)]
    assert len(keys) == 1, "열쇠 파일은 하나요: %s" % [p.name for p in keys]
    assert keys[0].read_text(encoding="utf-8").strip() == keys[0].stem
    sys.path.insert(0, str(ROOT / "tools"))
    import indexnow                                     # noqa: E402
    assert indexnow.key() == keys[0].stem
    assert indexnow.site_url() == "https://saju.megaload.co.kr"
    assert not any("google" in ep for ep in indexnow.ENDPOINTS.values()), \
        "구글은 IndexNow 를 안 받소"
    site = "https://saju.megaload.co.kr"
    locs = [site + "/", site + "/lobby", site + "/journal", site + "/journal/a"]
    assert indexnow.pick(locs, site, [], False) == locs[2:]
    assert indexnow.pick(locs, site, [], True) == locs
    assert indexnow.pick(locs, site, ["/journal/a"], False) == locs[3:]
    with pytest.raises(SystemExit):                     # 지도에 없는 주소(닫은 자리)는 안 보낸다
        indexnow.pick(locs, site, ["/report/x"], False)
    src = (ROOT / "tools" / "indexnow.py").read_text(encoding="utf-8")
    assert 'action="store_true", help="실제로 보낸다' in src, "기본은 찍기만이오"
