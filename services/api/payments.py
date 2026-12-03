"""
토스페이먼츠 연동 — docs/01 §5 · docs/11 환불 정책

    TOSS_CLIENT_KEY=test_ck_...   (라이브는 live_ck_…)
    TOSS_SECRET_KEY=test_sk_...   (라이브는 live_sk_…)

★ 시크릿 키를 저장소 안 어떤 파일에도 적지 마세요. 환경변수로만 넣습니다.
  (운영은 `fly secrets set`. 적어 두면 구글 드라이브로 동기화됩니다.)
★ 키가 없거나 **두 짝이 안 맞으면** 결제를 거절합니다. 성공한 척하지 않습니다.
★ 하루 결제 2건 상한은 이 모듈에서 강제합니다. 우회 경로를 만들지 마세요.
  (CLAUDE.md 절대 규칙 4)

환불 정책 (docs/11)
    미열람        전액 환불
    열람 후        청약철회 제한 (사전 고지 필요)
    계산 오류 확인  전액 환불 + 재발행
"""
from __future__ import annotations

import base64
import hashlib
import logging
import os
from dataclasses import dataclass
from typing import Optional

import httpx

log = logging.getLogger("payments")

TOSS_CLIENT_KEY = os.getenv("TOSS_CLIENT_KEY", "").strip()
TOSS_SECRET_KEY = os.getenv("TOSS_SECRET_KEY", "").strip()
TOSS_BASE = "https://api.tosspayments.com/v1/payments"
# 자동결제(빌링) — 결제창과 **다른 주소**입니다.
TOSS_BILLING = "https://api.tosspayments.com/v1/billing"

# ── 키 두 짝이 서로 맞는지 뜰 때 본다 ──────────────────────────
#
# 토스는 연동 방식마다 키가 따로입니다.
#     live_ck_  / test_ck_    API 개별 연동 — 결제창 payment()   ← 우리 것
#     live_gck_ / test_gck_   결제위젯 연동 — widgets()
#
# 프론트(apps/web/lib/toss.ts)가 v2 SDK 의 payment() 를 부르므로
# **API 개별 연동 키(ck/sk)** 라야 합니다.
#
# ★ 왜 미리 보는가
#   위젯 키를 넣어도 결제창은 멀쩡히 뜹니다. 막히는 곳은 승인입니다 —
#   손님이 카드를 이미 긁은 뒤입니다. 돈은 물려 있고 리포트는 안 열립니다.
#   짝이 안 맞으면 아예 결제를 열지 않는 편이 낫습니다.

_KINDS = {"ck": ("client", "api"), "gck": ("client", "widget"),
          "sk": ("secret", "api"), "gsk": ("secret", "widget")}


def _read_key(key: str):
    """('live'|'test', 'client'|'secret', 'api'|'widget') 또는 None."""
    parts = key.split("_", 2)
    if len(parts) < 3:
        return None
    mode, kind = parts[0], parts[1]
    if mode not in ("live", "test") or kind not in _KINDS:
        return None
    role, family = _KINDS[kind]
    return mode, role, family


def check_keys(client: str, secret: str) -> Optional[str]:
    """못 쓸 조합이면 까닭을 돌려줍니다. 쓸 수 있으면 None.

    ★ 돌려주는 문장에 키를 절대 싣지 마세요. 로그와 /health 에 나갑니다.
    """
    if not secret:
        return "TOSS_SECRET_KEY 가 없습니다. 결제를 진행할 수 없습니다."
    if not client:
        return "TOSS_CLIENT_KEY 가 없습니다. 결제창을 띄울 수 없습니다."

    c, s = _read_key(client), _read_key(secret)
    if c is None:
        return "TOSS_CLIENT_KEY 의 형식을 모르겠습니다 (live_ck_… 라야 합니다)."
    if s is None:
        return "TOSS_SECRET_KEY 의 형식을 모르겠습니다 (live_sk_… 라야 합니다)."
    if c[1] != "client":
        return "TOSS_CLIENT_KEY 자리에 시크릿 키가 들어 있습니다. 두 값이 바뀌었습니다."
    if s[1] != "secret":
        return "TOSS_SECRET_KEY 자리에 클라이언트 키가 들어 있습니다. 두 값이 바뀌었습니다."
    if c[0] != s[0]:
        return ("키 두 짝의 모드가 다릅니다 — 클라이언트 %s · 시크릿 %s. "
                "한쪽만 라이브로 바꿔 두면 승인에서 막힙니다." % (c[0], s[0]))
    if c[2] != s[2]:
        return "클라이언트 키와 시크릿 키가 서로 다른 연동의 것입니다."
    if c[2] != "api":
        return ("결제위젯 연동 키(gck/gsk)입니다. 지금 프론트는 v2 SDK 의 "
                "payment() — 결제창을 씁니다. API 개별 연동 키(ck/sk)를 넣거나, "
                "프론트를 widgets() 로 바꾸세요.")
    return None


DISABLED_REASON = check_keys(TOSS_CLIENT_KEY, TOSS_SECRET_KEY)
ENABLED = DISABLED_REASON is None
LIVE = ENABLED and TOSS_SECRET_KEY.startswith("live_")

if DISABLED_REASON and (TOSS_CLIENT_KEY or TOSS_SECRET_KEY):
    # 키를 넣었는데 안 켜졌다면 조용히 넘기면 안 됩니다.
    log.error("결제를 켜지 않았습니다 — %s", DISABLED_REASON)
elif LIVE:
    log.warning("토스 라이브 키입니다. 이제부터 실제로 돈이 오갑니다.")

# ── 값 ────────────────────────────────────────────────────
#
# ★ 값이 두 벌이었습니다.
#   릴레이 카드는 seed/lenses.json 의 **캐릭터 값**(4,900~19,900원)을
#   보여 주는데, 실제로 청구되는 것은 여기 티어 값이었습니다. 스무
#   캐릭터의 값이 **한 번도 청구되지 않았습니다.** 4,900원으로 보고 누른
#   사람에게 19,900원이 찍히는 경로가 열려 있었습니다.
#
#   이제 **보이는 값이 청구되는 값**입니다.
#     one  '이 자리 하나' — 그 캐릭터를 듣는 값. 캐릭터마다 다릅니다.
#     all  '여덟 글자 전부' — 전 영역을 여는 값. 하나로 둡니다.
#     sub  '스무 사람 모두' — 달마다. 하나로 둡니다.
#
#   one 을 캐릭터 값으로 받으려면 **비싼 캐릭터가 실제로 더 줘야** 합니다.
#   그 배분은 engine/lens_cuts.py 의 관점 컷이 맡고,
#   tests/test_lens_cuts.py 가 값 순서를 지킵니다.
#
# ★ 그런데 값이 **서로를 잡아먹고 있었습니다.**
#   `all` 이 19,900원이었는데 가장 비싼 캐릭터도 19,900원이었습니다.
#   풍운도령에서는 「이 자리 하나」와 「여덟 글자 전부」가 값도 컷 수도
#   똑같았습니다 — 같은 상품이 두 장 놓여 있던 것입니다.
#   그리고 `sub`(9,900원/월)이 `all` 과 여는 것이 글자 그대로 같아서,
#   첫 달만 보면 `all` 은 **두 배 값에 같은 것**이었습니다.
#
#   두 가지를 고쳤습니다.
#     ① `all` 을 가장 비싼 캐릭터보다 **위로** 올립니다. 그래야 세 목패에
#        순서가 생깁니다.  one(4,900~19,900) < all(24,900)
#     ② `all` 과 `sub` 의 차이를 **내용이 아니라 기간**으로 말합니다.
#        둘은 같은 것을 엽니다 — 하나는 한 번 치르고 영구, 하나는 달마다.
#        목패가 그렇게 적어야 합니다 (routers/pay.TIER_NOTE).
#
#   ★ ①은 값을 올리는 결정입니다. 되돌리려면 이 상수 하나만 고치면
#     됩니다. 다만 되돌릴 때는 `one` 의 최고가도 같이 내려야 합니다 —
#     tests/test_pay.py 의 지배 검사가 그걸 셉니다.
#
# ══════════════════════════════════════════════════════════
# 2026-09-07 · 세 목패를 다시 세웠습니다
# ══════════════════════════════════════════════════════════
#
#   이 자리 하나   9,900원 바닥 (9,900 · 12,900 · 15,900 · 19,900)
#   스무 사람 전부  99,000원   ← 9,900 × 20 = 198,000 의 **반값**
#   한 달 듣기     14,900원/월 자동갱신
#
# ★ `all` 을 왜 99,000 으로 두는가
#   전에는 24,900원이었습니다. 한 사람 값(19,900)보다 5,000원 더 얹으면
#   스무 사람이 열렸습니다 — 두 번째 캐릭터를 사려는 사람은 무조건
#   `all` 이 이득이라, 「이 자리 하나」가 **한 번 이상 안 팔리는** 값이었습니다.
#   이제 「9,900 × 20 에서 반값」입니다. 열 사람 값에 스무 사람이오.
#
# ★ `sub` 을 왜 `one` 위에 두는가
#   달삯이 9,900원이면 「이 자리 하나」와 **글자 그대로 같은 값**입니다.
#   같은 값에 한 명과 스무 명이 놓이면 한 명은 아무도 안 고릅니다.
#   달삯은 한 사람 반 값 — 넓이를 사는 값입니다. 깊이(대운 맵 · 성향
#   대조)는 여전히 안 열립니다. 그게 `one` 과 `all` 의 몫입니다.
#
# ★ 되돌리려면 이 두 숫자와 seed/lenses.json 의 캐릭터 값을 **함께**
#   고치세요. 한쪽만 고치면 tests/test_pay.py 의 지배 검사가 잡습니다.
TIER_PRICE = {"all": 99000, "sub": 14900}
FLAT_TIERS = frozenset(TIER_PRICE)

# 티어가 여는 컷 (engine/report.py 의 min_level 과 짝을 맞춘다)
# ══════════════════════════════════════════════════════════
# 목패 이름 — ★ 한 벌만 둡니다
# ══════════════════════════════════════════════════════════
#
# ★ 이름이 두 곳에 있었습니다.
#   `routers/pay.py` 가 목패 이름을 들고 있었고, 페이월 화면
#   (`report/[id]` c4) 이 **제 손으로 다시 적고** 있었습니다.
#   `all` 을 "여덟 글자 전부" 에서 "스무 사람 전부" 로 고쳤을 때
#   화면 쪽은 안 따라와서, 같은 상품을 두 화면이 다른 이름으로
#   부르고 있었습니다. seed/meta.json 의 값·분량을 지운 것과 같은
#   이유입니다 — 두 벌이 되면 어긋납니다.
#
#   값(TIER_PRICE)과 나란히 여기 둡니다. 화면은 받아 적기만 합니다.
TIER_NAME = {"one": "이 자리 하나", "all": "스무 사람 전부",
             "sub": "한 달 듣기"}

# 목패는 **무엇이 다른지**를 말해야 합니다.
#   전에는 `all` 이 "여덟 글자 전부 — 대운 맵과 성향 대조까지" 였습니다.
#   그런데 `all` 을 치르면 실제로는 **스무 사람이 전부** 열립니다
#   (routers/report.entitled_tier 가 모든 캐릭터에 rank 2 를 줍니다).
#   가진 것을 안 적고 있었습니다.
#
#   그리고 `all` 과 `sub` 은 여는 것이 같습니다. 그러니 목패는 그 둘을
#   **내용이 아니라 기간**으로 갈라 말합니다. 안 그러면 손님이 같은 것을
#   두 값에 놓고 고르게 됩니다.
# ★ 목패는 **실제로 일어나는 일**을 적어야 합니다.
#   한때 「달마다 듣기 · 언제든 그만둘 수 있소」라 적어 놓고 빌링키도
#   자동결제도 없던 적이 있습니다. 그래서 서른 날짜리로 정직하게
#   내려 적었습니다. 이제 자동결제를 붙였으니 다시 「달마다」입니다 —
#   **이번에는 실제로 그렇습니다.** 목패를 고칠 때는 코드가 먼저입니다.
TIER_NOTE = {
    "one": "선택한 상담자 한 명의 추가 풀이와 근거를 볼 수 있어요. 다른 상담자의 유료 풀이는 포함하지 않아요.",
    "all": "상담자 20명의 전체 풀이를 한 번 결제로 계속 볼 수 있어요.",
    "sub": "상담자 20명의 기본 풀이를 구독 기간 동안 볼 수 있어요. 30일마다 자동 결제되며 언제든 해지할 수 있어요.",
}

# ══════════════════════════════════════════════════════════
# 정기결제 고지 — 법이 요구하는 것 · docs/11 §5
# ══════════════════════════════════════════════════════════
#
# ★ 자동결제는 **한 번 누르면 계속 빠져나가는** 것입니다. 그래서
#   누르기 **전에** 네 가지를 다 말해야 합니다 —
#     얼마를 · 얼마마다 · 언제 처음 다시 · 어떻게 그만두는가
#   잔글씨에 묻으면 고지한 것이 아닙니다. 등록 버튼 **바로 위**입니다.
#
# ★ 그만두는 길은 시작한 길만큼 쉬워야 합니다. 그래서 해지는 화면의
#   버튼 하나입니다(POST /v1/pay/sub/cancel). 전화도 메일도 아닙니다.
SUB_TERMS = [
    "등록한 카드로 30일마다 {price}원이 자동 결제돼요.",
    "다음 결제일은 {next}이에요. 이후에는 30일마다 결제돼요.",
    "해지하면 다음 결제부터 중단돼요. 이미 결제한 이용 기간은 끝까지 이용할 수 있어요.",
    "「내 보관함」에서 구독 해지 버튼을 누르면 해지할 수 있어요.",
]

SUB_SAY = "해지하기 전까지 30일마다 자동 결제되는 정기 구독이에요."

# ★ `sub` 이 `all` 과 **글자 그대로 같은 목록**이었습니다.
#   그래서 9,900원/월이 24,900원을 통째로 덮었고, 그것만이 아니라
#   「이 자리 하나」까지 덮었습니다 — 스무 명 중 **열여섯 명**에서
#   더 싼 달삯이 더 많이 줬습니다. 풍운도령은 19,900원에 22컷 한 사람,
#   달삯은 9,900원에 374컷 스무 사람이었습니다.
#
#   셋을 **다른 축**으로 갈라 세웁니다.
#     one   깊이 — 그 사람 하나를, 값이 여는 층까지 (report.PRICE_RUNGS)
#     sub   넓이 — 스무 사람을, **기본 층만**. 달마다.
#     all   둘 다 — 스무 사람을 끝까지. 한 번 치르고 영구.
#
#   이제 값을 치를 이유가 셋 다 다릅니다. 달삯을 아무리 오래 내도
#   대운 맵과 성향 대조는 안 열립니다 — 그건 깊이를 산 사람의 몫입니다.
TIER_UNLOCKS = {
    "one": ["daeun_now", "yongsin"],
    "all": ["daeun_now", "yongsin", "daeun_map", "axis"],
    "sub": ["daeun_now", "yongsin"],
}


def unlocks_for(tier: str, lens_id: Optional[str] = None) -> list:
    """
    이 결제가 실제로 연 컷.

    ★ 「이 자리 하나」는 캐릭터 값으로 받으므로 **값이 층을 엽니다.**
      표를 여기 또 적지 않고 engine/report.PRICE_RUNGS 를 그대로 봅니다 —
      값이 두 벌이 되면 어긋납니다. 화면이 보는 것과 청구가 보는 것은
      한 표라야 합니다.
    """
    base = list(TIER_UNLOCKS.get(tier, []))
    if tier != "one" or not lens_id:
        return base
    from engine import report as report_mod
    for cid in sorted(report_mod.rungs_at(price_of(tier, lens_id))):
        if cid not in base:
            base.append(cid)
    return base

REFUND_NOTICE = (
    "디지털 콘텐츠 특성상 열람한 리포트는 청약철회가 제한되오. "
    "열람 전에는 전액 환불되며, 계산 오류가 확인되면 전액 환불 후 재발행하오."
)

# ★ 같은 약속을 이 집의 말로 한 번 더 합니다.
#
#   위 고지는 법이 요구하는 문장이라 결제 화면 아래 잔글씨로 갑니다.
#   그런데 그 안에 **점집이 하지 않는 약속**이 하나 들어 있습니다 —
#   "계산 오류가 확인되면 전액 환불 후 재발행".
#   이 집의 포지션을 값으로 증명하는 문장인데 회색 글씨에 묻혀
#   아무도 안 읽고 있었습니다. 결제 버튼 **바로 위**에 이걸 놓습니다.
#
#   무엇을 보증하고 무엇을 보증하지 않는지가 한 문장에 다 들어갑니다.
REFUND_SAY = (
    "생년월일 계산에 오류가 확인되면 환불하고 다시 계산해 드려요. "
    "해석이 경험과 맞는지와 계산 오류는 구분해서 확인해요."
)


class PaymentError(RuntimeError):
    pass


class PaymentsDisabled(PaymentError):
    """PG 키가 없음. 결제를 진행하지 않는다."""


@dataclass
class PaymentResult:
    ok: bool
    order_id: str
    amount: int
    pg_tid: Optional[str]
    status: str
    raw: dict


def _auth_header() -> dict:
    if not ENABLED:
        raise PaymentsDisabled(
            DISABLED_REASON or "결제를 진행할 수 없습니다.")
    token = base64.b64encode((TOSS_SECRET_KEY + ":").encode()).decode()
    return {"Authorization": "Basic " + token,
            "Content-Type": "application/json"}


def client_config() -> dict:
    """프론트가 결제창을 띄우는 데 필요한 것. 시크릿 키는 절대 내려보내지 않는다."""
    return {"enabled": ENABLED, "client_key": TOSS_CLIENT_KEY or None,
            "live": LIVE, "reason": DISABLED_REASON,
            "refund_notice": REFUND_NOTICE}


def customer_key(session_id: str) -> str:
    """
    토스에 보내는 손님 열쇠 — ★ 표를 **한 벌만** 둡니다.

    ★ 세션 아이디를 그대로 보내지 않습니다.
      그건 우리 쪽 **자격의 열쇠**입니다 — `orders:{sid}` 와
      `seals:{…}` 가 그 값으로 열립니다. 밖으로 나가면 그걸 쥔 쪽이
      값을 치른 사람 행세를 할 수 있습니다. 화면이 보낸 tier 를 안
      믿는 것과 같은 자리입니다.

    ★ 결제창과 카드 등록이 **같은 값**을 써야 합니다.
      토스 쪽에서 한 사람으로 이어지고, 카드가 겹쳐 등록되지 않습니다.
      전에는 구독만 해시하고 결제창(`openCheckout`)은 `s.sessionId` 를
      날것으로 보내고 있었습니다 — 같은 규칙이 한쪽에만 걸려 있었습니다.

    ★ 이 꼴을 바꾸지 마세요.
      이미 등록된 카드가 이 값으로 토스에 걸려 있습니다. 바꾸면 그
      카드를 못 긁습니다 (SUB_SECRET 을 바꾸면 안 되는 것과 같은 이유).
    """
    return "sjd_" + hashlib.sha256(
        ("customer:" + session_id).encode()).hexdigest()[:24]


def price_of(tier: str, lens_id: Optional[str] = None) -> int:
    """
    이 사람이 이 티어를 사면 얼마인가.

    ★ `one` 은 **캐릭터 값**입니다. 릴레이 카드에 붙는 값과 같아야 합니다 —
      화면이 보여 준 값과 청구되는 값이 다르면 그건 값이 아니라 미끼입니다.
    """
    if tier in FLAT_TIERS:
        return TIER_PRICE[tier]
    if tier != "one":
        raise PaymentError("값을 매기지 않은 티어입니다: %r" % (tier,))
    if not lens_id:
        raise PaymentError("'이 자리 하나' 는 캐릭터마다 값이 다릅니다. "
                           "lens_id 가 있어야 합니다.")
    from engine import lens as lens_mod
    try:
        price = int(lens_mod.get(lens_id)["price"])
    except lens_mod.LensError:
        raise PaymentError("모르는 캐릭터입니다: %r" % (lens_id,))
    if price <= 0:
        # 값 없는 캐릭터. 결제로 보내지 않습니다 — 강매가 됩니다.
        raise PaymentError("이 캐릭터는 값 없이 듣는 자리요.")
    return price


def confirm(payment_key: str, order_id: str, amount: int) -> PaymentResult:
    """
    결제 승인. 금액은 **서버가 계산한 값**을 보냅니다.
    클라이언트가 보낸 금액을 그대로 믿지 마세요.
    """
    headers = _auth_header()
    # The server creates a random order_id once. Retries reuse its idempotency key.
    headers["Idempotency-Key"] = "confirm-" + order_id
    try:
        res = httpx.post(TOSS_BASE + "/confirm", headers=headers,
                         json={"paymentKey": payment_key, "orderId": order_id, "amount": amount},
                         timeout=15.0)
        data = res.json()
    except (httpx.RequestError, ValueError):
        return _confirmed_from_lookup(payment_key, order_id, amount)
    if res.status_code != 200:
        if res.status_code >= 500 or data.get("code") in {"ALREADY_PROCESSED_PAYMENT", "IDEMPOTENT_REQUEST_PROCESSING"}:
            return _confirmed_from_lookup(payment_key, order_id, amount)
        raise PaymentError(data.get("message", "결제 승인에 실패했습니다."))
    return _verified_result(data, payment_key, order_id, amount)


def _verified_result(data: dict, payment_key: str, order_id: str, amount: int) -> PaymentResult:
    if (data.get("orderId") != order_id or data.get("paymentKey") != payment_key
            or data.get("totalAmount") != amount or data.get("status") not in PAID_STATES):
        raise PaymentError("결제 승인 상태를 확인 중이에요. 결제 내역을 확인해 주세요.")
    return PaymentResult(ok=True, order_id=order_id, amount=amount,
                         pg_tid=payment_key, status=data["status"], raw=data)


def _confirmed_from_lookup(payment_key: str, order_id: str, amount: int) -> PaymentResult:
    try:
        return _verified_result(lookup_by_order(order_id), payment_key, order_id, amount)
    except (httpx.RequestError, ValueError, PaymentError):
        raise PaymentError("결제 확인이 지연되고 있어요. 결제 내역 확인 후 다시 시도해 주세요.")


def lookup_by_order(order_id: str) -> dict:
    """
    이 주문이 토스 쪽에서 **실제로** 어떤 상태인가.

        GET /v1/payments/orders/{orderId}

    ★ 웹훅 본문을 믿지 않기 위한 자리입니다.
      토스 웹훅에는 서명 헤더가 문서화돼 있지 않습니다. 그러면 본문만
      보고는 그게 토스가 보낸 것인지 알 수 없습니다 — 주소만 알면
      누구나 "이 주문 결제됐다" 고 POST 할 수 있습니다.

      그래서 웹훅은 **알림으로만** 씁니다. 무엇이 참인지는 우리가
      시크릿 키로 토스에 되물어 정합니다. 이 집에서 클라이언트가 보낸
      tier 를 안 믿는 것과 같은 이유입니다.

    돌려주는 것: 토스 응답 그대로(dict). 못 물으면 PaymentError.
    """
    if not ENABLED:
        raise PaymentsDisabled(DISABLED_REASON or "결제가 꺼져 있습니다.")
    res = httpx.get(
        "%s/orders/%s" % (TOSS_BASE, order_id),
        headers=_auth_header(), timeout=10.0)
    data = res.json() if res.content else {}
    if res.status_code >= 400:
        log.warning("toss lookup 실패 %s %s", res.status_code, data)
        raise PaymentError(data.get("message") or "결제를 확인하지 못했습니다.")
    return data


# ══════════════════════════════════════════════════════════
# 자동결제 — 빌링키
# ══════════════════════════════════════════════════════════
#
# ★ 결제창과 **다른 물건**입니다.
#   결제창(payment())은 손님이 한 번 긁는 것이라, 끝나면 우리 손에
#   아무것도 안 남습니다. 자동결제는 카드를 등록해 **빌링키**를 받아
#   두고, 그 뒤로는 손님 없이 우리가 긁습니다.
#
#     ① 화면: requestBillingAuth({method:'CARD', customerKey, successUrl})
#     ② 토스가 successUrl 로 customerKey · authKey 를 돌려줌
#     ③ 서버: authKey → billingKey                (issue_billing_key)
#     ④ 서버: billingKey 로 달마다 청구            (charge_billing)
#
# ★ 빌링키는 **비밀번호가 아니라 열쇠**입니다.
#   이게 새면 그 카드로 반복해서 긁을 수 있습니다. 시크릿 키와 같은
#   무게로 다룹니다 —
#     · 어떤 응답에도 싣지 않습니다 (로그에도, /health 에도)
#     · 저장할 때 봉합니다 (seal). 열쇠는 SUB_SECRET 환경변수
#     · 라이브 키로 도는데 SUB_SECRET 이 없으면 **구독을 열지 않습니다**
#
# ★ 자동결제는 토스와 **따로 계약**해야 열립니다. 계약이 없으면
#   ③에서 거절당합니다 — 우리 코드가 아니라 계약 문제입니다.
SUB_SECRET = os.getenv("SUB_SECRET", "").strip()


def _box():
    """봉하는 상자. 없으면 None."""
    if not SUB_SECRET:
        return None
    try:
        from cryptography.fernet import Fernet
    except ImportError:
        return None
    import hashlib
    key = base64.urlsafe_b64encode(
        hashlib.sha256(SUB_SECRET.encode()).digest())
    return Fernet(key)


def sealing_problem() -> Optional[str]:
    """봉할 수 없으면 까닭. 봉할 수 있으면 None.

    ★ 라이브에서만 막습니다. 시험 키로 도는 개발·테스트에서는
      봉하지 않고 지나가되, 뜰 때 한 번 경고합니다. 라이브에서
      맨몸으로 저장하는 것은 카드 열쇠를 평문으로 두는 것입니다.
    """
    if _box() is not None:
        return None
    if not SUB_SECRET:
        return ("SUB_SECRET 이 없습니다. 카드 열쇠를 봉하지 못해 "
                "구독을 열 수 없습니다.")
    return ("cryptography 가 설치돼 있지 않습니다. 카드 열쇠를 봉하지 "
            "못해 구독을 열 수 없습니다.")


def subscriptions_problem() -> Optional[str]:
    """구독을 열 수 있는가. 못 열면 손님에게 보일 까닭."""
    if DISABLED_REASON:
        return DISABLED_REASON
    if LIVE:
        if os.getenv("TOSS_BILLING_APPROVED", "").lower() != "true":
            return "정기결제는 아직 이용할 수 없습니다."
        if sealing_problem():
            return "정기결제 설정을 확인하고 있습니다."
    return None


SUBSCRIPTIONS_ENABLED = subscriptions_problem() is None

if LIVE and sealing_problem():
    log.error("구독을 켜지 않았습니다 — %s", sealing_problem())
elif not LIVE and sealing_problem():
    log.warning("카드 열쇠를 봉하지 않고 저장합니다 (시험 키). "
                "라이브 전에 SUB_SECRET 을 넣으세요.")


def seal(text: str) -> str:
    """저장할 꼴로. 봉했으면 'v1:' 이 붙습니다."""
    box = _box()
    if box is None:
        return text
    return "v1:" + box.encrypt(text.encode()).decode()


def unseal(blob: str) -> str:
    """저장된 것을 다시 씁니다. 못 열면 PaymentError."""
    if not blob.startswith("v1:"):
        return blob                       # 봉하기 전에 저장된 것
    box = _box()
    if box is None:
        raise PaymentError("봉한 카드 열쇠를 열 수 없습니다 — "
                           "SUB_SECRET 이 그때와 다릅니다.")
    try:
        return box.decrypt(blob[3:].encode()).decode()
    except Exception:
        raise PaymentError("봉한 카드 열쇠를 열 수 없습니다 — "
                           "SUB_SECRET 이 그때와 다릅니다.")


def issue_billing_key(auth_key: str, customer_key: str) -> dict:
    """
    카드 등록 → 빌링키.

    돌려주는 것에 `billingKey` 와 카드 뒷자리가 들어 있습니다.
    **빌링키는 이 함수 밖으로 그대로 나가면 안 됩니다** — 봉해서
    저장하고, 화면에는 카드 뒷자리만 보냅니다.
    """
    res = httpx.post(
        TOSS_BILLING + "/authorizations/issue",
        headers=_auth_header(),
        json={"authKey": auth_key, "customerKey": customer_key},
        timeout=15.0)
    data = res.json() if res.content else {}
    if res.status_code != 200 or not data.get("billingKey"):
        # ★ 본문을 그대로 로그에 붓지 않습니다 — 실패 응답에도 카드
        #   정보가 섞여 옵니다. 코드와 메시지만 남깁니다.
        log.warning("빌링키 발급 실패 %s %s", res.status_code,
                    data.get("code"))
        raise PaymentError(
            data.get("message") or "카드를 등록하지 못했습니다.")
    return data


class BillingUncertain(PaymentError):
    """Provider outcome is unknown: retain the order and do not count a decline."""


def charge_billing(billing_key: str, customer_key: str, amount: int,
                   order_id: str, order_name: str) -> PaymentResult:
    headers = {**_auth_header(), "Idempotency-Key": "billing-" + order_id}
    try:
        res = httpx.post("%s/%s" % (TOSS_BILLING, billing_key), headers=headers,
            json={"customerKey": customer_key, "amount": amount,
                  "orderId": order_id, "orderName": order_name}, timeout=20.0)
        data = res.json() if res.content else {}
        if res.status_code == 200:
            if not data.get("paymentKey"):
                raise BillingUncertain("결제 결과를 확인 중입니다.")
            return _verified_result(data, data["paymentKey"], order_id, amount)
        if res.status_code < 500 and data.get("code") not in (
                "ALREADY_PROCESSED_PAYMENT", "IDEMPOTENT_REQUEST_PROCESSING"):
            raise PaymentError(data.get("message") or "자동결제가 승인되지 않았습니다.")
    except (httpx.RequestError, ValueError, BillingUncertain):
        pass
    try:
        data = lookup_by_order(order_id)
        if not data.get("paymentKey"):
            raise PaymentError("승인 키가 없습니다.")
        return _verified_result(data, data["paymentKey"], order_id, amount)
    except (httpx.RequestError, ValueError, PaymentError) as exc:
        raise BillingUncertain("자동결제 결과를 확인 중입니다. 같은 주문으로 다시 확인합니다.") from exc


# 토스가 알려 주는 결제 상태 (docs.tosspayments.com/reference)
#   READY · IN_PROGRESS · WAITING_FOR_DEPOSIT · DONE
#   CANCELED · PARTIAL_CANCELED · ABORTED · EXPIRED
PAID_STATES = {"DONE"}
DEAD_STATES = {"CANCELED", "ABORTED", "EXPIRED"}

# ══════════════════════════════════════════════════════════
# 우리 장부에 적는 상태 — **토스의 말과 다릅니다**
# ══════════════════════════════════════════════════════════
#
# ★ 여기서 매출이 통째로 사라지고 있었습니다 (2026-09-03).
#
#   주문에 적는 상태는 우리 말입니다 — `pending` → `paid` → `canceled`
#   (`routers/pay.py`). 그런데 주인 화면의 매출 셈(`routers/admin._sales`)이
#   토스의 말인 `PAID_STATES`(= {"DONE"})와 견주고 있었습니다.
#
#   두 어휘는 **한 번도 겹치지 않습니다.** 그래서 19,900원짜리를 치러도
#   주인 화면에는 「총 매출 0원 · 치른 건 0 · 환불 0 · 전환 0.0%」 이
#   떴습니다. 가게가 도는데 장부가 비어 있는 것입니다.
#
#   이름을 갈라 두고 한 자리에 적습니다. 장부를 세는 곳은 이걸 봅니다.
#   `tests/test_admin_sales.py` 가 둘이 다시 안 섞이게 지킵니다.
ORDER_PENDING = {"pending"}      # 주문만 만들고 아직 안 치른 것
ORDER_PAID = {"paid"}            # 치른 것
ORDER_DEAD = {"canceled", "refunded"}  # 취소와 환불을 모두 순매출에서 제외


def cancel(payment_key: str, reason: str,
           amount: Optional[int] = None) -> PaymentResult:
    """환불. amount 를 주면 부분 취소."""
    body: dict = {"cancelReason": reason}
    if amount is not None:
        body["cancelAmount"] = amount
    import hashlib
    request_key = hashlib.sha256((payment_key + ":" + str(amount or "full")).encode()).hexdigest()
    try:
        res = httpx.post(
            "%s/%s/cancel" % (TOSS_BASE, payment_key),
            headers={**_auth_header(), "Idempotency-Key":"refund-"+request_key},
            json=body, timeout=15.0)
        data = res.json()
    except (httpx.RequestError, ValueError) as e:
        # The provider may have canceled before the response was lost.
        try:
            lookup = httpx.get("%s/%s" % (TOSS_BASE, payment_key),headers=_auth_header(),timeout=10.0)
            data = lookup.json()
            if (lookup.status_code == 200 and amount is None and
                    data.get("paymentKey") == payment_key and data.get("status") == "CANCELED"):
                return PaymentResult(ok=True,order_id=data.get("orderId",""),amount=data.get("totalAmount",0),
                    pg_tid=payment_key,status="CANCELED",raw=data)
        except (httpx.RequestError, ValueError):
            pass
        raise PaymentError("환불 결과를 확인 중입니다. 같은 요청으로 다시 확인해 주세요.") from e
    if res.status_code != 200:
        log.warning("toss cancel 실패 %s %s", res.status_code, data)
        raise PaymentError(data.get("message", "환불에 실패했습니다."))
    if amount is None and data.get("status") != "CANCELED":
        raise PaymentError("전액 환불 상태를 확인하지 못했습니다.")
    return PaymentResult(
        ok=True, order_id=data.get("orderId", ""),
        amount=amount or data.get("totalAmount", 0),
        pg_tid=payment_key, status=data.get("status", "CANCELED"), raw=data)
