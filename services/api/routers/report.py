"""
POST /v1/report    — 리포트. tier 별 잠금 차등.
POST /v1/omnibus   — 스무 사람 종합. **값을 치른 사람만.**
"""
from pydantic import BaseModel, Field
from fastapi import APIRouter, HTTPException

from datetime import datetime, timezone

import adminview
import payments
import store
import member_accounts as accounts
from engine import extras as extras_mod
from engine import lens as lens_mod
from engine.features import Features
from engine.omnibus import build_omnibus
from engine import peek as peek_mod
from engine import topic as topic_mod
from engine import character_consultation as character_consultation_mod
from engine.report import build_report
from routers.chart import load_features
from schemas.api import ReportRequest, ReportResponse

router = APIRouter(prefix="/v1", tags=["report"])


@router.get("/report/topic/{concern}")
def topic_spec(concern: str, lens_id: str | None = None):
    """첫 진입에서 큰 고민을 실제 장면으로 좁히는 선택지."""
    spec = topic_mod.ask_spec(concern)
    if not spec:
        raise HTTPException(status_code=404, detail='이 고민의 세부 질문을 찾지 못했소.')
    if lens_id:
        try:
            lens_mod.get(lens_id)
        except lens_mod.LensError as e:
            raise HTTPException(status_code=404, detail=str(e))
        spec = character_consultation_mod.enrich_spec(spec, lens_id, concern)
    return spec


# ══════════════════════════════════════════════════════════
# 자격 — 이 사람이 실제로 무엇을 치렀는가
# ══════════════════════════════════════════════════════════
#
# ★ 여기가 비어 있었습니다.
#   `/v1/omnibus` 는 주문 기록을 보는데 **리포트 본체는 클라이언트가
#   보낸 tier 를 그대로 믿었습니다.** 값을 한 푼도 안 치른 요청에
#   `tier="one"` 을 실어 보내면 19컷 8,339자가 그대로 나갔습니다.
#   화면은 그 값을 localStorage 에서 읽어 보냅니다 — 브라우저에서
#   한 글자만 고치면 스무 캐릭터가 전부 열렸습니다.
#
# ★ 402 로 거절하지 않고 **치른 만큼으로 낮춰서** 내려보냅니다.
#   무료 구간은 누구에게나 보여야 하고, 무엇이 잠겼는지는 `locked` 가
#   제목과 근거로 말합니다. 빈 화면을 보이는 것이 가장 나쁩니다.
#   응답의 `tier` 는 **실제로 내려간 티어**입니다 — 화면이 그걸 보고
#   자기 기록을 고칠 수 있어야 합니다.
#
# ★ '이 자리 하나' 는 그 캐릭터에만 붙습니다.
#   풍운도령을 치르고 홍매파를 열 수는 없습니다. 캐릭터 값이 곧
#   「이 자리 하나」 값이기 때문입니다 (payments.price_of).
# ★ sub 이 all 과 같은 등급(2)이었습니다. 이제 sub 은 **넓이**만 팝니다 —
#   스무 사람을 기본 층으로. 깊이는 one 의 값 사다리와 all 의 몫입니다.
#
#   등급이 같아지면 구멍이 하나 생깁니다: 달삯을 낸 사람이 tier="one"
#   을 실어 보내면 등급 비교를 통과해 **그 캐릭터의 값 사다리까지**
#   열립니다. 아래 post_report 가 그 자리를 따로 막습니다.
TIER_RANK = {"free": 0, "one": 1, "sub": 1, "all": 2}


def _expired(order: dict) -> bool:
    """
    끝난 자격인가.

    ★ 「달마다」로 팔면서 **끝나지 않았습니다.** 빌링키도 자동결제도
      없어 9,900원을 한 번 받고 끝인데, 자격은 영원히 열려 있었습니다 —
      한 달치 값에 영구 이용권을 준 셈입니다.

    ★ 끝나는 때는 **적힌 날**로 판정합니다. 전에는 주문 레코드가
      30일 뒤 사라지면서 끝났는데, 그건 「영구」로 판 one·all 까지
      같이 지웠습니다. 사라져서 끝나는 것이 아니라 적힌 날에 끝납니다.
    """
    ends = order.get("expires_at")
    if not ends:
        return False                      # 영구 — one · all
    try:
        return datetime.fromisoformat(ends) <= datetime.now(timezone.utc)
    except ValueError:
        # 못 읽는 날짜면 **끝난 것으로 보지 않습니다.** 값을 치른
        # 사람에게서 우리 쪽 실수로 빼앗지 않습니다.
        return False


def _paid_orders(session_id: str | None):
    """이 세션이 치른 주문들. 클라이언트 말이 아니라 저장된 기록입니다.

    ★ 한 난수만 보면 **선결제한 손님이 값을 잃습니다.** 이 집은 값을
      먼저 치르고 나중에 들어오는 집이라, 치른 자리와 계정의 자리가
      다릅니다. 회원이면 그 계정에 묶인 난수를 다 봅니다
      (`member_accounts.sessions`). 비회원이면 묶음은 자기 하나요.
    """
    if not session_id:
        return
    seen: set[str] = set()
    for sid in accounts.sessions(session_id):
        for oid in store.get_json("orders:" + sid) or []:
            if oid in seen:
                continue
            seen.add(oid)
            o = store.get_json("order:" + oid)
            if o and o.get("status") == "paid" and not _expired(o):
                yield o


def entitled_tier(session_id: str | None, lens_id: str) -> str:
    """이 사람이 이 캐릭터에게서 실제로 열 수 있는 티어.

    ★ 주인 자리로 들어온 요청이면 다 엽니다. 주인은 파는 물건을 눈으로
      봐야 하는데 치른 주문이 없습니다 (`adminview`). 여는 근거는
      화면이 보낸 말이 아니라 **서버에서 맞은 쪽지**입니다.
    """
    if adminview.on():
        return "all"
    best = "free"
    for o in _paid_orders(session_id):
        t = o.get("tier")
        if t not in TIER_RANK:
            continue
        # '이 자리 하나' 는 치른 그 캐릭터에서만 열립니다.
        if t == "one" and o.get("lens_id") != lens_id:
            continue
        if TIER_RANK[t] > TIER_RANK[best]:
            best = t
    return best


def _granted_tier(req: ReportRequest) -> str:
    """
    **실제로 열어 줄 등급.** 부른 것이 아니라 치른 것이 정합니다.

    ★ 이 셈을 두 벌로 두지 마시오 (2026-09-28)

      읽는 글 v2 를 새 문(`/report/v2`)으로 내면서 이 자리를 옮겼습니다.
      전에는 `post_report` 안에 붙어 있었는데, 그대로 두고 새 문에서
      다시 적으면 **자격을 세는 자리가 둘**이 됩니다 — 이 집이 보관함
      에서 겪은 그 사고요(다섯 자리가 서로 달랐습니다). 한쪽만 고치면
      값을 안 치른 사람에게 본문이 나갑니다.

      그래서 두 문이 이 함수를 **나눠 씁니다.** 여기만 고치면 둘 다
      고쳐집니다.
    """
    # 클라이언트가 부른 티어와 치른 티어 중 **낮은 쪽**으로 냅니다.
    allowed = entitled_tier(req.session_id, req.lens_id)
    tier = req.tier if TIER_RANK[req.tier] <= TIER_RANK[allowed] else allowed

    # ★ 주인 자리는 **부른 것을 안 봅니다** — 다 폅니다.
    #
    #   낮은 쪽으로 내리는 규칙만 두면 주인에게는 아무것도 안 열립니다.
    #   화면이 보내는 tier 는 localStorage 에서 오는 값이라 주인 브라우저
    #   에서는 보통 "free" 이고, 그러면 자격이 all 이어도 free 가 나갑니다.
    #   무료 구간을 보려면 머리표에 `x-admin-view: guest` 를 실으시오.
    if adminview.on():
        return "all"

    # ★ 「이 자리 하나」는 등급이 같아도 **그 캐릭터를 치른 사람만**입니다.
    #   one 과 sub 이 같은 등급(1)이 되면서, 달삯만 낸 사람이 tier="one"
    #   을 실어 보내면 등급 비교를 그냥 통과합니다. 그러면 값 사다리
    #   (대운 맵 · 성향 대조)가 9,900원에 열립니다 — 깊이를 산 사람과
    #   같아집니다. 화면의 tier 는 localStorage 에서 오는 값입니다.
    if tier == "one" and allowed != "one":
        tier = allowed
    return tier


@router.post("/report", response_model=ReportResponse)
def post_report(req: ReportRequest) -> ReportResponse:
    raw = load_features(req.chart_id)
    try:
        lens_mod.get(req.lens_id)
    except lens_mod.LensError as e:
        raise HTTPException(status_code=404, detail=str(e))

    tier = _granted_tier(req)
    from routers.specialties import require_specialty
    require_specialty(req.lens_id,req.concern)
    from routers.hook import use_authored
    if not use_authored():
        from engine import insight
        f = Features(**raw)
        data = insight.report(f, req.chart_id, req.lens_id, tier, req.concern,
                              you=lens_mod.you_word(req.lens_id, req.name, raw.get("sex")),
                              topic=(req.extras or {}).get("topic"))
        for cut in data["locked"]:
            cut["need_tier_name"] = payments.TIER_NAME[cut["need_tier"]]
        from engine.rule_reading import NAMES
        data['wants']=[dict(want=NAMES[data['concern']],primary=i==0,
            fact=c['source'],reader_fact=c['source'],ask=c.get('reader_question') or c['title'],
            head=c['teaser'],reader_head=c['teaser'],mask=max(1,c['chars']-len(c['teaser'])),
            source=c['source'],chars=c['chars']) for i,c in enumerate(data['locked'][:4])]
        if tier != "free" and req.session_id:
            _mark_opened(req.session_id, tier, req.lens_id)
        return ReportResponse(**data)
    if tier != "free":
        from html import escape
        from hashlib import sha256
        import json
        from routers.long_portrait import PortraitRequest, request_reading, angles
        extras=req.extras or {}
        portrait=request_reading(PortraitRequest(chart_id=req.chart_id,lens_id=req.lens_id,
            concern=req.concern,topic=extras.get("topic"),mbti=req.axis4,session_id=req.session_id,
            consultation={k:extras[k] for k in ("image","cards","axis4","blood") if k in extras}),paid=True)
        if portrait["state"]=="unavailable":
            raise HTTPException(503,"풀이 작성을 잠시 멈췄어요. 다시 불러오면 작성한 대목부터 이어갑니다.")
        if portrait["state"]!="ready":
            raise HTTPException(425,{"message":"상담자가 상세 풀이를 작성하고 있어요.","progress":portrait.get("progress",0)})
        alias=(req.name or "").strip()
        address=alias if alias.endswith("님") else alias+"님" if alias else ""
        cuts=[]
        for index,chapter in enumerate(portrait["chapters"]):
            paragraphs=chapter["paragraphs"]
            source=paragraphs[-1] if paragraphs[-1].startswith("명식 근거 · ") else ""
            body=paragraphs[:-1] if source else paragraphs
            highlight=chapter.get("highlight","")
            if address and body and (index==0 or index==len(portrait["chapters"])//2):
                position=next((j for j,line in enumerate(body) if highlight and highlight in line),0)
                body=list(body)
                body[position]=address+", "+body[position]
            underline=chapter.get("underline","")
            rendered=[]
            for line in body:
                if highlight and highlight in line:
                    before,after=line.split(highlight,1)
                    rendered.append("<p>"+escape(before)+'<mark style="background:#f1d8a7;color:#38291d;font-weight:700">&nbsp;'+escape(highlight)+"</mark>"+escape(after)+"</p>")
                    highlight=""
                elif underline and underline in line:
                    before,after=line.split(underline,1)
                    rendered.append("<p>"+escape(before)+'<u style="text-underline-offset:.22em;text-decoration-thickness:.1em">'+escape(underline)+"</u>"+escape(after)+"</p>")
                    underline=""
                else:
                    rendered.append("<p>"+escape(line)+"</p>")
            cuts.append(dict(id="daeun_map" if chapter.get("angle")==angles[1] else f"reading_{index+1}",title=chapter["title"],
                             html="".join(rendered),
                             source=escape(source),chars=sum(map(len,body))))
        report_id=sha256(json.dumps([req.chart_id,req.lens_id,req.concern,cuts],
                                    sort_keys=True).encode()).hexdigest()
        if req.session_id:
            _mark_opened(req.session_id,tier,req.lens_id)
        return ReportResponse(chart_id=req.chart_id,report_id=report_id,lens=lens_mod.public(req.lens_id),
                              tier=tier,concern=req.concern,cuts=cuts,locked=[])
    f = Features(**raw)
    from engine import authored_reading as author
    import httpx
    if not author.enabled():
        raise HTTPException(503, "맞춤 풀이 서버가 준비되지 않았습니다.")
    try:
        data = build_report(f, req.chart_id, req.lens_id, tier,
                            req.concern, req.axis4, req.extras, req.name)
    except (httpx.HTTPError, ValueError, KeyError) as e:
        raise HTTPException(503, "맞춤 풀이를 완성하지 못했습니다.")

    # ★ 잠긴 컷이 **어느 목패에서 열리는지**를 그 목패의 이름으로 말합니다.
    #   전에는 화면이 need_tier 를 보고 이름을 제 손으로 지어냈습니다.
    #   `all` 이 "여덟 글자 전부" 에서 "스무 사람 전부" 로 바뀌었는데
    #   페이월만 옛 이름을 부르고 있었습니다 — 목패에 적힌 이름과
    #   페이월에 적힌 이름이 달랐다는 뜻입니다. 이름도 한 벌입니다.
    for cut in data["locked"]:
        cut["need_tier_name"] = payments.TIER_NAME[cut["need_tier"]]

    # ★ 안 편 자리를 **목차로 부르지 않습니다** (2026-09-04).
    #
    #   무료 6단 끝에서 「4 · 지금 어디에」 「5 · 필요한 것」 「6 · 대운 맵」
    #   이라 적고 있었습니다. 그건 이 집이 컷을 세는 말입니다. 손님이
    #   궁금한 것은 재물 · 사랑 · 운명 · 사람이고, 그 넷은 이미 그 사람의
    #   여덟 글자 안에 **세어져** 있습니다. 세어 놓고 안 부르고 있었습니다.
    #
    #   본문은 여전히 안 내려갑니다 — 앞머리만 가고 나머지는 길이뿐입니다.
    # Only previews of chapters this exact report actually locks.
    from engine.rule_reading import NAMES
    data['wants']=[dict(want=NAMES[data['concern']],primary=i==0,
        fact=c['source'],reader_fact=c['source'],ask=c.get('reader_question') or c['title'],
        head=c['teaser'],reader_head=c['teaser'],mask=max(1,c['chars']-len(c['teaser'])),
        source=c['source'],chars=c['chars']) for i,c in enumerate(data['locked'][:4])]

    if tier != "free" and req.session_id:
        _mark_opened(req.session_id, tier, req.lens_id)
    return ReportResponse(**data)


def _mark_opened(session_id: str, tier: str, lens_id: str | None = None) -> None:
    """Recheck entitlement under the refund lock before releasing paid content."""
    # ★ 주인 자리에는 표시할 주문이 없습니다. 여기서 세면 402 가 나갑니다 —
    #   자격은 `entitled_tier` 가 이미 봤습니다 (자격을 두 군데서 세지 않습니다).
    if adminview.on():
        return

    def qualifies(order):
        if not order or order.get("status") != "paid" or _expired(order):
            return False
        purchased = order.get("tier")
        return purchased == "all" or (purchased == tier and
            (tier != "one" or order.get("lens_id") == lens_id))

    # ★ 여기도 난수 하나만 보고 있었습니다. `entitled_tier` 는 통과시키는데
    #   이 자리가 402 를 냈습니다 — 선결제하고 로그인한 손님에게 「구매
    #   내역을 확인해 주세요」 입니다. 자격을 두 군데서 세지 않습니다.
    for oid in [o for sid in accounts.sessions(session_id)
                for o in (store.get_json("orders:" + sid) or [])]:
        order = store.get_json("order:" + oid)
        if not qualifies(order):
            continue
        try:
            with store.payment_lease(order["session_id"]):
                current = store.get_json("order:" + oid)
                if not qualifies(current):
                    continue
                if not current.get("opened_at"):
                    current["opened_at"] = datetime.now(timezone.utc).isoformat()
                    store.set_json("order:" + oid, current)
                return
        except store.LeaseBusy:
            raise HTTPException(status_code=409, detail="결제 내역을 확인 중입니다. 잠시 후 다시 열어 주세요.")
    raise HTTPException(status_code=402, detail="이 리포트의 구매 내역을 확인해 주세요.")


@router.get("/report/choices")
def get_choices(lens_id: str | None = None) -> dict:
    """
    추가 입력에서 고를 수 있는 것들. 화면이 목록을 만들 때 씁니다.

    ★ 문장 원문은 내려보내지 않습니다 — id 와 라벨만. (docs/02 §7)
    """
    if lens_id is not None:
        try:
            lens_mod.get(lens_id)
        except lens_mod.LensError as e:
            raise HTTPException(status_code=404, detail=str(e))
    return extras_mod.choices(lens_id)


# ══════════════════════════════════════════════════════════
# 스무 사람 종합
# ══════════════════════════════════════════════════════════
class OmnibusRequest(BaseModel):
    chart_id: str
    session_id: str
    concern: str = "love"
    axis4: str | None = None
    display_name: str = Field(default="", max_length=12)
    # 결합 축의 추가 입력. 저장하지 않습니다. (engine/extras.py)
    extras: dict | None = None


# 이 티어를 치른 사람만 받습니다. "이 자리 하나" 는 한 사람 값이라
# 스무 사람을 열지 않습니다.
OMNIBUS_TIERS = {"all", "sub"}


def _paid_tier(session_id: str) -> str | None:
    """
    이 사람이 무엇을 치렀는가. 주문 기록에서 봅니다.

    ★ 클라이언트가 보낸 tier 를 믿지 않습니다. 그러면 요청 한 줄로
      8만 자가 빠져나갑니다. (리포트 본체도 이제 같은 기록을 봅니다 —
      `entitled_tier`)

    ★ 주인 자리는 엽니다 — 여는 근거는 서버에서 맞은 쪽지입니다 (`adminview`).
    """
    if adminview.on():
        return "all"
    best = None
    for o in _paid_orders(session_id):
        t = o.get("tier")
        if t in OMNIBUS_TIERS:
            best = "all" if t == "all" else (best or t)
    return best


@router.post("/omnibus")
def post_omnibus(req: OmnibusRequest) -> dict:
    """
    스무 사람이 같은 명식을 각자 본 것을 한 권으로.

    브레이크와 어긋나지 않습니다 — 릴레이 상한(세션당 2명)은 **한 자리에서
    여러 사람을 몰아 듣지 말라**는 것이고, 이건 값을 치르고 한 번에 받아
    두고 천천히 읽는 물건입니다.
    """
    tier = _paid_tier(req.session_id)
    if not tier:
        raise HTTPException(
            status_code=402,
            detail="스무 사람을 다 보려면 '여덟 글자 전부' 부터요.")

    raw = load_features(req.chart_id)
    f = Features(**raw)
    try:
        data = build_omnibus(f, req.chart_id, req.concern,
                             req.axis4, req.display_name, req.extras)
    except extras_mod.ExtraInputError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except (ValueError, KeyError) as e:
        raise HTTPException(status_code=422, detail=str(e))
    _mark_opened(req.session_id, tier)
    return data


# ══════════════════════════════════════════════════════════════════
# POST /v1/report/v2 — 읽는 글 v2 (병행)
#
# ★ v1 은 한 줄도 안 건드립니다. 게이트를 넘을 때 넘깁니다
#   (`tools/page_audit.py`). 그때까지 두 문이 같이 돕니다.
#
# ★ 자격은 `_granted_tier` **한 자리**에서 셉니다. 여기서 다시 적으면
#   자격을 세는 자리가 둘이 되고, 한쪽만 고치는 날 값을 안 치른 사람에게
#   본문이 나갑니다.
# ══════════════════════════════════════════════════════════════════

#: v1 의 등급 이름 → v2 의 예산 이름.
#:
#: v1 은 `free · one · all · sub` 넉 자리이고, v2 는 **값**으로 셉니다
#: (`claim.Budget.of`). 「이 자리 하나」(one)는 그 캐릭터의 값이 여는
#: 층이라 캐릭터 값으로 고릅니다 — 표시가와 청구가를 한 자리에서 보는
#: 규칙과 같습니다.
_V2_OF_ALL = "19900"
_V2_OF_SUB = "9900"


def _v2_tier(tier: str, lens_id: str) -> str:
    if tier == "free":
        return "free"
    if tier == "all":
        return _V2_OF_ALL
    if tier == "sub":
        return _V2_OF_SUB
    # one — 그 캐릭터의 값이 여는 층
    price = int((lens_mod.public(lens_id) or {}).get("price") or 0)
    for step in ("19900", "15900", "12900", "9900"):
        if price >= int(step):
            return step
    return "free"


@router.post("/report/v2")
def post_report_v2(req: ReportRequest) -> dict:
    """
    읽는 글 v2 — **주장 하나가 단위**입니다.

    돌려주는 것은 화면이 고를 것이 없는 꼴이오 — 차례·잠금·파는 자리까지
    여기서 정해져 나갑니다. 화면이 고르면 서버가 무엇을 두 번 내보내는지
    모릅니다 (v1 에서 `spine` 이 본문과 근거 줄까지 두 번 나간 자리요).
    """
    # v2 retains its response shape but cannot invoke a different answer bank.
    response=post_report(req)
    data=response.model_dump()
    cuts=[dict(axis=c['id'],kind='evidence_rule',title=c['title'],source=c['source'],html=c['html'],counted=[])
          for c in data['cuts'] if c['id']!='chart']
    practice=data['practice'] or {}
    return dict(version=2,tier=data['tier'],budget=_v2_tier(data['tier'],req.lens_id),
        thesis=practice.get('decision',''),derived='',cuts=cuts,
        prescription=dict(one=practice.get('action',''),check=practice.get('review',''),branch='',axis=req.concern),
        appendix=[],offer_at=len(cuts),locked=data['locked'],chars=sum(len(c['html']) for c in cuts))
