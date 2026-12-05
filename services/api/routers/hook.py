"""POST /v1/hook — 무료 훅 5단."""
from fastapi import APIRouter, HTTPException
from html import escape
import hashlib

import store
from engine import bank, lens as lens_mod, topic as topic_mod, voice as voice_mod
from engine import character_consultation as character_consultation_mod
from engine import portrait as portrait_mod
from engine.first_reading import build_first_reading, CACHE_VERSION as READING_VERSION
from engine.first_reading_teaser import VERSION as TEASER_VERSION
from engine.features import Features
from engine.plain_reading import html as readable_html, VERSION as PLAIN_VERSION
from engine.rule_reading import RuleContext as ReadingContext, VERSION as CONTEXT_VERSION
from engine.concern_reading import VERSION as CONCERN_VERSION
from engine.interpretation_plan import VERSION as INTERPRETATION_VERSION
from routers.chart import load_features
from schemas.api import HookRequest, HookResponse
from version import ENGINE_VER

router = APIRouter(prefix="/v1", tags=["hook"])

HOOK_TTL = 24 * 3600


def use_authored() -> bool:
    """바깥 글쓰기 서버를 쓸 것인가 — **명시적으로 켰을 때만.**

    SAJU_READING_ENGINE=authored 이고 SAJU_AUTHOR_MODEL 이 있어야 합니다.
    둘 중 하나라도 없으면 셈으로 짓는 풀이(engine/insight)가 나갑니다."""
    import os
    from engine import authored_reading as author
    return os.environ.get("SAJU_READING_ENGINE") == "authored" and author.enabled()


@router.post("/hook", response_model=HookResponse)
def post_hook(req: HookRequest) -> HookResponse:
    raw = load_features(req.chart_id)
    from routers.specialties import require_specialty
    require_specialty(req.lens_id,req.concern)
    concern = lens_mod.concern_for(req.lens_id, req.concern)
    # ★ 이 사람이 안 보는 고민이면 **고른 갈래도 같이 내려놓습니다.**
    #
    #   고민이 사랑으로 갈렸는데 갈래는 돈에서 고른 「사업·장사」 인
    #   채로 두면 `topic.ask_cut` 이 목록에 없다고 422 를 냅니다 —
    #   손님 화면에는 「훅을 만들지 못했소」 만 뜨고, 까닭은 자기가
    #   본 적도 없는 사랑 갈래 목록이오. `report.build_report` 는
    #   이미 같은 자리에서 내려놓고 있었습니다. 두 자리가 갈리면
    #   한쪽만 터집니다.
    #   ★ 2026-09-24 — 갈아치우기를 뺐으니, 어긋남은 **고민을 바꿀 때**
    #     납니다. 목록에 없는 갈래만 골라 내려놓습니다.
    topic = topic_mod.keep_valid(concern, req.topic)
    if isinstance(req.topic,dict) and req.topic.get('choice'):
        allowed={row['id'] for row in topic_mod.ask_spec(concern)['options']}
        from engine.reading_context import CONCERN_GROUP
        known={row['id'] for c in CONCERN_GROUP for row in topic_mod.ask_spec(c)['options']}
        if req.topic['choice'] not in allowed and req.topic['choice'] not in known:
            raise HTTPException(422,'세부 고민을 현재 목록에서 다시 선택해 주세요.')
    # ★ 캐시 열쇠에 misses 를 넣습니다. 안 넣으면 방향을 튼 훅이
    #   안 튼 훅을 덮어써서, 다음 손님이 남의 응답으로 고쳐진 훅을
    #   받습니다.
    # ★ 꼬리표는 **글이 바뀌면 같이 바꿉니다.** 안 바꾸면 하루(TTL) 동안
    #   옛 글이 그대로 나갑니다 — 말투를 다섯 결로 가른 날(2026-09-17)
    #   「copy4-hao」 가 박힌 채였으면 고친 말투가 안 나갔습니다.
    topic_key = "%s/%s/%s/%s/%s" % (
        (req.topic or {}).get("choice", ""),
        (req.topic or {}).get("choice2", ""),
        (req.topic or {}).get("choice3", ""),
        (req.topic or {}).get("choice4", ""),
        (req.topic or {}).get("choice5", ""))
    key = store.k_hook(req.chart_id, req.concern, req.axis4 or "",
                       req.lens_id or "",
                       "%s#%d#%s#%s#%s" % (req.name, req.misses, READING_VERSION,
                                           ':'.join((character_consultation_mod.VERSION,PLAIN_VERSION,CONTEXT_VERSION,CONCERN_VERSION,TEASER_VERSION,INTERPRETATION_VERSION,ENGINE_VER)), topic_key))
    from engine import insight
    import os
    if not use_authored():
        # ★ 셈으로 짓는 첫풀이가 기본입니다 (2026-12-05).
        #   바깥 글쓰기 서버가 없으면 503 이 나가던 자리였습니다 — 배포본에는
        #   그 설정이 없어 첫 화면이 통째로 막혀 있었습니다.
        key += ":" + insight.VERSION
        cached = store.get_json(key)
        if cached is not None:
            return HookResponse(chart_id=req.chart_id, segments=cached, cached=True)
        f = Features(**raw)
        segs = insight.hook(f, req.lens_id or "pungun", concern,
                            you=lens_mod.you_word(req.lens_id, req.name, raw.get("sex")),
                            misses=req.misses)
        store.set_json(key, segs, ttl=HOOK_TTL)
        return HookResponse(chart_id=req.chart_id, segments=segs, cached=False)
    from engine import authored_reading as author
    key += ":"+author.VERSION+":"+os.environ["SAJU_AUTHOR_MODEL"]
    cached = store.get_json(key)
    if cached is not None:
        return HookResponse(chart_id=req.chart_id, segments=cached, cached=True)

    f = Features(**raw)
    segs=[{'stage':stage,'statement_id':'rule-teaser-v1:'+stage} for stage in ('portrait','0','2')]

    context = ReadingContext(f,req.lens_id,concern,topic) if req.lens_id else None
    if context and req.misses>=1:
        context.revise()
    from engine.concern_reading import present_hook_segments
    context=context or ReadingContext(f,'pungun',concern,topic)
    context.axis4=req.axis4
    if req.misses>=1 and not context.revised:context.revise()
    import httpx
    try:
        segs=present_hook_segments(context,segs,req.name)
    except (httpx.HTTPError, ValueError, KeyError) as exc:
        raise HTTPException(503, "맞춤 풀이를 완성하지 못했습니다.") from exc
    store.set_json(key, segs, ttl=HOOK_TTL)
    return HookResponse(chart_id=req.chart_id, segments=segs, cached=False)
