# -*- coding: utf-8 -*-
"""
IndexNow — 새 글·고친 글을 검색엔진에 **바로 알리는** 자리 (docs/15 §8).

    .\\dev.ps1 indexnow                 # 무엇을 보낼지만 찍는다 (안 보냄)
    .\\dev.ps1 indexnow --send          # 읽을거리 주소를 보낸다
    .\\dev.ps1 indexnow --all --send    # 지도에 있는 주소 전부
    .\\dev.ps1 indexnow --send /journal/love-timing   # 이 주소만

★ 누가 받나
    네이버(서치어드바이저) · 빙 계열(api.indexnow.org — 빙·얀덱스 등이 나눠 받음).
    **구글은 IndexNow 를 안 받습니다.** 구글은 지도(sitemap)와 서치 콘솔의
    「URL 검사 → 색인 생성 요청」 이 길입니다.

★ 배포한 **뒤에** 돌리시오
    받는 쪽이 `{주소}/{열쇠}.txt` 를 열어 이 집이 보낸 것인지 봅니다. 열쇠
    파일이 아직 안 올라갔으면 보내 봐야 거절이라, 먼저 그 파일이 살아 있는지
    보고 없으면 멈춥니다. 지도에 없는 주소도 안 보냅니다 — 지도가 곧 「공개된
    자리」 의 한 벌이오 (`lib/site.PUBLIC_PAGES` + 글 폴더).

★ 열쇠는 비밀이 아닙니다
    `apps/web/public/{열쇠}.txt` 로 누구나 읽습니다. 그 파일이 곧 열쇠의 한 자리요.

★ 날마다 돌리지 마시오
    안 바뀐 주소를 자꾸 알리면 받는 쪽이 이 집의 알림을 가볍게 봅니다.
    글을 올렸거나 고쳤을 때만.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "apps" / "web"
KEY_NAME = re.compile(r"^[a-f0-9]{32}\.txt$")

#: 받는 곳. 구글은 여기 없습니다 — 안 받습니다.
ENDPOINTS = {
    "naver": "https://searchadvisor.naver.com/indexnow",
    "indexnow": "https://api.indexnow.org/indexnow",
}
UA = "indexnow-submit/1.0"


def site_url() -> str:
    """정본 주소 — `lib/site.ts` 의 예비값 한 자리에서 읽습니다."""
    src = (WEB / "lib" / "site.ts").read_text(encoding="utf-8")
    m = re.search(r'NEXT_PUBLIC_SITE_URL \?\? "([^"]+)"', src)
    if not m:
        raise SystemExit("lib/site.ts 에서 정본 주소를 못 찾겠소")
    return m.group(1).rstrip("/")


def key() -> str:
    """`public/{열쇠}.txt` — 이름과 내용이 같은 파일 하나."""
    found = [p for p in (WEB / "public").glob("*.txt") if KEY_NAME.match(p.name)]
    if len(found) != 1:
        raise SystemExit("열쇠 파일이 하나여야 하오: %s" % [p.name for p in found])
    name = found[0].stem
    if found[0].read_text(encoding="utf-8").strip() != name:
        raise SystemExit("열쇠 파일의 이름과 내용이 다르오: %s" % found[0].name)
    return name


def _get(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read().decode("utf-8", "replace")


def pick(locs: list, site: str, only: list, everything: bool) -> list:
    """지도에서 보낼 주소를 고른다. 지도에 없는 것은 안 고른다."""
    if only:
        want = {site + (p if p.startswith("/") else "/" + p).rstrip("/") for p in only}
        missing = sorted(want - {u.rstrip("/") for u in locs})
        if missing:
            raise SystemExit("지도에 없는 주소요 (배포가 됐소?): %s" % missing)
        return [u for u in locs if u.rstrip("/") in want]
    if everything:
        return list(locs)
    return [u for u in locs if u.startswith(site + "/journal")]


def main() -> int:
    ap = argparse.ArgumentParser(description="IndexNow 로 바뀐 주소를 알린다")
    ap.add_argument("paths", nargs="*", help="이 주소만 (/journal/…)")
    ap.add_argument("--all", action="store_true", help="지도 전부")
    ap.add_argument("--send", action="store_true", help="실제로 보낸다 (없으면 찍기만)")
    ap.add_argument("--site", default=None, help="정본 주소를 바꿔 볼 때")
    a = ap.parse_args()

    site, k = (a.site or site_url()).rstrip("/"), key()
    try:
        locs = re.findall(r"<loc>([^<]+)</loc>", _get(site + "/sitemap.xml"))
    except (urllib.error.URLError, OSError) as e:
        raise SystemExit("지도를 못 받았소: %s" % e)
    urls = pick(locs, site, a.paths, a.all)
    print("정본 %s · 지도 %d줄 · 보낼 주소 %d줄" % (site, len(locs), len(urls)))
    for u in urls:
        print("  " + u)
    if not urls:
        print("보낼 것이 없소.")
        return 0

    key_url = "%s/%s.txt" % (site, k)
    try:
        live = _get(key_url).strip() == k
    except (urllib.error.URLError, OSError):
        live = False
    print("열쇠 파일 %s — %s" % (key_url, "살아 있소" if live else "아직 없소"))
    if not a.send:
        print("찍기만 했소. 보내려면 --send")
        return 0
    if not live:
        print("열쇠 파일이 배포에 없어 안 보냅니다. 배포한 뒤에 다시 돌리시오.")
        return 1

    body = json.dumps({"host": site.split("//", 1)[1], "key": k,
                       "keyLocation": key_url, "urlList": urls}).encode("utf-8")
    bad = 0
    for name, ep in ENDPOINTS.items():
        req = urllib.request.Request(ep, data=body, method="POST", headers={
            "Content-Type": "application/json; charset=utf-8", "User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                code = r.status
        except urllib.error.HTTPError as e:
            code = e.code
        except (urllib.error.URLError, OSError) as e:
            print("  %-9s 못 닿았소: %s" % (name, e))
            bad += 1
            continue
        ok = code in (200, 202)
        bad += 0 if ok else 1
        print("  %-9s %d %s" % (name, code, "받았소" if ok else "거절"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
