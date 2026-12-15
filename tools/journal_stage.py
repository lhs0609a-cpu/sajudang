# -*- coding: utf-8 -*-
"""
읽을거리 대량 작성 — 쓰는 자리(stage)와 올리는 자리(publish).

    python tools/journal_stage.py worklist            # plan10000 → 쓸 목록 (work/keywords/worklist.tsv)
    python tools/journal_stage.py next 10             # 아직 안 쓴 줄 열 개 (JSON)
    python tools/journal_stage.py check 00012 00013   # 써 둔 글을 잽니다 — 통과해야 올라갑니다
    python tools/journal_stage.py status
    python tools/journal_stage.py publish             # 통과한 글에 번호를 매겨 content/journal 로

쓰는 사람은 work/journal-stage/<n 다섯 자리>.md 에 씁니다. 글머리는
slug · keyword · title · desc · concern · ask. 번호(no)와 날짜는 올릴 때 답니다 —
여럿이 한꺼번에 쓰면 번호가 겹치기 때문입니다.

재는 것 (tests/test_journal.py 와 같은 자 + 대량이라 더 보는 것)
    ① 글머리 · 주소(slug) · 제목 길이 · 한 줄 길이
    ② 가드(engine/guard) · 맞힌다는 말
    ③ 분량 · 소제목
    ④ ★ 다른 글과 **글자 그대로 같은 문장** — 틀 하나에 낱말만 바꾼 글을 잡습니다 (docs/44 §2)
"""
from __future__ import annotations

import datetime
import time
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "services" / "api"))
from engine import guard                                # noqa: E402

JOURNAL = ROOT / "apps" / "web" / "content" / "journal"
DREAM = ROOT / "apps" / "web" / "content" / "dream"          # 꿈 글은 사주 읽을거리와 나뉜 자리 (tests/test_dream.py)
DREAM_BAN = re.compile(r"예지|적중|맞힌다|맞힐 수|반드시|틀림없|예고합니다|예고한다|일이 생긴다|길몽이다|흉몽이다")
DREAM_NEG = re.compile(r"아니|않|안 |없|정해 주|말하지|보지 않|맞혀야")
STAGE = ROOT / "work" / "journal-stage"
PLAN = ROOT / "work" / "keywords" / "plan10000.tsv"
WORK = ROOT / "work" / "keywords" / "worklist.tsv"
CONCERNS = {"money", "work", "love", "people", "dir", "health", "real_estate"}
NEED = ("slug", "keyword", "title", "desc", "concern", "ask")
BAN = re.compile(r"적중률|과학적으로 (?:입증|증명)|통계학|반드시|틀림없이|100%")
NEG = re.compile(r"아니|않|안 쓰|못 쓰|없|금지|쓰지")
MIN_BODY, MAX_SAME = 1500, 2
TIE_LINK = re.compile(r"\]\(/\?concern=([a-z_]+)\)")   # 집 안 링크 — 진입이 그 고민을 짚어 둡니다 (lib/journal-hint)


def tie_errs(body: str, sent: dict, concern: str = "") -> list:
    """모든 글은 마지막 ## 꼭지에서 읽는 사람 자신의 사주로 잇습니다 (2026-12-10 사용자 요구).
    사람마다 갈리는 조건으로 궁금증을 세우고 → 생년월일만 · 무료 풀이 → 집 안 링크 한 줄.
    권유와 링크는 그 꼭지 한 곳에만, 문장은 글마다 새로."""
    parts = re.split(r"(?m)^## ", body)
    if len(parts) < 2:
        return ["마지막 ## 꼭지가 없음"]
    last = parts[-1]
    errs = []
    links = TIE_LINK.findall(last)
    if "무료" not in last:
        errs.append("마지막 ## 꼭지에 무료 풀이 안내가 없음")
    if len(links) != 1:
        errs.append("마지막 ## 꼭지에 [문구](/?concern=…) 링크가 %d개 (딱 하나)" % len(links))
    elif concern and links[0] != concern:
        errs.append("링크의 concern(%s)이 글머리 concern(%s)과 다름" % (links[0], concern))
    if re.search(r"\[(?:여기|클릭|바로가기|링크)", last):
        errs.append("링크 문구는 그 글의 궁금증으로 — 「여기·클릭·바로가기」 금지")
    early = "## ".join(parts[:-1])
    if re.search(r"무료 풀이|아래 단추|\]\(/", early):
        errs.append("권유·링크가 마지막 꼭지 밖에도 있음 — 한 곳에만")
    if re.search(r"지금 바로|오늘만|서두르|큰일|소름|정확하|맞혀|맞힌", last):
        errs.append("마지막 꼭지에 재촉·겁주기·정확하다는 말")
    same = [s for s in sentences(last) if sent.get(s, 0) > 1]
    if len(same) > 1:
        errs.append("마지막 꼭지에 다른 글과 같은 문장 %d개: %s" % (len(same), " / ".join(s[:40] for s in same[:3])))
    return errs

def read(p: Path):
    for attempt in range(5):                             # 여럿이 한꺼번에 쓰는 자리라 잠깐 잠길 수 있습니다
        try:
            src = p.read_text(encoding="utf-8-sig")
            break
        except (PermissionError, OSError):
            if attempt == 4:
                raise
            time.sleep(0.4)
    m = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n(.*)$", src, re.S)
    if not m:
        return None, src
    return dict(re.findall(r"(?m)^(\w+):\s*(.*?)\s*$", m.group(1))), m.group(2)


def sentences(body: str) -> set:
    out = set()
    for s in re.split(r"(?<=[.!?요다])\s+|\n", body):
        s = re.sub(r"[\s*\-#>]+", " ", s).strip()
        if len(s) >= 22:
            out.add(s)
    return out


def corpus(skip: set = frozenset()) -> tuple:
    """(문장 → 몇 편에 있나, 주소 → 몇 편, 제목 → 몇 편). 한 번만 짓습니다 — 제 글도 셉니다."""
    sent, slugs, titles = {}, {}, {}
    for p in sorted(list(JOURNAL.glob("*.md")) + list(DREAM.glob("*.md"))):
        if p.name.startswith("_"):
            continue
        head, body = read(p)
        slugs[p.stem] = slugs.get(p.stem, 0) + 1
        t = (head or {}).get("title", "")
        titles[t] = titles.get(t, 0) + 1
        for s in sentences(body):
            sent[s] = sent.get(s, 0) + 1
    if STAGE.exists():
        for p in sorted(STAGE.glob("*.md")):
            if p.stem in skip:
                continue
            head, body = read(p)
            if not head:
                continue
            slugs[head.get("slug", "")] = slugs.get(head.get("slug", ""), 0) + 1
            titles[head.get("title", "")] = titles.get(head.get("title", ""), 0) + 1
            for s in sentences(body):
                sent[s] = sent.get(s, 0) + 1
    return sent, slugs, titles


def is_dream(sid: str) -> bool:
    global _GROUP
    if "_GROUP" not in globals():
        _GROUP = {"%05d" % int(d["n"]): d["group"] for d in load_work()}
    return _GROUP.get(sid, "").startswith("꿈/")


def dream_claims(text: str) -> list:
    """꿈 글 자 (tests/test_dream.py) — 예지·단정을 주장으로 쓴 자리."""
    out = []
    for m in DREAM_BAN.finditer(text):
        near = text[max(0, m.start() - 30):m.start() + 30]
        if not DREAM_NEG.search(near):
            out.append("꿈 글 금지어가 주장으로 쓰임: %s" % near)
    return out


def check_one(p: Path, sent: dict, slugs: set, titles: set) -> list:
    errs = []
    head, body = read(p)
    if head is None:
        return ["글머리(--- … ---)가 없음"]
    for k in NEED:
        if not head.get(k):
            errs.append("글머리에 %s 없음" % k)
    if errs:
        return errs
    if not re.match(r"^[a-z0-9][a-z0-9-]{2,60}$", head["slug"]):
        errs.append("slug 는 영문 소문자·숫자·줄표 3~61자")
    if slugs.get(head["slug"], 0) > 1:
        errs.append("slug 가 이미 있음: %s" % head["slug"])
    if titles.get(head["title"], 0) > 1:
        errs.append("제목이 이미 있음")
    if not 8 <= len(head["title"]) <= 32:
        errs.append("제목 %d자 (8~32)" % len(head["title"]))
    if not 40 <= len(head["desc"]) <= 110:
        errs.append("desc %d자 (40~110)" % len(head["desc"]))
    if head["concern"] not in CONCERNS:
        errs.append("모르는 concern %s" % head["concern"])
    plain = re.sub(r"\s+", "", body)
    if len(plain) < MIN_BODY:
        errs.append("본문 %d자 (빈칸 빼고 %d자 이상)" % (len(plain), MIN_BODY))
    if len(re.findall(r"(?m)^## ", body)) < 3:
        errs.append("소제목(## )이 셋보다 적음")
    if re.search(r"(?m)^# ", body):
        errs.append("샵 하나짜리 제목은 못 씀")
    if re.search(r"https?://", body):
        errs.append("바깥 주소는 못 씀")
    for ln in [head["title"], head["desc"], head["ask"]] + [l for l in body.splitlines() if l.strip()]:
        ok, hits = guard.check(ln)
        if not ok:
            errs.append("가드: 「%s」 ← %s" % (ln[:50], hits[:1]))
    text = " ".join([head["title"], head["desc"], body])
    for m in BAN.finditer(text):
        near = text[max(0, m.start() - 40):m.start() + 44]
        if not NEG.search(near):
            errs.append("금지어가 주장으로 쓰임: %s" % near[:60])
    if is_dream(p.stem):
        errs += dream_claims(" ".join([head["title"], head["desc"], body]))
    errs += tie_errs(body, sent, head["concern"])
    same = [s for s in sentences(body) if sent.get(s, 0) > 1]
    if len(same) > MAX_SAME:
        errs.append("다른 글과 글자 그대로 같은 문장 %d개 (최대 %d): %s" % (
            len(same), MAX_SAME, " / ".join(s[:40] for s in same[:4])))
    return errs


def worklist() -> None:
    rows = [l.split("\t") for l in PLAN.read_text(encoding="utf-8").splitlines()]
    head, rows = rows[0], rows[1:]
    out, seen = [], set()
    for r in rows:
        d = dict(zip(head, r))
        kw = d["keyword"]
        if d["written"]:
            continue
        if "복권·번호" in d["guard"]:                     # 번호·당첨을 묻는 말 — 이 집이 답하지 않는 자리 (docs/11)
            continue
        if d["group"].startswith("꿈/") and kw.count("꿈") >= 2 and "꿈해몽" not in kw.replace(" ", ""):
            continue                                     # 「기차 꿈 폭발 꿈」 — 자동완성이 둘을 이어 붙인 것
        k = re.sub(r"\s+|(와|과|랑|하고|의|이랑)(?=.*궁합)|색깔$|색$", "", kw)
        if k in seen:
            continue
        seen.add(k)
        out.append([d["n"], kw, d["group"], d["guard"], d["variants"]])
    WORK.write_text("\n".join("\t".join(r) for r in [["n", "keyword", "group", "guard", "variants"]] + out) + "\n",
                    encoding="utf-8", newline="\n")
    print(len(out))


def load_work() -> list:
    rows = [l.split("\t") for l in WORK.read_text(encoding="utf-8").splitlines()]
    return [dict(zip(rows[0], r)) for r in rows[1:]]


def done_ids() -> set:
    if not STAGE.exists():
        return set()
    return {p.stem for p in STAGE.iterdir() if p.suffix in (".md", ".skip", ".lock", ".done")}   # .done = 이미 올린 글 — 다시 내주면 같은 글이 둘이 됩니다


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
    if cmd == "worklist":
        worklist()
    elif cmd == "next":
        n, taken, out = int(sys.argv[2]), done_ids(), []
        for d in load_work():
            sid = "%05d" % int(d["n"])
            if sid not in taken:
                out.append(dict(d, id=sid))
                if len(out) >= n:
                    break
        print(json.dumps(out, ensure_ascii=False))
    elif cmd == "check":
        ids = sys.argv[2:] or sorted(p.stem for p in STAGE.glob("*.md"))
        bad = 0
        sent, slugs, titles = corpus()
        for sid in ids:
            p = STAGE / (sid + ".md")
            if not p.exists():
                print("%s  없음" % sid)
                bad += 1
                continue
            errs = check_one(p, sent, slugs, titles)
            print("%s  %s" % (sid, "OK" if not errs else "FAIL"))
            for e in errs:
                print("    - " + e)
            bad += bool(errs)
        print("failed: %d / %d" % (bad, len(ids)))
        sys.exit(1 if bad else 0)
    elif cmd == "tie-check":
        # 이미 올린 글(content/journal · content/dream)에 덧댄 마지막 꼭지를 잽니다.
        #     tie-check apps/web/content/dream/a.md apps/web/content/journal/b.md …
        sent, _s, _t = corpus()
        bad = 0
        for arg in sys.argv[2:]:
            p = Path(arg) if Path(arg).is_absolute() else ROOT / arg
            head, body = read(p)
            errs = []
            if head is None:
                errs = ["글머리(--- … ---)가 없음"]
            else:
                errs = tie_errs(body, sent, head.get("concern", ""))
                if re.search(r"https?://", body):
                    errs.append("바깥 주소는 못 씀")
                for ln in [l for l in re.split(r"(?m)^## ", body)[-1].splitlines() if l.strip()]:
                    ok, hits = guard.check(ln)
                    if not ok:
                        errs.append("가드: 「%s」 ← %s" % (ln[:50], hits[:1]))
                text = re.split(r"(?m)^## ", body)[-1]
                for m in BAN.finditer(text):
                    near = text[max(0, m.start() - 40):m.start() + 44]
                    if not NEG.search(near):
                        errs.append("금지어가 주장으로 쓰임: %s" % near[:60])
            print("%s  %s" % (p.name, "OK" if not errs else "FAIL"))
            for e in errs:
                print("    - " + e)
            bad += bool(errs)
        print("failed: %d / %d" % (bad, len(sys.argv) - 2))
        sys.exit(1 if bad else 0)
    elif cmd == "status":
        work, taken = load_work(), done_ids()
        md = len(list(STAGE.glob("*.md"))) if STAGE.exists() else 0
        sk = len(list(STAGE.glob("*.skip"))) if STAGE.exists() else 0
        print(json.dumps({"worklist": len(work), "staged": md, "skipped": sk,
                          "left": sum(1 for d in work if "%05d" % int(d["n"]) not in taken)}, ensure_ascii=False))
    elif cmd == "publish":
        # publish [분] — 그 분보다 오래된 초안만 올립니다. 일꾼이 아직 고치는 글을 옮기면
        # 일꾼이 「없음」 을 보고 다시 써서 같은 글이 둘이 됩니다.
        older = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
        nos = []
        for p in JOURNAL.glob("*.md"):
            if not p.name.startswith("_"):
                head, _ = read(p)
                nos.append(int(head["no"]))
        no, today, moved, held = max(nos), datetime.date.today().isoformat(), 0, 0
        group = {"%05d" % int(d["n"]): d["group"] for d in load_work()}
        sent, slugs, titles = corpus()
        used = {p.stem for p in list(JOURNAL.glob("*.md")) + list(DREAM.glob("*.md"))}
        for p in sorted(STAGE.glob("*.md")):
            if older and time.time() - p.stat().st_mtime < older * 60:
                continue
            head, _ = read(p)
            if head and head.get("slug") in used:
                # 둘이 같은 주소를 골랐소 — 뒤에 온 글에 번호를 붙여 가릅니다
                fixed = "%s-%s" % (head["slug"], p.stem.lstrip("0"))
                src = p.read_text(encoding="utf-8")
                p.write_text(src.replace("slug: %s\n" % head["slug"], "slug: %s\n" % fixed, 1), encoding="utf-8")
                slugs[fixed] = 1
                slugs[head["slug"]] = 1
            if check_one(p, sent, slugs, titles):
                held += 1
                continue
            head, body = read(p)
            no += 1
            if group.get(p.stem, "").startswith("꿈/"):
                # 꿈 글 — content/dream. 번호 칸이 없소 (사주 계측과 나뉨)
                no -= 1
                text = "---\ntitle: %s\ndesc: %s\ndate: %s\nconcern: %s\nask: %s\n---\n%s" % (
                    head["title"], head["desc"], today, head["concern"], head["ask"], "\n" + body.lstrip("\n"))
                (DREAM / (head["slug"] + ".md")).write_text(text, encoding="utf-8", newline="\n")
            else:
                text = "---\nno: %d\ntitle: %s\ndesc: %s\ndate: %s\nconcern: %s\nask: %s\n---\n%s" % (
                    no, head["title"], head["desc"], today, head["concern"], head["ask"], "\n" + body.lstrip("\n"))
                (JOURNAL / (head["slug"] + ".md")).write_text(text, encoding="utf-8", newline="\n")
            used.add(head["slug"])
            p.rename(p.with_suffix(".done"))
            moved += 1
        print(json.dumps({"published": moved, "held": held, "last_no": no}))
    elif cmd == "move-dreams":
        # 사주 읽을거리에 잘못 들어간 꿈 글을 content/dream 으로 옮깁니다 (번호·topic 칸은 뗌).
        # 대상: topic: dream 이 적힌 글 · 파일 이름이 -dream-meaning 인 글
        import subprocess
        tracked = set(subprocess.run(["git", "ls-files", str(JOURNAL)], capture_output=True, text=True,
                                     cwd=ROOT).stdout.split())
        moved, bad = 0, []
        for p in sorted(JOURNAL.glob("*.md")):
            if p.name.startswith("_") or any(t.endswith("/" + p.name) for t in tracked):
                continue
            src = p.read_text(encoding="utf-8-sig")
            if not (re.search(r"(?m)^topic:\s*dream\s*$", src) or p.stem.endswith("-dream-meaning")):
                continue
            src = re.sub(r"(?m)^(no|topic):.*\n", "", src, count=2)
            slug = p.stem
            if (DREAM / (slug + ".md")).exists():
                slug = slug + "-2"
            (DREAM / (slug + ".md")).write_text(src, encoding="utf-8", newline="\n")
            p.unlink()
            moved += 1
            claims = dream_claims(src)
            if claims:
                bad.append((slug, claims[0][:80]))
        print(json.dumps({"moved": moved, "dream_claims": bad}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
