"""
결제 — docs/01 §5 · docs/11

    GET  /v1/pay/config    결제창에 필요한 공개 정보 (시크릿 키 제외)
    POST /v1/pay/tiers     목패 셋 — 값과 **이 명식으로 실제 열리는 자리 수**
    POST /v1/pay/prepare   주문 생성. 금액은 서버가 정한다.
    POST /v1/pay/confirm   승인 → 인장 지급 · 잠금 해제
    POST /v1/pay/refund    환불 (열람 전 전액 / 계산 오류 전액)

★ 하루 결제 2건 상한을 여기서 강제하오. (CLAUDE.md 절대 규칙 4)
★ 금액은 클라이언트가 보낸 값을 믿지 않고 서버가 티어에서 계산하오.
"""
from __future__ import annotations

import hashlib
import uuid
from datetime import date, datetime, timedelta, timezone
from typing import Optional

import logging

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field

import payments
import analytics
import store
import member_accounts as accounts
import throttle
from engine.relay import BREAKS
from schemas.api import Tier

log = logging.getLogger(__name__)

router = APIRouter(prefix="/v1/pay", tags=["pay"])

DAY = 86400

# 「한 달 듣기」가 며칠인가.
#
# ★ 이 값을 「달마다」로 팔면서 **끝나지 않던** 때가 있었습니다.
#   빌링키도 자동결제도 없이 9,900원을 한 번 받고 끝인데
#   entitled_tier 는 그 주문을 보고 **영원히** 스무 사람을 열어 줬습니다.
#   한 달치 값에 영구 이용권을 준 셈입니다.
#
# ★ 이제 자동결제가 붙었습니다 (routers/subscription.py).
#   주기는 **한 벌만** 둡니다 — 여기서 다시 적으면 서른 날과 스무아흐레가
#   갈립니다. 달삯을 사는 길도 여기가 아닙니다: 결제창이 아니라
#   카드 등록이라 `/v1/pay/sub/*` 로 갑니다.
from routers.subscription import PERIOD_DAYS as SUB_DAYS  # noqa: E402


def _user_key(session_id: str) -> str:
    return hashlib.sha256(session_id.encode()).hexdigest()[:16]


def _today() -> str:
    return date.today().isoformat()


def _purchases_today(session_id: str) -> int:
    return store.get_int(store.k_purchase_day(_user_key(session_id), _today()))


class PrepareRequest(BaseModel):
    analytics_sid: Optional[str] = Field(default=None, pattern=r"^[A-Za-z0-9_-]{16,64}$")
    session_id: str
    chart_id: str
    lens_id: str
    tier: Tier
    concern: str = "love"
    # Optional catalog product. The server resolves its authoritative price.
    product_id: Optional[str] = None


class PrepareResponse(BaseModel):
    order_id: str
    amount: int
    tier: str
    client_key: Optional[str]
    enabled: bool
    # ★ 토스에 보낼 손님 열쇠. 화면이 지어내지 않고 이걸 그대로 씁니다 —
    #   세션 아이디를 날것으로 PG 에 보내던 자리입니다 (payments.customer_key).
    customer_key: str
    refund_notice: str
    # ★ 같은 약속을 이 집의 말로. 결제 버튼 바로 위에 놓입니다.
    refund_say: str
    purchases_today: int
    per_day_limit: int


class ConfirmRequest(BaseModel):
    session_id: str
    order_id: str
    payment_key: str = Field(min_length=1)


class RefundRequest(BaseModel):
    session_id: Optional[str] = None
    order_id: str
    reason: str = Field(min_length=2, max_length=200)
    opened: bool = False          # 열람 후면 청약철회 제한
    calc_error: bool = False      # 계산 오류로 확인된 건은 항상 전액 환불


@router.get("/config")
def get_config() -> dict:
    return payments.client_config()


# ══════════════════════════════════════════════════════════
# 목패 셋 — 무엇을 얼마에 파는가
# ══════════════════════════════════════════════════════════
#
# ★ 화면이 값과 분량을 제 손으로 적고 있었습니다.
#   apps/web/lib/store.ts 의 TIERS 가 "평생운 18컷 · 25페이지" 라고
#   적어 두었는데, 실제로 나오는 것은 11~12컷 · 6탭이었습니다.
#   값도 마찬가지로 카드와 결제가 서로 달랐습니다.
#
#   이제 **서버가 세어서 내려보냅니다.** 화면은 받아 적기만 합니다.
#   리포트를 만드는 그 함수로 세므로 어긋날 수가 없습니다.
class TiersRequest(BaseModel):
    session_id: str = ''
    chart_id: str
    lens_id: str
    concern: str = "love"
    axis4: Optional[str] = None
    only_one: bool = False
    extras: Optional[dict] = None


# 목패 이름·설명은 payments.py 에 한 벌만 둡니다. 값 바로 옆에 있어야
# 이름만 고치고 값을 안 고치는 일이 안 생깁니다.
TIER_NAME = payments.TIER_NAME
TIER_NOTE = payments.TIER_NOTE

# 한 컷을 읽는 데 걸리는 시간. 한글 산문 기준으로 잡았습니다.
# 분량을 '컷' 이라는 우리 말로만 적으면 손님은 그게 얼마인지 모릅니다.
CHARS_PER_MINUTE = 550


def _plain_len(html: str) -> int:
    import re
    return len(re.sub(r"<[^>]+>", "", html or "").strip())


def _measure(rep: dict) -> tuple:
    """(컷 수, 글자 수). 서버가 세오 — 화면이 적지 않소."""
    return len(rep["cuts"]), sum(_plain_len(c["html"]) for c in rep["cuts"])


@router.post("/tiers")
def get_tiers(req: TiersRequest) -> dict:
    """
    이 사람이 티어마다 **실제로** 무엇을 받는가.

    부풀리지도 줄이지도 않소 — build_report 로 세어서 그대로 내오.

    ★ `all` · `sub` 은 이 캐릭터 몫만 세면 안 되오.
      그 둘은 **스무 사람을 전부** 여오. 한 사람 몫(18컷)만 적어 두면
      9,900원짜리 달삯과 견줄 때 같은 것으로 보이오. 실제로 여는 것을
      세서 적소 — 스무 사람 합계이오.
    """
    from engine import lens as lens_mod
    from engine.features import Features
    from functools import partial
    from engine.authored_reading import build
    build_report = partial(build, catalogue_only=True)
    from routers.chart import load_features

    from routers.specialties import require_specialty
    require_specialty(req.lens_id,req.concern)
    f = Features(**load_features(req.chart_id))
    released = [l["id"] for l in lens_mod.released() if lens_mod.covers(l["id"], req.concern)]
    free_ids = {c["id"] for c in build_report(
        f, req.chart_id, req.lens_id, "free", req.concern, req.axis4, extras=req.extras)["cuts"]}

    # ★ 달삯은 **열려 있을 때만** 목패에 세웁니다.
    #   자동결제는 토스와 따로 계약해야 열립니다. 계약 전에도 목패는
    #   그대로 서 있어서, 손님이 「한 달 듣기」를 고르면 `sub/prepare`
    #   가 503 을 내는 **막다른 길**이 됐습니다. 고르게 해 놓고 못 파는
    #   것은 진열이 아니라 미끼입니다 — 못 여는 목패는 안 내놓습니다.
    on_sale = (("one", "all", "sub") if not payments.subscriptions_problem()
               else ("one", "all"))
    if req.only_one:
        on_sale = ("one",)
    out = []
    sells = int(lens_mod.get(req.lens_id).get("price") or 0) > 0
    for tier in (on_sale if sells else ()):
        try:
            import referrals
            quote = referrals.quote(payments.price_of(tier, req.lens_id), tier, req.session_id)
            price = quote['price']
        except payments.PaymentError:
            continue                      # 값 없는 캐릭터의 '이 자리 하나'

        rep = build_report(f, req.chart_id, req.lens_id, tier, req.concern,
                           req.axis4, extras=req.extras)
        cuts, chars = _measure(rep)
        needs_extra_input = bool(rep.get("needs_input"))
        required_inputs = {rep["needs_input"]} if rep.get("needs_input") else set()
        lenses = 1
        # 열리는 자리의 이름. 목패에 적으면 손님이 무엇을 사는지 압니다.
        opens = [c["title"] for c in rep["cuts"] if c["id"] not in free_ids]

        if tier in ("all", "sub"):
            # 스무 사람 전부를 실제로 세어 합칩니다.
            cuts = chars = 0
            for lid in released:
                r = build_report(f, req.chart_id, lid, tier, req.concern,
                                 req.axis4, extras=req.extras)
                c, ch = _measure(r)
                cuts += c
                chars += ch
                needs_extra_input = needs_extra_input or bool(r.get("needs_input"))
                if r.get("needs_input"):
                    required_inputs.add(r["needs_input"])
            lenses = len(released)

        out.append({
            "id": tier,
            "name": TIER_NAME[tier],
            "price": price,
            "base_price": quote['base_price'],
            "promotion": quote['promotion'],
            "referral": quote.get('referral'),
            # ★ 이제 「달마다」입니다 — 자동결제를 붙였습니다
            #   (routers/subscription.py). 목패가 실제로 일어나는 일을
            #   적어야 하므로, 여기 참·거짓이 그 자리와 한 벌입니다.
            "per_month": tier == "sub",
            "days": SUB_DAYS if tier == "sub" else None,
            "forever": tier in ("one", "all"),
            "note": TIER_NOTE[tier],
            # 달삯은 사는 길이 다릅니다 — 결제창이 아니라 카드 등록입니다.
            "flow": "billing" if tier == "sub" else "payment",
            # ★ 센 것을 그대로. 사람마다 다릅니다.
            "cuts": cuts,
            "chars": chars,
            "minutes": round(chars / CHARS_PER_MINUTE),
            "lenses": lenses,
            "locked": len(rep["locked"]) if tier == "one" else 0,
            "opens": opens,
            "needs_extra_input": needs_extra_input,
            "required_inputs": sorted(required_inputs),
        })
    return {"tiers": out, "lens_id": req.lens_id,
            "refund_notice": payments.REFUND_NOTICE,
            "refund_say": payments.REFUND_SAY}


@router.post("/prepare", response_model=PrepareResponse)
def prepare(req: PrepareRequest) -> PrepareResponse:
    from routers.specialties import require_specialty
    if not req.product_id:
        require_specialty(req.lens_id,req.concern)
    # ★ 달삯은 이 길로 못 갑니다.
    #   여기는 결제창(한 번 긁기)의 자리입니다. 달삯을 여기로 받으면
    #   14,900원을 **한 번만** 받고 자격은 서른 날 뒤 조용히 끊깁니다 —
    #   손님은 「달마다」라 적힌 목패를 보고 눌렀는데요. 카드 등록으로
    #   보냅니다.
    if req.tier == "sub":
        raise HTTPException(
            status_code=409,
            detail="달삯은 카드를 걸어 두고 듣는 자리요. 그 길로 가시오.",
            headers={"X-Next": "/v1/pay/sub/prepare"})

    limit = BREAKS()["per_day_purchase"]
    used = _purchases_today(req.session_id)
    if used >= limit:
        # 브레이크. 우회 파라미터를 만들지 마세요.
        raise HTTPException(
            status_code=429,
            detail="하루에 %d건까지만 받소. 내일 다시 오시오." % limit)

    # ★ 값은 캐릭터마다 다릅니다 — 카드에 보인 값이 그대로 청구됩니다.
    try:
        import referrals
        if req.product_id:
            from fortune_products import get_offer
            product = get_offer(req.product_id)
            if product is None:
                raise HTTPException(status_code=422, detail="상품을 찾을 수 없습니다.")
            # Product prices are server-owned; never trust the browser amount.
            price = int(product['price'] if isinstance(product, dict) else product.price)
            quote = {"base_price": price, "price": price,
                     "promotion": None, "referral": None, "tier": "fortune"}
            amount = price
        else:
            quote = referrals.quote(payments.price_of(req.tier, req.lens_id), req.tier, req.session_id)
            amount = quote['price']
    except payments.PaymentError as e:
        raise HTTPException(status_code=422, detail=str(e))
    resumed = None if req.product_id else referrals.pending(req.session_id, req.chart_id, req.lens_id, req.tier)
    if resumed:
        oid, existing = resumed
        cfg = payments.client_config()
        return PrepareResponse(order_id=oid, amount=existing['amount'], tier=req.tier,
            client_key=cfg['client_key'], enabled=cfg['enabled'], customer_key=payments.customer_key(req.session_id),
            refund_notice=cfg['refund_notice'], refund_say=payments.REFUND_SAY,
            purchases_today=used, per_day_limit=limit)
    order_id = "sjd_" + uuid.uuid4().hex[:20]
    referrals.reserve(req.session_id, order_id, quote)
    store.set_json("order:" + order_id, {
        "session_id": req.session_id, "chart_id": req.chart_id,
        "lens_id": req.lens_id, "tier": req.tier, "concern": req.concern,
        "product_id": req.product_id,
        "amount": amount, "status": "pending", "payment_key": None,
        "price_quote": quote,
        "analytics_sid": req.analytics_sid,
        # ★ 만든 때를 적습니다. 안 적으면 「값만 매기고 안 치른 주문」이
        #   언제 것인지 몰라, 주인 화면이 방금 것과 사흘 묵은 것을
        #   같은 줄에 놓습니다 (routers/admin._trouble).
        "created_at": datetime.now(timezone.utc).isoformat(),
    }, ttl=DAY)

    cfg = payments.client_config()
    return PrepareResponse(
        order_id=order_id, amount=amount, tier=req.tier,
        client_key=cfg["client_key"], enabled=cfg["enabled"],
        customer_key=payments.customer_key(req.session_id),
        refund_notice=cfg["refund_notice"],
        refund_say=payments.REFUND_SAY,
        purchases_today=used, per_day_limit=limit)


def _paid_response(order: dict, already: bool = False) -> dict:
    return {"ok": True, "already": already, "tier": order["tier"],
            "unlocked": order.get("unlocked", []), "seal": order.get("lens_id"),
            "refund_notice": payments.REFUND_NOTICE, "granted": _granted(order)}


def _settle_paid(order_id: str, order: dict, payment_key: str, check) -> dict:
    """Recoverable settlement journal. Indexes are sets; counter has a receipt."""
    check()
    now = datetime.now(timezone.utc)
    unlocked = (["fortune:" + order["product_id"]] if order.get("product_id")
                else payments.unlocks_for(order["tier"], order.get("lens_id")))
    order.update(status="settling", payment_key=payment_key,
                 unlocked=unlocked,
                 paid_at=order.get("paid_at") or now.isoformat())
    order["expires_at"] = ((now + timedelta(days=SUB_DAYS)).isoformat()
                            if order["tier"] == "sub" else None)
    store.set_json("order:" + order_id, order)
    sid = order["session_id"]
    okey = "orders:" + sid
    orders = store.get_json(okey) or []
    if order_id not in orders:
        store.set_json(okey, [*orders, order_id])
    seals_key = "seals:" + _user_key(sid)
    seals = store.get_json(seals_key) or []
    if order.get("lens_id") and order["lens_id"] not in seals:
        store.set_json(seals_key, [*seals, order["lens_id"]])
    paid_day = datetime.fromisoformat(order["paid_at"]).astimezone().date().isoformat()
    store.increment_once("purchase-counted:" + order_id,
                         store.k_purchase_day(_user_key(sid), paid_day), DAY)
    check()
    order["status"] = "paid"
    store.set_json("order:" + order_id, order)
    import referrals
    referrals.settle(order_id, order)
    # An optional public notice must never interfere with a settled purchase.
    try:
        import activity
        activity.record_purchase(order_id, order)
    except Exception:
        pass
    if order.get("analytics_sid"):
        analytics.record([{"name": "payment_approved", "screen": "d3",
                           "sid": order["analytics_sid"], "n": order["amount"]}], server=True)
    return order


@router.post("/confirm")
def confirm(req: ConfirmRequest) -> dict:
    initial = store.get_json("order:" + req.order_id)
    if not initial:
        raise HTTPException(status_code=404, detail="모르는 주문이오.")
    if initial.get("session_id") != req.session_id:
        raise HTTPException(status_code=403, detail="이 주문을 확인할 권한이 없소.")
    try:
        with store.payment_lease(req.session_id) as check:
            order = store.get_json("order:" + req.order_id)
            if order["status"] == "paid":
                already = True
            else:
                already = False
                if order["status"] not in ("pending", "settling"):
                    raise HTTPException(status_code=409, detail="취소되거나 종료된 주문은 다시 승인할 수 없소.")
                limit = BREAKS()["per_day_purchase"]
                # A persisted settlement has already charged; finish its grant even at the limit.
                if order["status"] != "settling" and _purchases_today(req.session_id) >= limit:
                    raise HTTPException(status_code=429, detail="하루에 %d건까지만 받소." % limit)
                try:
                    result = payments.confirm(req.payment_key, req.order_id, order["amount"])
                except payments.PaymentsDisabled as e:
                    raise HTTPException(status_code=503, detail=str(e))
                except payments.PaymentError as e:
                    raise HTTPException(status_code=402, detail=str(e))
                if result.status not in payments.PAID_STATES or result.amount != order["amount"] or result.order_id != req.order_id:
                    raise HTTPException(status_code=409, detail="승인 결과를 확인 중이오. 결제 내역을 확인해 주시오.")
                order = _settle_paid(req.order_id, order, result.pg_tid, check)
    except store.LeaseBusy as e:
        raise HTTPException(status_code=409, detail=str(e))
    return _paid_response(order, already)


def _granted(order: dict) -> dict:
    """이 결제로 실제로 열린 것. 세어서 내오 — 부풀리지 않소."""
    from engine import lens as lens_mod
    from engine.features import Features
    from functools import partial
    from engine.authored_reading import build
    build_report = partial(build, catalogue_only=True)
    from routers.chart import load_features

    tier, lens_id = order["tier"], order.get("lens_id")
    if order.get("product_id"):
        from fortune_products import get_offer
        product = get_offer(order["product_id"])
        return {"counted": True, "product_id": order["product_id"],
                "tier_name": (product.get("name") if isinstance(product, dict) else product.name) if product else order["product_id"],
                "amount": order.get("amount", 0), "lenses": 1}
    try:
        f = Features(**load_features(order["chart_id"]))
    except Exception:
        # 명식 캐시가 지워졌으면 세지 않습니다. 지어내지 않습니다.
        return {"counted": False}

    ids = ([l["id"] for l in lens_mod.released()]
           if tier in ("all", "sub") else [lens_id])
    cuts = chars = 0
    for lid in ids:
        if not lid:
            continue
        try:
            r = build_report(f, order["chart_id"], lid, tier,
                             order.get("concern", "love"))
        except Exception:
            continue
        c, ch = _measure(r)
        cuts += c
        chars += ch
    return {
        "counted": True,
        "cuts": cuts,
        "chars": chars,
        "minutes": round(chars / CHARS_PER_MINUTE),
        "lenses": len(ids),
        "tier_name": TIER_NAME.get(tier, tier),
    }


# ══════════════════════════════════════════════════════════
# 웹훅 — 결제 상태가 바뀌었다는 **알림**
# ══════════════════════════════════════════════════════════
#
# ★ 본문을 믿지 않습니다.
#   토스 웹훅에는 서명 헤더가 문서화돼 있지 않습니다. 그러면 본문만
#   보고는 그게 토스가 보낸 것인지 알 수 없습니다 — 주소만 알면 누구나
#   "이 주문 결제됐다" 고 POST 할 수 있습니다. 무료로 스무 사람을 여는
#   요청 한 줄이 됩니다.
#
#   그래서 웹훅은 **깨우는 종**으로만 씁니다. 무엇이 참인지는 우리가
#   시크릿 키로 토스에 되물어 정합니다(payments.lookup_by_order).
#   화면이 보낸 tier 를 안 믿는 것과 같은 이유입니다.
#
# ★ 무엇을 위해 붙였나
#   가상계좌 입금(DEPOSIT_CALLBACK)과 **PG 쪽에서 일어난 취소**를
#   우리가 알 길이 없었습니다. 토스 관리자 화면에서 취소해도 이쪽은
#   계속 열려 있었습니다.
#
# ★ 10초 안에 200 을 줘야 합니다. 안 주면 토스가 7번 다시 보냅니다
#   (1·4·16·64·256·1024·4096분). 그래서 못 알아들은 것도 200 입니다 —
#   재시도로 풀릴 문제가 아니면 다시 받아도 같습니다.
@router.get("/webhook")
def webhook_check() -> dict:
    """
    이 자리가 맞는지 눈으로 보는 곳.

    ★ 토스 개발자센터에 주소를 넣기 전에 사람이 브라우저로 열어 보오.
      그런데 POST 만 열려 있어서 「Method Not Allowed」 만 떴소.
      맞게 넣은 건지 틀리게 넣은 건지 알 수가 없소.

    ★ 여기서 아무 일도 하지 않소. 상태를 바꾸지 않고, 무엇이
      들어왔는지도 안 보오. **주소가 살아 있다는 것만** 알리오.
    """
    return {
        "ok": True,
        "say": "여기가 맞소. 토스는 POST 로 두드리시오.",
        "accepts": "POST",
        "note": ("본문은 믿지 않소 — 받으면 시크릿 키로 토스에 되물어 "
                 "확인하오. 서명 헤더가 문서에 없어서요."),
    }


@router.post("/webhook")
async def webhook(request: Request) -> dict:
    try:
        body = await request.json()
    except Exception:
        return {"ok": True, "ignored": "본문을 읽지 못했소"}

    order_id = (body or {}).get("data", {}).get("orderId") or (body or {}).get("orderId")
    if not order_id:
        return {"ok": True, "ignored": "주문번호가 없소"}

    order = store.get_json("order:" + str(order_id))
    if not order:
        return {"ok": True, "ignored": "모르는 주문이오"}

    # ★ 여기가 요점입니다 — 본문이 아니라 토스에게 묻습니다.
    try:
        real = payments.lookup_by_order(str(order_id))
    except payments.PaymentError as e:
        log.warning("webhook lookup 실패 %s: %s", order_id, e)
        # 우리 쪽 사정이면 다시 받아 볼 값이 있습니다.
        raise HTTPException(status_code=503, detail="확인하지 못했소.")

    try:
        with store.payment_lease(order["session_id"]) as check:
            order = store.get_json("order:" + str(order_id))
            status = real.get("status")
            if real.get("orderId") not in (None, str(order_id)):
                raise HTTPException(status_code=409, detail="주문 확인 결과가 일치하지 않소.")
            if status in payments.DEAD_STATES or (status == "PARTIAL_CANCELED" and not real.get("balanceAmount")):
                check()
                order.update(status="canceled", unlocked=[], pg_status=status)
                store.set_json("order:" + str(order_id), order)
                return {"ok": True, "applied": "canceled"}
            if status in payments.PAID_STATES and order.get("status") in ("pending", "settling"):
                if int(real.get("totalAmount") or 0) != order["amount"]:
                    raise HTTPException(status_code=409, detail="주문 금액과 승인 금액이 다르오.")
                _settle_paid(str(order_id), order, real.get("paymentKey"), check)
                return {"ok": True, "applied": "paid"}
            return {"ok": True, "applied": "none", "status": status}
    except store.LeaseBusy as e:
        raise HTTPException(status_code=503, detail=str(e))


# ══════════════════════════════════════════════════════════
# 자격 복구 — 산 것을 잃지 않게
# ══════════════════════════════════════════════════════════
#
# ★ 로그인이 없습니다. 자격이 localStorage 난수(session_id)에 매여
#   있어서, 손님이 브라우저 데이터를 지우거나 기기를 바꾸면 **치른 값을
#   통째로 잃었습니다.** 24,900원짜리를요. 되찾아 줄 길조차 없었습니다.
#
# ★ 주문번호는 결제 영수증과 승인 문자에 남습니다. 그걸로 되찾습니다.
#   그리고 여기서도 **토스에 되물어** 실제로 치러진 주문인지 봅니다 —
#   주문번호를 아무렇게나 넣어 보는 길을 막습니다.
class RestoreRequest(BaseModel):
    session_id: str = Field(min_length=8, max_length=64)
    order_id: str = Field(min_length=4, max_length=64)


# 되찾기를 한 세션이 얼마나 두드릴 수 있는가.
#   기기를 바꾼 사람은 번호를 **보고** 칩니다. 몇 번이면 됩니다.
#   찍어 보는 사람에게는 한 시간에 스무 번이 벽입니다.
RESTORE_TRIES = 20
RESTORE_WINDOW = 3600


def _restore_throttle(session_id: str) -> None:
    try:
        throttle.check("restore", session_id,
                       limit=RESTORE_TRIES, window=RESTORE_WINDOW,
                       say="되찾기를 너무 자주 시도하셨소. 한 시간 뒤에 다시 해 보시오.")
    except throttle.TooMany as e:
        raise HTTPException(status_code=429, detail=str(e))


@router.post("/restore")
def restore(req: RestoreRequest) -> dict:
    # ★ 계정이 없는 집에서 **자격을 넘겨주는 유일한 문**입니다.
    #   주인 문은 진작 5분 열 번으로 막고 있었는데 여기는 아무나
    #   몇 번이든 두드릴 수 있었습니다 (§21 brute force).
    _restore_throttle(req.session_id)
    order = store.get_json("order:" + req.order_id)
    if not order:
        raise HTTPException(status_code=404, detail="그런 주문번호가 없소.")

    if order.get("status") != "paid":
        # 치르지 않은 주문으로는 못 엽니다.
        try:
            real = payments.lookup_by_order(req.order_id)
        except payments.PaymentError:
            raise HTTPException(status_code=409, detail="아직 치러지지 않은 주문이오.")
        if real.get("status") not in payments.PAID_STATES:
            raise HTTPException(status_code=409, detail="아직 치러지지 않은 주문이오.")

    okey = "orders:" + req.session_id
    orders = store.get_json(okey) or []
    if req.order_id not in orders:
        orders.append(req.order_id)
        store.set_json(okey, orders)

    # 인장도 같이 되돌려 줍니다.
    if order.get("lens_id"):
        skey = "seals:" + _user_key(req.session_id)
        seals = store.get_json(skey) or []
        if order["lens_id"] not in seals:
            seals.append(order["lens_id"])
            store.set_json(skey, seals, ttl=365 * DAY)

    return {"ok": True, "tier": order["tier"], "lens_id": order.get("lens_id"),
            "expires_at": order.get("expires_at"),
            "say": "찾았소. 치르신 자리를 되돌려 놓았소."}


@router.post("/refund")
def refund(req: RefundRequest) -> dict:
    initial = store.get_json("order:" + req.order_id)
    if not initial:
        raise HTTPException(status_code=404, detail="모르는 주문이오.")
    if not req.session_id or (initial.get("session_id") != req.session_id and
            req.order_id not in (store.get_json("orders:" + req.session_id) or [])):
        raise HTTPException(status_code=403, detail="이 주문의 구매자만 환불을 요청할 수 있소.")
    try:
        with store.payment_lease(initial["session_id"]) as check:
            if (store.get_json("order:" + req.order_id) or {}).get("session_id") != initial["session_id"]:
                raise HTTPException(status_code=409, detail="다른 기기에서 구매를 복원했소. 내역을 새로 확인한 뒤 다시 요청해 주시오.")
            return _refund_locked(req, check)
    except store.LeaseBusy as e:
        raise HTTPException(status_code=409, detail=str(e))


def _refund_locked(req: RefundRequest, check) -> dict:
    order = store.get_json("order:" + req.order_id)
    if not order:
        raise HTTPException(status_code=404, detail="모르는 주문이오.")
    if order.get("reissued_from"):
        raise HTTPException(status_code=409, detail="추가 결제 없이 재발행된 리포트이오. 원래 주문의 환불 내역을 확인해 주시오.")
    if order["status"] == "refunded":
        _stop_refunded_subscription(order, req.order_id)
        issued = _reissue_refunded(order, req.order_id, req.session_id)
        return {"ok": True, "already": True, "status": "refunded", "reissue": bool(issued), "reissue_order_id": issued}
    if order["status"] != "paid":
        raise HTTPException(status_code=409, detail="결제된 주문이 아니오.")

    # docs/11 — 열람 후에는 청약철회 제한. 다만 계산 오류는 언제나 전액 환불.
    if req.calc_error and not order.get("calc_error_verified"):
        store.set_json("refund-review:" + req.order_id, {
            "order_id": req.order_id, "reason": req.reason,
            "session_id": req.session_id, "status": "pending",
            "requested_at": datetime.now(timezone.utc).isoformat()})
        return {"ok": True, "status": "review_requested", "say": "계산 오류 확인 요청을 접수했소. 확인 후 처리하오."}
    if order.get("opened_at") and not order.get("calc_error_verified"):
        raise HTTPException(
            status_code=409,
            detail=("이미 열람하신 리포트는 청약철회가 제한되오. "
                    "계산이 틀린 것이 확인되면 전액 환불해 드리오."))

    try:
        payments.cancel(order["payment_key"], req.reason)
    except payments.PaymentsDisabled as e:
        raise HTTPException(status_code=503, detail=str(e))
    except payments.PaymentError as e:
        raise HTTPException(status_code=402, detail=str(e))

    check()
    order.update(status="refunded", unlocked=[], refunded_at=datetime.now(timezone.utc).isoformat())
    # 환불된 주문도 지우지 않습니다 — 무엇을 돌려줬는지 남아야 합니다.
    store.set_json("order:" + req.order_id, order)
    # ★ 환불도 **셉니다.**
    #   `payment_refunded` 가 화이트리스트에 진작 있었는데 **아무도
    #   쏘지 않고 있었습니다.** 승인만 세고 환불을 안 세면, 주인
    #   화면의 매출은 총액만 맞고 「얼마가 돌아갔나」 는 장부를 훑어야
    #   압니다. 들어온 것과 나간 것은 같은 자에 올라야 합니다.
    if order.get("analytics_sid"):
        # 화면 이름은 화이트리스트입니다 — `f2` 는 거기 없고 `me` 가
        # 그 자리입니다. 없는 이름을 쓰면 서버가 조용히 버립니다.
        analytics.record([{"name": "payment_refunded", "screen": "me",
                           "sid": order["analytics_sid"],
                           "n": int(order.get("amount") or 0)}], server=True)
    _stop_refunded_subscription(order, req.order_id)
    issued = _reissue_refunded(order, req.order_id, req.session_id)
    return {"ok": True, "status": "refunded",
            "reissue": bool(issued), "reissue_order_id": issued}


def _reissue_refunded(order: dict, order_id: str, session_id: str) -> str | None:
    """Idempotent complimentary access; never registers or renews a card."""
    if not order.get("calc_error_verified"):
        return None
    oid = order_id + ".reissue"
    if not store.get_json("order:" + oid):
        row = {k: order[k] for k in ("tier", "lens_id", "chart_id", "expires_at") if k in order}
        row.update(session_id=order["session_id"], status="paid", amount=0,
                   reissued_from=order_id, paid_at=datetime.now(timezone.utc).isoformat(),
                   opened_at=None)
        store.set_json("order:" + oid, row)
    for sid in {session_id, order["session_id"]}:
        key = "orders:" + sid
        orders = store.get_json(key) or []
        if oid not in orders:
            orders.append(oid)
        store.set_json(key, orders)
    return oid


def _stop_refunded_subscription(order: dict, order_id: str) -> None:
    """A refunded current period must not keep charging the registered card."""
    if order.get("tier") != "sub":
        return
    from routers import subscription
    sub = subscription._load(order["session_id"])
    if sub and (sub.get("orders") or [None])[-1] == order_id:
        sub["ending"] = True
        subscription.retire(sub)


@router.get("/history")
def history(session_id: str) -> dict:
    rows = []
    # 값을 치른 난수와 지금 로그인한 난수는 다를 수 있습니다 — 이 집은
    # 선결제가 먼저요. 계정에 묶인 난수를 다 봅니다.
    for oid in dict.fromkeys(o for sid in accounts.sessions(session_id)
                             for o in (store.get_json("orders:" + sid) or [])):
        order = store.get_json("order:" + oid)
        if not order: continue
        review = store.get_json("refund-review:" + oid) or {}
        rows.append({"order_id":oid, **{k:order.get(k) for k in
            ("amount","tier","lens_id","status","paid_at","opened_at","refunded_at","reissued_from")},
            "review_status": review.get("status"), "review_note": review.get("note")})
    return {"orders":rows}


@router.get("/order/{order_id}")
def get_order(order_id: str, session_id: str) -> dict:
    """
    이 주문이 어떻게 됐는가. ★ **산 사람만** 봅니다.

    ★ 전에는 주문번호만 알면 누구나 값·상품·상태를 봤습니다.
      내부 키(session_id·chart_id·payment_key)는 가렸으니 괜찮다고
      여겼는데, 가린 것이 아니라 **덜 흘린 것**이었습니다. 얼마를
      치렀고 무엇을 샀는지는 그 사람의 일입니다.

      주문번호는 화면 주소에 실려 다닙니다
      (`/pay?step=d2&toss=ok&order=…`). 주소는 방문기록·리퍼러·
      로그에 남으므로, 그것 하나로 열리는 문을 두면 안 됩니다.
      `confirm` 이 남의 세션을 403 으로 막는 것과 같은 규칙입니다.
    """
    order = store.get_json("order:" + order_id)
    if not order:
        raise HTTPException(status_code=404, detail="모르는 주문이오.")
    # 회원이면 계정에 묶인 난수가 여럿이오 (선결제하고 나중에 로그인).
    mine = accounts.sessions(session_id)
    if order.get("session_id") not in mine and order_id not in [
            o for sid in mine for o in (store.get_json("orders:" + sid) or [])]:
        # ★ 404 가 아니라 403 입니다. 404 로 내면 「없는 번호」와
        #   「남의 번호」가 갈려서, 번호를 넣어 보는 것만으로 어느 것이
        #   진짜인지 알아낼 수 있습니다.
        raise HTTPException(status_code=403, detail="이 주문은 산 사람만 볼 수 있소.")
    # 내부 키는 내려보내지 않는다
    return {k: v for k, v in order.items() if k in {"amount", "tier", "status", "paid_at", "expires_at", "lens_id"}}


# ══════════════════════════════════════════════════════════
# 엿보기 — 목패를 고른 뒤, 값을 치르기 전
# ══════════════════════════════════════════════════════════
class PeekRequest(BaseModel):
    extras: Optional[dict] = None
    chart_id: str
    lens_id: str
    tier: str
    concern: str = "love"
    axis4: Optional[str] = None


@router.post("/peek")
def peek(req: PeekRequest) -> dict:
    """
    이 목패가 여는 자리들 — **물음과 가려진 답.**

    ★ 블러가 아니오

      글을 내려보내고 CSS 로 흐리면 개발자도구에서 그대로 읽히오.
      여기서는 앞머리만 진짜로 보내고 **뒤는 서버에 남기오.** 화면은
      길이만큼 흐린 칸을 그리오 — 벗겨도 나올 게 없소.
      (docs/02 §7 · 이 집의 절대 규칙)

    ★ 근거는 안 가리오

      무엇을 보고 한 말인지는 값을 치르기 전에도 보여 주오.
      가리는 것은 **답**이지 근거가 아니오.

    ★ 지어낸 압박은 없소

      남은 시간도 남은 자리도 없소. 궁금함은 그 사람의 여덟
      글자에서 나와야지 시계에서 나오면 안 되오 (CLAUDE.md 규칙 4).
    """
    from engine import lens as lens_mod
    from engine.features import Features
    from engine import authored_reading as author
    from routers.chart import load_features

    from routers.specialties import require_specialty
    require_specialty(req.lens_id,req.concern)
    if req.tier not in TIER_NAME:
        raise HTTPException(status_code=422, detail="모르는 목패요.")

    f = Features(**load_features(req.chart_id))
    # 「이 자리 하나」는 그 사람만, 나머지는 스무 사람을 엽니다.
    if req.tier == "one":
        lens_ids = [req.lens_id]
    else:
        released = [l["id"] for l in lens_mod.released() if lens_mod.covers(l["id"],req.concern)]
        # 고른 사람을 맨 앞에 둡니다 — 방금 그 사람 얘기를 듣고 왔습니다.
        lens_ids = ([req.lens_id] +
                    [i for i in released if i != req.lens_id])[:6]

    if not author.enabled():
        raise HTTPException(503, "맞춤 풀이 서버가 준비되지 않았습니다.")
    import httpx
    rows=[]
    for lid in lens_ids[:3]:
        args=(f,req.chart_id,lid,req.tier,req.concern,req.axis4)
        catalogue=author.build(*args, extras=req.extras, catalogue_only=True)
        cut=next((c for c in catalogue["cuts"] if c["id"]=="concern_pattern"),None)
        if not cut:continue
        try:
            from engine import probe
            extras=req.extras or {}
            title,paragraphs=author.compose(f,lid,req.concern,extras.get("topic"),
                                           cut["title"],req.tier,mbti=req.axis4,chapter_id=cut["id"],
                                           revised=bool(probe.turn_key(f,extras.get("probe"))),preview=True)
        except (ValueError,KeyError,httpx.HTTPError) as exc:
            raise HTTPException(503,"미리보기를 준비하지 못했습니다.") from exc
        text=" ".join(paragraphs)
        head=paragraphs[2] if len(paragraphs)>=6 else paragraphs[0][:140]
        rows.append(dict(lens_id=lid,lens_name=catalogue["lens"]["name"],ask=title,head=head,
                         reader_head=head,mask=len(text)-len(head),chars=len(text),source=cut["source"]))
    return {
        "tier": req.tier,
        "tier_name": TIER_NAME[req.tier],
        "lenses": len(lens_ids),
        "rows": rows,
        # 가려 둔 글자를 다 더하면 얼마인가. 지어낸 수가 아니라 센 것입니다.
        "hidden": sum(r["mask"] for r in rows),
    }
