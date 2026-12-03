"""Concern-led editorial, selected by computed natal roles, not identity salts."""
from . import rule_reading as r
from . import personal_portrait as portrait
from .portrait_lived_reading import select as lived
from .paid_reading_offer import topic
from .salary_context import applies as salary

# Ordered as GROUPS: independence, expression, reward, responsibility, learning.
HEADLINES={
 'salary':(
  '책임은 내 이름인데, 평가 기준은 남이 정하고 있나요?',
  '없으면 티 나는 일을 했는데, 평가표에는 내 기여가 없나요?',
  '연봉은 올랐는데, 내 저녁까지 회사 것이 됐나요?',
  '믿고 맡긴다는 말 뒤에, 보상 이야기는 빠져 있나요?',
  '자격은 하나 더 늘었는데, 평가에서는 같은 말을 듣나요?'),
 'money':(
  '내 방식대로 일하려고, 내 몫까지 양보하고 있나요?',
  '조금만 더 고쳐 준 일이, 어느새 처음 가격에 포함됐나요?',
  '분명 남는 거래였는데, 마치고 나니 내 시간이 빠져 있나요?',
  '이미 하겠다고 해서, 손해가 보여도 끝까지 맡고 있나요?',
  '시작 비용은 계산했는데, 계속 배울 비용도 넣었나요?'),
 'saving':(
  '내 지출은 줄였는데, 함께 쓰는 돈에서 계획이 흐려지나요?',
  '작은 편의를 하나씩 더하다 보니, 남기려던 돈이 사라지나요?',
  '할인받은 금액은 기억나는데, 이번 달 잔액은 왜 그대로일까요?',
  '예전에 정한 자동결제, 지금의 나에게도 필요한가요?',
  '가계부는 자세한데, 다음 달에 바꿀 항목은 안 보이나요?'),
 'invest':(
  '내 판단을 지키는 것과, 새 사실을 거부하는 것은 다릅니다',
  '좋은 분석을 만든 뒤, 반대되는 자료도 같은 무게로 보나요?',
  '수익률 숫자 옆에, 실제로 빠져나갈 비용도 놓았나요?',
  '처음 세운 원칙을 지키느라, 달라진 자금 사정을 놓치나요?',
  '자료를 더 읽을수록, 결정할 기준이 오히려 늘어나나요?'),
 'work':(
  '맡은 일은 내 일인데, 방법 하나 바꿀 권한도 없나요?',
  '초안을 잠깐 고쳐 줬는데, 마무리까지 내 일이 됐나요?',
  '성과는 냈는데, 그 성과를 유지할 일이 더 쌓이나요?',
  '이번만 도운 일이, 다음부터 내 담당이 됐나요?',
  '준비를 더 하느라, 피드백받을 첫 결과가 늦어지나요?'),
 'exam':(
  '내 풀이에는 이유가 있는데, 채점 기준에서는 왜 빠질까요?',
  '설명할 때는 아는데, 시간 안에 답안으로 남기기 어렵나요?',
  '공부 시간은 채웠는데, 틀리는 문제는 그대로인가요?',
  '계획을 지키느라, 이미 아는 부분도 똑같이 반복하나요?',
  '해설을 읽으면 이해되는데, 덮으면 첫 줄이 막히나요?'),
 'love':(
  '함께 있고 싶은데, 만나는 방식까지 맞추려니 답답한가요?',
  '마음은 여러 번 표현했는데, 정작 바라는 말은 삼켰나요?',
  '잘해 준 일은 많은데, 받고 싶던 표현은 돌아오지 않나요?',
  '상대 사정은 이해했는데, 내 서운함은 언제 말하나요?',
  '상대를 이해할 이유를 찾다가, 내 마음을 뒤로 미루나요?'),
 'people':(
  '부탁 자체보다, 내 방식은 묻지 않는 태도가 불편한가요?',
  '조언만 하려 했는데, 해결될 때까지 내가 챙기고 있나요?',
  '즐겁게 챙긴 모임인데, 준비와 비용은 늘 내 몫인가요?',
  '싫다고 못 한 게 아니라, 한 번 한 약속을 못 놓는 건가요?',
  '왜 그랬는지 이해하려다가, 불편했다는 말은 사라지나요?'),
 'dir':(
  '자유로운 일을 원했는데, 혼자 책임지는 일만 늘어나나요?',
  '해보면 재미있는데, 계속할 일로 고르려니 다른가요?',
  '조건 좋은 길을 찾았는데, 그곳의 평범한 하루도 원하나요?',
  '여기까지 왔다는 이유로, 맞지 않는 다음 단계도 밟고 있나요?',
  '준비가 끝나야 바꿀 수 있다면, 언제 첫 경험을 해볼까요?'),
 'health':(
  '쉬는 날에도 내가 정리해야 마음이 놓이는 일이 남나요?',
  '가만히 쉬려다가, 눈에 보이는 작은 일을 또 시작하나요?',
  '빈 시간이 생겨도, 쓸모 있게 써야 할 것처럼 느끼나요?',
  '쉬기로 했는데, 부탁 하나 때문에 하루가 다시 채워지나요?',
  '회복 방법을 찾느라, 쉬는 시간까지 정보로 채우나요?'),
 'real_estate':(
  '내 마음에 드는 집인데, 함께 살 사람의 하루도 봤나요?',
  '고치면 좋아질 집, 고치는 동안의 생활도 계산했나요?',
  '가격은 좋은데, 매달 반복될 비용도 같은가요?',
  '한번 마음을 정해서, 새로 드러난 조건도 넘기고 있나요?',
  '자료는 많이 봤는데, 마지막으로 모르는 한 가지는 뭔가요?'),
}

from .free_reading_plain import CHAPTERS, SAY, ROLE_HABITS


def build(p):
    if r.boundary_action(p) or p.decision=='withdrawn':return None
    q=portrait.select(p);key='salary' if salary(p) else topic(p)
    item=lived(p,q);chapter,insight,question,before,after=CHAPTERS[key]
    roles=[q.primary]+([q.secondary] if q.secondary else [])
    proof=[]
    for group in roles:
        v=p.facts['role.'+group]['value']
        at='·'.join(v['stems']) or '없음';inside='·'.join(v['roots']) or '없음'
        proof.append(f'{group}({portrait.MEANINGS[group]}): 겉글자 {at}, 안쪽 글자 {inside}.')
    month=item['month']
    if month:
        gz=p.facts['natal.월주']['value']['gz']
        outer,inner=month['key']
        habits=list(dict.fromkeys([ROLE_HABITS[outer],ROLE_HABITS[inner]]))
        basis=f'태어난 달의 사주 글자는 {gz}입니다. 이 풀이에서는 '+', 그리고 '.join(habits)+'으로 해석했습니다. 위 예시에서 이런 마음이 드는지 비교해보세요. 실제로 겪은 일을 맞혔다고 단정하는 뜻은 아닙니다.'
    else:basis=proof[0]
    return dict(domain=key,headline=HEADLINES[key][r.GROUPS.index(q.primary)],scene=item['scene'],
        chapter=chapter,insight=insight,question=question,before=before,after=after,say=SAY[key],
        basis=basis,proofs=proof,roles=roles,evidence_ids=list(dict.fromkeys([*q.evidence_ids,*(['natal.월주','natal.월주.hidden','natal.월주.stem_role'] if month else [])])),ties=list(q.secondary_ties))
