from dataclasses import asdict, dataclass

@dataclass(frozen=True)
class FortuneProduct:
    id: str
    name: str
    price: int
    kind: str
    summary: str
    requires_partner: bool = False

PRODUCTS = (
    FortuneProduct('daeun_deep','10년 단위 자세한 해석',9900,'time','시기별 글자와 내 사주를 비교해 읽는 생활의 질문'),
    FortuneProduct('annual_flow','해마다 달라지는 사주 해석',7900,'time','올해부터 5년, 해마다 달라지는 글자와 준비할 조건'),
    FortuneProduct('monthly_calendar','월별 사주 달력',5900,'time','월별 시작 날짜와 확인할 조건'),
    FortuneProduct('sinsal_detail','특별한 글자 조합의 뜻',5900,'detail','출생 글자 조합에 붙는 전통적인 이름과 그 뜻'),
    FortuneProduct('compatibility','궁합 분석 1쌍',9900,'relationship','두 사람의 출생 글자와 서로 확인할 약속',True),
    FortuneProduct('couple_compatibility','연인·부부 심층 궁합',14900,'relationship','연락·생활비·시간을 서로 정하는 방법',True),
    FortuneProduct('taekil','날짜 후보 비교',7900,'detail','날짜 후보와 내 사주의 글자 관계 비교 · 결과 보장 없음'),
)
BUNDLES = (
    {'id':'time_bundle','name':'시간 흐름 패키지','price':19900,'includes':['daeun_deep','annual_flow','monthly_calendar']},
    {'id':'relationship_bundle','name':'관계 패키지','price':19900,'includes':['compatibility','couple_compatibility']},
    {'id':'all_bundle','name':'전체 분석 패키지','price':29900,'includes':[p.id for p in PRODUCTS]},
)

def public_products():
    return {'products':[asdict(p) for p in PRODUCTS], 'bundles':list(BUNDLES), 'currency':'KRW'}

def get_product(product_id):
    return next((p for p in PRODUCTS if p.id == product_id), None)

def get_offer(offer_id):
    product = get_product(offer_id)
    if product is not None: return product
    return next((b for b in BUNDLES if b['id'] == offer_id), None)
