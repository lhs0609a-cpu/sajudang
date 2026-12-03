"""
Feature Store — 모든 해석의 원천. docs/05_계산엔진_사양서.md §3~§8

여기서 나온 값만 문장엔진·렌즈·릴레이가 사용합니다.
계산에 없는 값을 해석 단계에서 지어내지 않기 위한 경계선입니다.

★ hour_known=False 이면 시주를 집계에서 완전히 제외합니다.
  오행·십신·일지충 판정을 3주로만 수행합니다.
"""
from __future__ import annotations

from dataclasses import dataclass, field, asdict
from datetime import date
from typing import Optional

from . import sinsal as sinsal_mod
from .calendar import Chart, Daeun, daeun_periods
from .constants import (
    CHUNG, HAP, ELEMENTS, GENERATES, GENERATED_BY, CONTROLS, CONTROLLED_BY,
    ELEMENT_OF_GAN, HIDDEN, TEN_GODS, TEN_GOD_GROUP, FLOWS,
    STRENGTH_DEUK_RYEONG, STRENGTH_DEUK_JI, STRENGTH_RATIO_BASE,
    STRENGTH_STRONG_AT, STRENGTH_WEAK_AT, FLOW_BIGYEOP_MARGIN,
    element_of, ten_god,
)


@dataclass
class Features:
    # ── 명식 ──
    pillars: list                    # [{"gan","ji","label","gz"}]
    day_gan: str
    day_ji: str
    hour_known: bool
    sex: str
    saju_year: int
    # ★ 세운 — **그 해**의 두 글자 (2026-09-10)
    #
    #   시간 축이 하루(일진)와 십 년(대운) 둘뿐이었습니다. 그 사이
    #   **한 해**가 비어 있었습니다 — `terms` 에 「세운 = 그 해의
    #   기운」이 정의돼 있고 근거 줄에도 찍히는데 세우는 자리가
    #   없었습니다. `saju_year` 는 **태어난 해**지 올해가 아닙니다.
    #
    #   해가 바뀌는 자리는 설이 아니라 **입춘**입니다. 그래서
    #   `solar_terms.saju_year_of` 를 그대로 씁니다 — 명식의 년주를
    #   세우는 그 식이오. 두 벌로 두면 한쪽만 고쳤을 때 어긋납니다.
    year_gz: str          # 올해의 두 글자 (예: 丙午)
    year_ten_god: str     # 그 해 천간이 나에게 무슨 자리인가
    year_num: int         # 입춘으로 가른 올해
    # ★ 양력 생년 — 대운 나이를 **해로** 바꿀 때 쓰는 기준 (2026-09-10)
    #
    #   `age` 와 대운 `start_age` 는 둘 다 **양력 해**로 셉니다
    #   (`올해 - 태어난 해`). 그런데 그 나이를 해로 바꿀 때
    #   `saju_year + 나이` 를 쓰고 있었습니다 — saju_year 는 **입춘**
    #   기준이라 1월·2월 초생은 한 해 앞입니다. 그래서 그 사람들에게
    #   「2062년에 드오」 (바른 해 2063) 가 나갔습니다.
    #
    #   `_birth_year` 도우미는 이미 있었는데 **한 번도 안 쓰였습니다.**
    birth_year: int

    # ── 오행·강약 ──
    elements: dict                   # {"목":..,"화":..,"토":..,"금":..,"수":..}
    strength: str                    # 신강 / 중화 / 신약
    strength_score: int
    deuk_ryeong: bool
    deuk_ji: bool
    yongsin: str

    # ── 십신 ──
    ten_gods: dict                   # 10종 카운트 (0 포함)
    top_ten_god: str
    top_ten_god_tied: bool           # 동률이었는가 (43% 가 동률 — 단정 금지)
    gwan: int
    jae: int
    sik: int
    bi: int
    inn: int

    # ── 파생 ──
    strong_el: str
    weak_el: str
    weak_els: list                   # 최약 오행이 동률이면 전부
    gap: float
    flow: str
    flow_el: str

    # ── 시간 ──
    age: int
    forward: bool                    # 대운 순행 여부 ★ 리포트가 이걸 씁니다
    daeun: list                      # [{"gz","gan","ji","start_age","ten_god"}]
    daeun_now: int
    daeun_started: bool              # 첫 대운에 들어갔는가
    daeun_ten_god: str
    daeun_start: float

    # ── 관계 ──
    ilji_chung: bool
    ilji_hap: list

    # ── 신살 · 궁위 ──
    sinsal: list                     # [{key,name,hanja,kind,at,target}]
    gongmang: str                    # 일주 순중공망 두 지지
    helpers: list                    # 길신이 앉은 자리 → 누가 돕는가
    ancestor: dict                   # 년주 = 조상 자리
    palaces: list                    # 네 기둥의 궁위

    # ── 투명성 ──
    correction: dict
    sun_signs: list = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


def _element_table(pillars) -> dict:
    """천간 1.0 + 지지 지장간(본기 1.0 / 중기 0.3 / 여기 0.2). docs/05 §3"""
    el = {k: 0.0 for k in ELEMENTS}
    for p in pillars:
        el[ELEMENT_OF_GAN[p.gan]] += 1.0
        for g, w in HIDDEN[p.ji]:
            el[ELEMENT_OF_GAN[g]] += w
    return {k: round(v, 1) for k, v in el.items()}


def _strength(el: dict, day_gan: str, month_ji: str, day_ji: str):
    """득령 · 득지 · 득세. docs/05 §4 — 임계값은 constants.py"""
    me = ELEMENT_OF_GAN[day_gan]
    helper = [me, GENERATED_BY[me]]                    # 비겁 + 인성
    deuk_ryeong = element_of(month_ji) in helper
    deuk_ji = element_of(day_ji) in helper
    total = sum(el.values()) or 1.0
    ratio = sum(el[k] for k in helper) / total
    score = ((STRENGTH_DEUK_RYEONG if deuk_ryeong else 0)
             + (STRENGTH_DEUK_JI if deuk_ji else 0)
             + round((ratio - STRENGTH_RATIO_BASE) * 100))
    if score >= STRENGTH_STRONG_AT:
        label = "신강"
    elif score <= STRENGTH_WEAK_AT:
        label = "신약"
    else:
        label = "중화"
    return label, int(score), deuk_ryeong, deuk_ji


def _yongsin(el: dict, day_gan: str, strength: str) -> str:
    """억부법. 조후용신은 1차 제외 (docs/05 §5)."""
    me = ELEMENT_OF_GAN[day_gan]
    if strength == "신강":
        cands = [CONTROLS[me],        # 재성 — 내가 극하는 것
                 GENERATES[me],       # 식상 — 설기
                 CONTROLLED_BY[me]]   # 관성 — 나를 극하는 것
    else:
        cands = [me, GENERATED_BY[me]]   # 비겁 + 인성
    return min(cands, key=lambda e: el[e])


def _ten_gods(pillars, day_gan: str):
    """
    천간(일간 제외) + 지지 본기. docs/05 §6
    4주면 3+4=7개, 3주면 2+3=5개.

    카운트와 함께 '등장 순서'도 돌려준다. 동률 처리에 쓴다.
    (10종 중 하나로 임의 고정하면 그 십신에 표본이 몰린다 —
     분포 검증에서 실제로 드러났던 문제.)
    """
    counts = {k: 0 for k in TEN_GODS}
    order = []

    def bump(g):
        name = ten_god(g, day_gan)
        counts[name] += 1
        if name not in order:
            order.append(name)

    for p in pillars:
        if p.label != "일주":
            bump(p.gan)
        bump(HIDDEN[p.ji][0][0])
    return counts, order


# 십신 묶음 → 오행 (일간 기준)
def _group_element(group: str, me: str) -> str:
    return {"비겁": me, "식상": GENERATES[me], "재성": CONTROLS[me],
            "관성": CONTROLLED_BY[me], "인성": GENERATED_BY[me]}[group]


def _pick_top_ten_god(counts, order, day_gan, month_ji, el):
    """
    주도 십신. 동률이 43% 나오므로 동률 처리가 결과를 좌우한다.

    동률이면 명리에서 힘의 근거가 되는 순서로 가른다.
      ① 월령(월지 본기)의 십신 — 월지가 가장 힘이 세다
      ② 그 십신이 딛는 오행의 수치가 큰 쪽
      ③ 그래도 같으면 명식에 먼저 나온 쪽 (년주 → 시주)

    동률이었는지는 `top_ten_god_tied` 로 함께 돌려준다.
    화면에서 단정적으로 쓰지 않기 위해서다.
    """
    mx = max(counts.values())
    winners = [k for k in order if counts[k] == mx]
    if len(winners) <= 1:
        return (winners[0] if winners else order[0]), False

    me = ELEMENT_OF_GAN[day_gan]

    # ① 월령
    wolryeong = ten_god(HIDDEN[month_ji][0][0], day_gan)
    if wolryeong in winners:
        return wolryeong, True

    # ② 딛는 오행이 강한 쪽
    def strength_of(name):
        return el.get(_group_element(TEN_GOD_GROUP[name], me), 0.0)

    best = max(strength_of(w) for w in winners)
    strongest = [w for w in winners if strength_of(w) == best]
    if len(strongest) == 1:
        return strongest[0], True

    # ③ 명식에 먼저 나온 쪽
    return strongest[0], True


def _weak_elements(el: dict):
    """가장 약한 오행. 동률이면 전부 돌려준다 (8.8% 가 동률)."""
    mn = min(el.values())
    tied = [k for k in ELEMENTS if el[k] == mn]
    return tied[0], tied


def _flow(el: dict, day_gan: str):
    """
    힘이 실제로 어디로 나가는가. docs/05 §8

    ★ 일간 오행을 rest 에서 반드시 뺀다. 빼지 않으면 신강 사주가
      전부 비겁으로 몰린다 (참조 구현체에서 실제로 났던 버그).
    """
    me = ELEMENT_OF_GAN[day_gan]
    rest = [k for k in el if k != me]
    sg = max(rest, key=lambda e: el[e])
    if el[me] - el[sg] >= FLOW_BIGYEOP_MARGIN:
        return "비겁", me
    if GENERATES[me] == sg:
        return "식상", sg
    if CONTROLS[me] == sg:
        return "재성", sg
    if CONTROLS[sg] == me:
        return "관성", sg
    return "인성", sg


def build_features(chart: Chart, as_of: Optional[date] = None) -> Features:
    as_of = as_of or date.today()

    # 계산에 쓰는 기둥 — 시각 미상이면 3주
    cp = chart.pillars
    day_gan, day_ji = chart.day_gan, chart.day_ji

    el = _element_table(cp)
    strength, score, dr, dj = _strength(
        el, day_gan, chart.month_pillar.ji, day_ji)
    yongsin = _yongsin(el, day_gan, strength)
    tg, tg_order = _ten_gods(cp, day_gan)

    strong_el = max(el, key=lambda e: el[e])
    weak_el, weak_els = _weak_elements(el)
    flow, flow_el = _flow(el, day_gan)

    top_ten_god, top_tied = _pick_top_ten_god(
        tg, tg_order, day_gan, chart.month_pillar.ji, el)

    # 대운 — 현재 구간. 나이는 연 나이(올해 - 태어난 해), 대운수와 같은 기준.
    age = as_of.year - _birth_year(chart)
    periods = chart.daeun
    if age >= periods[-1].start_age + 10:
        # Eight initial decades are a display default, not a lifetime limit.
        # Include both the actual current decade and the next one, and never
        # silently label an expired final row as current for older users.
        count = (age - periods[0].start_age)//10 + 2
        periods = daeun_periods(chart.month_pillar.gan, chart.month_pillar.ji,
                               chart.forward, periods[0].start_age, count)
    daeun_list = []
    for d in periods:
        daeun_list.append({
            "index": d.index, "gz": d.gz, "gan": d.gan, "ji": d.ji,
            "start_age": d.start_age,
            "ten_god": ten_god(d.gan, day_gan),
        })
    now = 0
    for i, d in enumerate(periods):
        if d.start_age <= age:
            now = i
    # 첫 대운에 아직 들어가지 않은 사람 — '지금 그 대운' 이라고 말하면 거짓말
    daeun_started = age >= chart.daeun[0].start_age

    # ── 세운 — 올해의 두 글자 ─────────────────────────────
    #
    # ★ 입춘으로 가릅니다. 설이 아닙니다.
    #   `as_of` 가 1월이나 2월 초면 **앞 해**가 올해입니다.
    #   명식의 년주를 세우는 그 식(`year_ganji`)을 그대로 씁니다.
    #   ★ `ipchun_utc` 는 **깬 시각(naive UTC)** 을 냅니다. tz 를 붙여
    #     넘기면 비교에서 터집니다 — `build_chart` 가 넘기는 것과 같은 꼴로.
    from datetime import datetime as _dt
    from . import solar_terms as _st
    from .calendar import year_ganji as _year_ganji
    _noon = _dt(as_of.year, as_of.month, as_of.day, 3, 0)   # 서울 정오 ≒ UTC 03:00
    year_num = _st.saju_year_of(_noon)
    ygan, yji = _year_ganji(year_num)

    # 일지 충·합 — 일주 자신은 제외
    others = [p.ji for p in cp if p.label != "일주"]
    ilji_chung = CHUNG[day_ji] in others
    ilji_hap = [j for j in others if HAP.get(day_ji) == j]

    feats = Features(
        pillars=[{"gan": p.gan, "ji": p.ji, "label": p.label, "gz": p.gz}
                 for p in cp],
        day_gan=day_gan, day_ji=day_ji,
        hour_known=chart.hour_known, sex=chart.sex,
        saju_year=chart.saju_year,
        year_gz=ygan + yji, year_ten_god=ten_god(ygan, day_gan),
        year_num=year_num, birth_year=_birth_year(chart),
        elements=el,
        strength=strength, strength_score=score,
        deuk_ryeong=dr, deuk_ji=dj,
        yongsin=yongsin,
        ten_gods=tg, top_ten_god=top_ten_god, top_ten_god_tied=top_tied,
        gwan=tg["정관"] + tg["편관"],
        jae=tg["정재"] + tg["편재"],
        sik=tg["식신"] + tg["상관"],
        bi=tg["비견"] + tg["겁재"],
        inn=tg["정인"] + tg["편인"],
        strong_el=strong_el, weak_el=weak_el, weak_els=weak_els,
        gap=round(el[strong_el] - el[weak_el], 1),
        flow=flow, flow_el=flow_el,
        age=age, forward=chart.forward,
        daeun=daeun_list, daeun_now=now, daeun_started=daeun_started,
        daeun_ten_god=daeun_list[now]["ten_god"],
        daeun_start=chart.daeun_start,
        ilji_chung=ilji_chung, ilji_hap=ilji_hap,
        sinsal=sinsal_mod.find(chart),
        gongmang=sinsal_mod.gongmang(day_gan, day_ji),
        helpers=[], ancestor={}, palaces=sinsal_mod.palaces(chart),
        correction=_correction_dict(chart), sun_signs=_st.sun_signs(chart.birth_year,chart.birth_instant_utc,chart.hour_known),
    )
    # 조상 해석은 용신을 쓰므로 Features 가 다 채워진 뒤에 붙인다
    feats.helpers = sinsal_mod.helpers(chart, feats)
    feats.ancestor = sinsal_mod.ancestor(chart, feats)
    return feats


def _birth_year(chart: Chart) -> int:
    """대운 나이 기준이 되는 출생 연도 (양력)."""
    return chart.birth_year


def _correction_dict(chart: Chart) -> dict:
    c = chart.correction
    return {
        "std_label": c.std_label, "std_deg": c.std_deg, "dst": c.dst,
        "city": c.city, "lon": c.lon, "lon_min": c.lon_min,
        "before": c.before, "after": c.after, "day_shift": c.day_shift,
        "zi_policy": c.zi_policy, "jieqi_basis": c.jieqi_basis,
        "jieqi_name": c.jieqi_name, "jieqi_at_kst": c.jieqi_at_kst,
        "hour_used": c.hour_used, "boundary_note": c.boundary_note,
    }
