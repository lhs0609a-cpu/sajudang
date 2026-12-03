from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from datetime import date
import store
from fortune_products import public_products, get_product, get_offer
from schemas.api import ChartRequest
router = APIRouter(prefix='/v1/fortune', tags=['fortune'])
@router.get('/products')
def products():
    return public_products()
@router.get('/products/{product_id}')
def product(product_id: str):
    row = get_offer(product_id)
    if row is None: raise HTTPException(404, '상품을 찾을 수 없습니다.')
    return row if isinstance(row, dict) else {'id':row.id,'name':row.name,'price':row.price,'kind':row.kind,'summary':row.summary,'requires_partner':row.requires_partner}


class CalculateRequest(BaseModel):
    session_id: str
    chart_id: str
    product_id: str
    year: int | None = Field(default=None, ge=1900, le=2100)
    month: int | None = Field(default=None, ge=1, le=12)
    partner_chart_id: str | None = None
    partner: ChartRequest | None = None
    dates: list[str] = Field(default_factory=list, max_length=14)


def _entitled(session_id: str, product_id: str) -> bool:
    # ★ 주인 자리는 다 엽니다 — 파는 물건을 눈으로 봐야 합니다.
    #   여는 근거는 화면이 보낸 말이 아니라 서버에서 맞은 쪽지입니다.
    import adminview
    if adminview.on():
        return True
    for oid in store.get_json("orders:" + session_id) or []:
        order = store.get_json("order:" + str(oid)) or {}
        if order.get("status") != "paid": continue
        if f"fortune:{product_id}" in (order.get("unlocked") or []): return True
        if order.get("product_id") == product_id: return True
        if order.get("product_id") == "all_bundle": return True
        if order.get("product_id") == "time_bundle" and product_id in {"daeun_deep","annual_flow","monthly_calendar"}: return True
        if order.get("product_id") == "relationship_bundle" and product_id in {"compatibility","couple_compatibility"}: return True
    return False


def _features(chart_id: str):
    from engine.features import Features
    from routers.chart import load_features
    return Features(**load_features(chart_id))


@router.post('/calculate')
def calculate(req: CalculateRequest) -> dict:
    if not _entitled(req.session_id, req.product_id):
        raise HTTPException(403, '이 상품을 먼저 결제해 주세요.')
    f = _features(req.chart_id)
    if req.product_id == 'sinsal_detail':
        from engine.rule_reading import analyze
        from engine.rule_chapters import sinsal_rows
        from engine.character_speech import VERSION as SPEECH_VERSION
        from engine.guard import enforce_deep
        rows=sinsal_rows(f,analyze(f,'pungun','dir'))
        return enforce_deep(dict(product_id=req.product_id,title='명식에서 확인한 신살',rows=rows,
            note='성립한 위치의 십신 배치를 함께 비교합니다. 항목 수는 길흉이나 인생의 점수가 아닙니다.',
            version='rule-fortune-v1',speech_version=SPEECH_VERSION))
    from engine.fortune_reading import calculate as read
    from service_clock import today
    partner=_features(req.partner_chart_id) if req.partner_chart_id else None
    try:
        if req.partner is not None:
            from engine.calendar import build_chart
            from engine.features import build_features
            p=req.partner
            partner=build_features(build_chart(p.year,p.month,p.day,p.hour,p.minute,p.sex,p.hour_known,p.birth_city))
        return read(f,req.product_id,req.year or today().year,req.month,partner,req.dates)
    except ValueError as exc:
        raise HTTPException(422,str(exc))
