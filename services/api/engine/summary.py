"""
종합 분석지 — 다 읽고 나서 한 장으로 받아보는 것.

★ 여기서도 새 점사 문장을 지어내지 않습니다.
  뱅크·신살표·Feature 에서만 조립합니다.

★ 공유용 payload 에는 **생년월일시·도시·보정 시각을 넣지 않습니다.**
  여덟 글자는 넣되(사주 문화상 명식 공유는 통상적), 그 외 개인정보는
  링크를 받은 사람에게 넘어가지 않습니다. (docs/11 §10)
"""
from __future__ import annotations

from typing import Optional

from . import bank as bank_mod
from . import guard
from . import lens as lens_mod
from . import rarity as rarity_mod
from . import terms as terms_mod
from .bank import element_word, josa
from .constants import ELEMENT_OF_GAN

ILGAN_ONE = {
    "甲": "방향을 정하면 되돌리지 않는 사람",
    "乙": "막히면 돌아서라도 끝내 올라가는 사람",
    "丙": "숨기려 해도 겉으로 다 드러나는 사람",
    "丁": "넓게보다 깊게 비추는 사람",
    "戊": "먼저 나서지 않고 끝까지 남는 사람",
    "己": "맡으면 결국 자라게 하는 사람",
    "庚": "이도 저도 아닌 걸 못 견디는 사람",
    "辛": "남들이 넘기는 1mm가 보이는 사람",
    "壬": "움직이고 있을 때 가장 자기다운 사람",
    "癸": "모르는 새 스며들어 곁에 와 있는 사람",
}
ILGAN_NAME = {
    "甲": "거목의 수호기사", "乙": "덩굴의 책사", "丙": "태양의 성기사",
    "丁": "촛불의 마도사", "戊": "산의 방패병", "己": "대지의 정원사",
    "庚": "강철의 검사", "辛": "보석 세공사", "壬": "대양의 항해자",
    "癸": "빗물의 점성술사",
}


def headline(f) -> str:
    """한 줄 정의 — 카드 맨 위에 박히는 문장."""
    return ILGAN_ONE[f.day_gan]


def name_word(f) -> str:
    """
    훅 3단이 건네는 **이름** 한 마디. 카드의 주인공입니다.

    ★ 사람이 가장 오래 기억하는 한 줄이고, 남에게 옮길 때도 이 말이
      옮겨집니다. 훅과 카드가 **다른 이름**을 쓰면 안 되므로 여기서
      새로 만들지 않고 같은 표를 봅니다.
    """
    B = bank_mod.bank()
    return B["NAME2"].get(f.weak_el, {}).get(f.flow) or B["NAMEW"][f.weak_el]


def rarity_bit(f, reveal: str = "full") -> dict:
    """
    카드에 박을 희소도. 세는 값이라 지어낸 것이 아닙니다.

    ★ light 에는 일주 글자를 담지 않습니다. 여덟 글자를 감추기로 한
      공유에서 일주만 흘리면 감춘 뜻이 반쯤 없어집니다.
    """
    r = rarity_mod.look(f)
    out = {"words": r["words"], "band": r["band"], "sample": r["sample"]}
    if reveal == "full":
        out["ilju"] = {"gz": r["ilju"]["gz"], "words": r["ilju"]["words"]}
    return out


def three_lines(f, concern: str) -> list:
    """
    공유용 핵심 3줄. 뱅크에서 그대로 가져온다.
      ① 무엇이 없는가        RESULT[약오행]
      ② 힘이 어디로 나가는가   FLOW[흐름]
      ③ 그래서 붙는 이름      NAME2[약오행][흐름]
    """
    from .reading_context import ReadingContext
    from .concern_reading import insight,LIMITS
    from .plain_reading import text
    ctx=ReadingContext(f,'pungun',concern)
    from .reading_intent import meaning,closing
    return [text(value,concern,f.sex) for value in (insight(ctx)['headline'],meaning(ctx),closing(ctx))]


def _sec(sid, title, source, html):
    return {"id": sid, "title": title, "source": source,
            "html": guard.enforce(html, {"summary": sid})}


def build_summary(chart, f, concern="love", axis4=None, lens_id="pungun", display_name="", topic=None):
    from .summary_current import build
    return build(chart,f,concern,axis4,lens_id,display_name,topic)


def _caveats(f) -> list:
    """
    분석지 아래에 붙는 단서. 이걸 숨기면 '맞히는 집' 이 됩니다.
    """
    out = []
    if not f.hour_known:
        out.append("태어난 시각을 몰라 세 기둥으로 셈했소. 시각을 알면 결과가 달라지오.")
    if f.top_ten_god_tied:
        out.append("가장 많은 십신이 둘 이상 개수가 같았소. "
                   "그중 태어난 달의 아랫글자와 이어진 것을 골랐소.")
    if len(f.weak_els) > 1:
        out.append("가장 약한 것이 둘이오 — %s."
                   % " · ".join(element_word(x) for x in f.weak_els))
    if f.correction.get("boundary_note"):
        out.append(f.correction["boundary_note"])
    out.append("이 글은 옛날부터 내려온 사주 풀이로 그대를 돌아보라고 쓴 것이오. "
               "앞으로 무엇이 일어난다고 말하지 않소.")
    return out


def share_payload(summary: dict, reveal: str = "full") -> dict:
    """
    공유 링크에 담을 것.

    reveal="full"  여덟 글자 + 해석 전부
    reveal="light" 일간과 핵심 3줄만

    ★ 어느 쪽이든 생년월일시·도시·보정 시각은 담지 않습니다.
      링크를 받은 사람이 원본 생일을 알 수 없어야 합니다.
    """
    from .concern_reading import VERSION
    base = {
        "reading_version": VERSION,
        "speech_version": summary.get("speech_version"),
        "headline": summary["headline"],
        # ★ 이름과 셈한 수는 light 에도 담습니다. 이 둘이 없으면 카드가
        #   '내 이야기' 가 아니라 그냥 사주 소개가 됩니다.
        "name_word": summary["name_word"],
        "rarity": {k: v for k, v in summary["rarity"].items()
                   if reveal == "full" or k != "ilju"},
        "three_lines": summary["three_lines"],
        "day_gan": summary["day_gan"],
        "ilgan_name": summary["ilgan_name"],
        "element": summary["element"],
        "strength": summary["strength"],
        "flow": summary["flow"],
        "weak_el": summary["weak_el"],
        "yongsin": summary["yongsin"],
        "lens": summary["lens"],
        "name": summary["name"],
        "reveal": reveal,
        "caveats": summary["caveats"],
    }
    if reveal == "full":
        base["pillars"] = summary["pillars"]
        base["hour_known"] = summary["hour_known"]
        base["sinsal"] = summary["sinsal"]
        # The private chart section contains the entered city and clock times.
        # Calculated pillars already have their own explicit sharing field.
        base["sections"] = [dict(s) for s in summary["sections"] if s['id']!='pillars']
    return base
