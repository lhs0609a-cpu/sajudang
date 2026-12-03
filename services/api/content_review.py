"""Human content review records, independent of automated quality scores."""
from datetime import datetime, timezone
from functools import lru_cache
from hashlib import sha256
import json
from typing import Literal
from uuid import uuid4

from pydantic import BaseModel, Field, model_validator
import store

VERSION = 'reader-design-v7-full-editorial'
PREFIX = 'content-review:'
CRITERIA = [
    dict(id='relevance', title='물은 고민부터 답하기', rule='선택한 고민과 상황에 답한다. 모르는 상황을 임의로 정하지 않는다.', reject='부동산을 골랐는데 근로계약서를 확인하라고 한다.', optional=True),
    dict(id='grounding', title='계산·해석·직접 고른 답 구분하기', rule='계산으로 확인한 내용, 전통 해석, 직접 알려 준 사실을 구분한다.', reject='사주 글자만 보고 실제 경험이나 상대의 마음을 알아냈다고 말한다.', optional=True),
    dict(id='clarity', title='실제 장면으로 쉽게 설명하기', rule='누가 어떤 상황에서 무엇 때문에 어려운지 설명한다. 조건·방식·흐름 같은 말로 끝내지 않고, 고른 고민에 맞는 사물과 행동을 쓴다. 예시를 실제 겪은 일처럼 단정하지 않는다.', reject='“원하는 선택과 감당할 조건을 함께 보라”는 말만 있고 구체적으로 달라지는 것이 없다.', good='마음에 든 집이 출퇴근은 짧아도 매달 내는 돈은 늘어날 수 있소. 집을 옮긴 뒤 그대의 하루와 남는 돈이 어떻게 달라지는지 보오.', optional=False),
    dict(id='purpose', title='한 화면에서 한 가지 목적 안내하기', rule='선택·읽기·경험 확인·구매 판단을 구분한다. 버튼 이름과 누른 결과가 맞는다.', reject='여러 질문 아래 맞다/아니다 하나만 있거나, 보기 버튼이 결제를 시작한다.', optional=False),
    dict(id='response', title='받은 답을 다음 내용에 반영하기', rule='고른 답에 맞춰 다음 내용이 달라진다. 다르다는 답을 받으면 해당 설명을 거둔다.', reject='시험 준비와 쉬는 중에 같은 업무 조언을 하거나, 거절한 설명을 반복한다.', optional=True),
    dict(id='character', title='캐릭터의 말투와 설명 방식 지키기', rule='캐릭터마다 먼저 살피는 점이 다르되, 사용자가 고른 고민은 바꾸지 않는다.', reject='어미만 바꾸거나 캐릭터의 전문 분야로 고민을 바꿔 버린다.', optional=True),
    dict(id='direct_address', title='읽는 사람에게 직접 말 걸기', rule='성향·고민·조언의 문단은 누구의 이야기인지 분명하게 쓴다. 캐릭터에 맞는 호칭과 주어를 쓰고, 받은 답과 이어서 설명한다. 모든 문장에 호칭을 기계적으로 붙이지 않는다.', reject='“이 성향은 도움이 됩니다”처럼 주인이 없는 설명만 이어지거나, “그대”를 붙였을 뿐 내용은 누구에게나 같은 말이다.', good='그대는 맡은 일을 끝까지 챙기는 사람으로 읽히오. 다만 그대가 책임지는 것과 다른 사람의 몫까지 떠안는 것은 다르오.', optional=True),
    dict(id='substance', title='첫 풀이의 발견과 다음 질문의 답', rule='첫 풀이부터 계산에 근거한 특징이나 구체적인 갈등 하나를 준다. 다음 버튼은 이어서 풀 질문을 보여 주고, 다음 본문은 그 답부터 설명한다. 연도는 실제 계산과 비교 범위를 공개한다. 상황을 안 들었으면 경험을 지어내지 않는다.', reject='설명하겠다는 안내만 반복하거나, 답을 계속 미루거나, 특정 해의 수입·성공을 보장하며 결제를 유도한다.', good='돈 문제로 짚은 해를 보여 준 뒤, 다음 무료 본문에서 왜 그 해를 골랐는지와 실제 수입을 보장하지 않는 이유를 바로 설명한다.', optional=True),
    dict(id='visual_priority', title='꼭 읽을 내용부터 눈에 들어오게 하기', rule='핵심 풀이와 필수 선택을 가장 선명하게 둔다. 근거·펼쳐보기·반복 안내는 색, 테두리, 크기를 낮춘다. 펼친 내용은 읽을 수 있어야 하며 가격·동의·오류·키보드 초점은 흐리지 않는다.', reject='본문보다 근거 버튼과 안내 상자가 더 눈에 띄거나, 흐림 효과로 글자와 필수 선택을 읽기 어렵게 만든다.', good='무료 본문은 펼쳐서 선명하게 보여 주고, 계산 근거는 작은 회색 글씨의 펼쳐보기로 둔다.', optional=False),
    dict(id='paid_value', title='구매 안내와 실제 추가 내용 맞추기', rule='무료 내용의 반복을 추가 가치로 내세우지 않는다. 제목·첫 문장·분량·가격이 실제 제공 내용과 맞는다.', reject='비슷한 설명을 늘려 쓰거나 구매 안내에 약속한 내용이 본문에 없다.', optional=True),
    dict(id='understand_topic', title='읽은 사람이 무엇에 관한 설명인지 말할 수 있는가', rule='검토자가 이해한 주제를 자기 말로 적는다. 실제 이용자 검사라면 그 사람이 한 답을 기록한다.', reject='제목을 그대로 복사하거나 답을 기록하지 않는다.', optional=False),
    dict(id='understand_reason', title='왜 이 내용을 보여주는지 말할 수 있는가', rule='어떤 선택이나 앞선 내용 때문에 이 화면이 나왔는지 자기 말로 적는다.', reject='이유를 알 수 없거나, 입력하지 않은 상황을 사실로 받아들인다.', optional=False),
    dict(id='understand_next', title='다음에 무엇을 할 수 있는지 말할 수 있는가', rule='다음 선택·행동 또는 여기서 마칠 수 있다는 점을 자기 말로 적는다.', reject='무엇을 누르거나 해야 하는지 알 수 없다.', optional=False),
]

# Preserve the original thirteen. These eight make the prose requirements in
# docs/43, docs/45 and the user's quality brief explicit, rather than replacing
# them with a smaller set of mechanical checks.
CRITERIA += [
    dict(id='depth',title='근거의 상호작용과 해석의 깊이',rule='두 근거가 함께 있을 때 우선 판단이 왜 달라지는지 설명한다. 개수·용어 나열로 끝내지 않는다.',reject='재성 몇 개, 식상 몇 개라고만 쓰고 그 관계가 고민에 주는 차이를 설명하지 않는다.',optional=True),
    dict(id='sharpness',title='우선 판단의 선명함',rule='무엇부터 볼지 하나를 고르고 경쟁 설명을 뒤로 둔 이유를 댄다. 정반대의 말을 모두 맞는 말처럼 붙이지 않는다.',reject='적극적이지만 소극적일 수도 있다는 말로 어느 상황에도 맞춘다.',optional=True),
    dict(id='causal_scene',title='장면·과정·비용의 연결',rule='조건부 생활 장면에서 어떤 선택이 어떤 비용으로 이어질 수 있는지 연결한다. 경험을 지어내지 않는다.',reject='생활 사물 이름만 넣고 어려움이 생기는 과정을 생략한다.',optional=True),
    dict(id='novelty',title='입력 재진술을 넘는 발견',rule='사용자가 이미 고른 말을 반복하는 데 그치지 않고 비교할 새 조건을 준다. 어떤 계산이 그 조건을 골랐는지 설명한다.',reject='돈이 안 모인다는 답에 돈 관리를 하라는 말만 돌려준다.',optional=True),
    dict(id='comfort',title='근거 있는 위로와 존중',rule='현재 문제와 사람 전체의 가치를 구분한다. 확인된 자원이나 사용자가 알려 준 노력에서 위로가 이어진다.',reject='당신은 특별하다는 칭찬을 모든 사주에 붙이거나 확인하지 않은 상처를 단정한다.',optional=True),
    dict(id='agency',title='실행 가능성과 선택권',rule='지금 해볼 수 있는 행동 하나, 완료를 확인할 기준, 맞지 않을 조건을 함께 준다. 쉬거나 거절한 답을 존중한다.',reject='큰 결정을 부추기거나 여러 과제를 한꺼번에 주고 마치는 기준이 없다.',optional=True),
    dict(id='coherence',title='중복 없는 상담의 흐름',rule='결론·근거·장면·실행·시기·마무리가 서로 다른 일을 한다. 같은 뜻을 문장만 바꿔 분량으로 늘리지 않는다.',reject='무료·유료·캐릭터 변경 뒤 같은 설명이 반복된다.',optional=True),
    dict(id='resonance',title='정서적 여운과 기억할 한 문장',rule='읽은 사람이 자기 상황에서 남길 문장을 고를 수 있다. 감동은 검토자의 구체적 반응으로 기록하며 코드 통과율로 대신하지 않는다.',reject='좋은 말이지만 어느 고민에 관한 말인지 기억할 수 없거나 실제 반응 없이 감동 점수를 채운다.',optional=True),
]

SCORE_ANCHORS = {
    '0–59':'핵심 요구가 빠지거나 사실·경험을 왜곡함',
    '60–79':'항목은 있으나 일반론·상투성·논리의 빈칸이 남음',
    '80–94':'구체적인 개선이 있으나 독자가 이해하거나 적용하는 데 수정할 부분이 남음',
    '95–100':'해당 사례에서 요구를 충족하고, 실제 문장·비교 근거·독자의 설명으로 확인함',
}

PAGES = [
    *[dict(id='a'+s, title=t, route='/?step=a'+s) for s,t in [('1','첫 화면'),('2','이름 입력'),('3','출생 정보'),('4','출생 시간'),('4b','성향 비교'),('5','고민 선택'),('5b','상황 선택'),('6','계산 확인'),('7','첫 풀이')]],
    *[dict(id='b'+str(i),title=t,route='/lobby?tab=b'+str(i)) for i,t in enumerate(['둘러보기','상담자 목록','상담자 소개','내 출생 글자'],1)],
    *[dict(id='c'+str(i),title=t,route='/report/pungun?tab=c'+str(i)) for i,t in enumerate(['풀이 목차','풀이 본문','시기별 풀이','추가 풀이 안내','공유 만들기','읽기 완료·후기'],1)],
    *[dict(id='d'+str(i),title=t,route='/pay?step=d'+str(i)) for i,t in enumerate(['무료 상세 풀이','상품·가격','결제 확인','결제 결과'])],
    dict(id='summary',title='풀이 요약',route='/summary'),dict(id='daily',title='오늘의 풀이',route='/daily'),
    dict(id='relay',title='상담자 추천',route='/relay'),dict(id='me',title='보관함',route='/me'),dict(id='reviews',title='이용 후기',route='/me?tab=r1'),
    dict(id='library',title='저장한 풀이',route='/library/[id]'),dict(id='share',title='공유받은 풀이',route='/s/[token]'),
    dict(id='fortune',title='추가 상품',route='/fortune'),
    *[dict(id=pid,title=title,route='/fortune/result?product='+pid) for pid,title in [('daeun_deep','10년 단위 풀이'),('annual_flow','연도별 풀이'),('monthly_calendar','월별 풀이'),('sinsal_detail','글자 조합 풀이'),('compatibility','두 사람 비교'),('couple_compatibility','연인·부부 비교'),('taekil','날짜 비교')]],
    dict(id='legal',title='이용·개인정보·환불',route='/legal'),dict(id='not_found',title='없는 페이지',route='/missing-page'),
    dict(id='error',title='페이지 오류',route=''),dict(id='admin',title='관리자',route='/admin'),dict(id='tower',title='구현 현황',route='/admin/tower'),
]

@lru_cache(maxsize=1)
def current_revision():
    from quality_revision import source_fingerprint
    return source_fingerprint()

class Check(BaseModel):
    status: Literal['pending','pass','fail','na'] = 'pending'
    evidence: str = Field(default='',max_length=2000)
    score: int | None = Field(default=None,ge=0,le=100,strict=True)

    @model_validator(mode='after')
    def validate_score(self):
        if self.score is not None and self.status in ('pending','na'):
            raise ValueError('미검토·해당 없음에는 점수를 넣을 수 없습니다.')
        if self.score is not None and self.score>=95 and self.status=='fail':
            raise ValueError('수정이 필요한 항목은 95점 달성으로 기록할 수 없습니다.')
        if self.score is not None and len(self.evidence.strip())<30:
            raise ValueError('점수에는 실제 문장과 판단 근거를 30자 이상 기록해 주세요.')
        return self

class Review(BaseModel):
    revision: str
    page_id: str
    character: str = Field(default='',max_length=50)
    concern: str = Field(default='',max_length=50)
    scenario: str = Field(min_length=3,max_length=300)
    viewport: Literal['mobile','desktop']
    method: Literal['editor','user','expert']
    unit_ids: list[str] = Field(default_factory=list,max_length=30)
    reviewer: str = Field(min_length=2,max_length=80)
    checks: dict[str,Check]

    @model_validator(mode='after')
    def validate_checks(self):
        from engine.interpretation_plan import catalog
        if len(set(self.unit_ids))!=len(self.unit_ids) or set(self.unit_ids)-{u['id'] for u in catalog()}:
            raise ValueError('등록된 해석만 중복 없이 선택해 주세요.')
        self.unit_ids=sorted(self.unit_ids)
        if self.page_id not in {p['id'] for p in PAGES}:raise ValueError('등록된 화면을 선택해 주세요.')
        if len(self.scenario.strip())<3 or len(self.reviewer.strip())<2:raise ValueError('검토 상황과 검토자를 적어 주세요.')
        if set(self.checks)!={c['id'] for c in CRITERIA}:raise ValueError('현재 설계 기준을 모두 기록해 주세요.')
        for criterion in CRITERIA:
            check=self.checks[criterion['id']]
            if check.status=='na' and not criterion['optional']:raise ValueError('이해도·쉬운 설명·화면 목적은 해당 없음으로 처리할 수 없습니다.')
            if check.status!='pending' and len(check.evidence.strip())<8:raise ValueError('판단 근거를 8자 이상 적어 주세요. 해당 없음에도 이유가 필요합니다.')
        return self

def status(row, revision):
    if row['revision']!=revision or row.get('standards_version')!=VERSION:return 'stale'
    checks=row['checks'].values()
    if any(c['status']=='fail' for c in checks):return 'fail'
    if any(c['status']=='pending' for c in checks):return 'pending'
    return 'pass'


def target95(row,revision):
    """Worst criterion, never an average; no score for missing/stale reviews."""
    state=status(row,revision)
    checks=row['checks']
    applicable=[c['id'] for c in CRITERIA if checks.get(c['id'],{}).get('status')!='na']
    missing=[k for k in applicable if checks.get(k,{}).get('score') is None]
    below=[k for k in applicable if checks.get(k,{}).get('score') is not None and checks[k]['score']<95]
    values=[checks[k]['score'] for k in applicable if checks.get(k,{}).get('score') is not None]
    complete=bool(applicable) and not missing and state!='stale'
    return dict(target=95,minimum=min(values) if values and complete else None,unscored=missing,below_target=below,
                met=complete and not below and state=='pass',scope='recorded case only; reviewer-entered ratings')

def save(req, actor):
    if req.revision!=current_revision():
        from fastapi import HTTPException
        raise HTTPException(409,'내용이 변경됐습니다. 새로 불러온 뒤 검토해 주세요.')
    row=req.model_dump()
    scope={k:row[k] for k in ('page_id','character','concern','scenario','viewport','method','unit_ids')}
    row.update(id=uuid4().hex,case_id=sha256(json.dumps(scope,sort_keys=True,ensure_ascii=False).encode()).hexdigest(),
               actor=actor,standards_version=VERSION,at=datetime.now(timezone.utc).isoformat(),order=store.incr('content-review-order'))
    store.set_json(PREFIX+row['id'],row)
    return {**row,'status':status(row,current_revision()),'quality95':target95(row,current_revision())}

def dashboard():
    from engine.interpretation_plan import catalog, VERSION as interpretation_version
    revision=current_revision()
    history=sorted([v for _,v in store.scan(PREFIX) if isinstance(v,dict)],key=lambda r:(r.get('order',0),r['at']),reverse=True)
    latest={}
    for row in history:latest.setdefault(row['case_id'],{**row,'status':status(row,revision),'quality95':target95(row,revision)})
    cases=list(latest.values())
    pages=[]
    for page in PAGES:
        rows=[r for r in cases if r['page_id']==page['id']]
        counts={s:sum(r['status']==s for r in rows) for s in ('pass','fail','pending','stale')}
        state='unreviewed' if not rows else 'fail' if counts['fail'] else 'stale' if counts['stale'] else 'pending' if counts['pending'] else 'recorded'
        pages.append({**page,'status':state,'counts':counts})
    units=[]
    for unit in catalog():
        rows=[r for r in cases if unit['id'] in r.get('unit_ids',[])]
        counts={s:sum(r['status']==s for r in rows) for s in ('pass','fail','pending','stale')}
        state='unreviewed' if not rows else 'fail' if counts['fail'] else 'stale' if counts['stale'] else 'pending' if counts['pending'] else 'recorded'
        units.append({**unit,'status':state,'counts':counts,
                      'expert_cases':sum(r['method']=='expert' and r['status']=='pass' for r in rows)})
    return dict(version=VERSION,revision=revision,criteria=CRITERIA,pages=pages,cases=cases,score_anchors=SCORE_ANCHORS,
                quality95=dict(target=95,scored_cases=sum(r['quality95']['minimum'] is not None for r in cases),
                    achieved_cases=sum(r['quality95']['met'] for r in cases),overall_score=None,
                    note='개별 사례의 항목별 최저점입니다. 미측정은 통과가 아니며 전체 콘텐츠의 점수를 뜻하지 않습니다.'),
                interpretation_version=interpretation_version,units=units,
                history=[{**r,'status':status(r,revision)} for r in history],
                scope_note='확인 표시는 기록한 사례에만 해당합니다. 모든 입력과 모든 이용자가 이해했다는 뜻이 아닙니다. 자동 검사는 별도로 확인하세요.')
