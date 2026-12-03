"""Free depth: explicit answers first, natal perspectives as revisable hypotheses."""
DOMAINS={
 'saving':('생활비와 지원·구매에 쓸 수 있는 여유','최근 실제 지출 내역','도움이나 지출을 함께 결정하는 사람'),
 'money':('현재 조건으로 더 맡을 수 있는 업무','맡은 범위와 보상 결정 기준','보상을 결정하는 사람'),
 'biz':('이번 거래에 더 쓸 수 있는 시간과 비용','처음 합의한 범위와 추가 요청','요청 범위와 조건을 결정하는 고객'),
 'invest':('생활에 필요한 자금과 감당 가능한 위험','비용을 포함한 실제 손익과 미확인 위험','자료를 확인해줄 수 있는 담당자'),
 'work':('기존 업무를 마칠 시간과 새 역할을 확인할 여유','실제 업무와 우선순위','업무와 역할을 조정하는 사람'),
 'exam':('생활 일정 안에서 확보할 수 있는 학습 시간','혼자 풀 때 실제로 막히는 부분','학습 일정이나 피드백을 함께 조정할 사람'),
 'love':('대화에 쓸 수 있는 시간과 마음의 여유','최근 있었던 행동과 서로 확인한 약속','대화와 행동을 함께 바꿔야 하는 상대'),
 'people':('부탁에 응할 수 있는 시간과 부담','실제로 있었던 요청과 거절 이후의 변화','부탁하거나 역할을 나누는 사람'),
 'dir':('현재 생활을 유지하며 시험할 시간과 비용','새 길에서 반복하게 될 실제 생활','경험 기회를 함께 정할 수 있는 사람'),
 'health':('쉬는 시간과 내가 계속 맡고 있는 책임','휴식을 끊는 실제 연락과 마감','연락과 책임을 나눌 사람'),
 'real_estate':('계속 감당할 주거 비용과 생활의 여유','실제 비용과 이동·생활 조건','주거 선택을 함께 결정하는 사람'),
}
ROLE={
 '비겁':('내가 고를 수 있는 범위','다른 사람이 권한 방법 말고 내가 선택할 수 있는 대안이 남아 있는지', '허락을 구해야 하는 부분과 내가 정할 수 있는 부분을 나눠봅니다.'),
 '식상':('내 뜻을 전하는 방식','내가 바라는 것이 행동과 말로 구체적으로 드러났는지', '설명을 더하기 전에 전달하려는 핵심 한 가지를 적어봅니다.'),
 '재성':('실제로 남는 결과','쓴 시간과 비용에 비해 무엇이 실제로 달라졌는지', '기대했던 결과와 확인된 결과를 따로 놓고 비교합니다.'),
 '관성':('약속과 맡은 범위','처음 합의한 책임보다 내가 떠맡은 범위가 넓어지지 않았는지', '이미 약속한 일과 아직 새로 합의할 일을 구분합니다.'),
 '인성':('판단에 필요한 이해','결정을 바꿀 정보가 더 필요한지 아니면 같은 내용을 다시 확인하는지', '알면 선택이 달라질 질문 한 가지를 남기고 그 답부터 확인합니다.'),
}

def constraints(topic):
 resource,facts,others=DOMAINS[topic]
 return [
  dict(id='resource',label='시간·돈·여유가 실제로 부족해요',insight=f'지금 알려준 제약은 {resource}입니다. 마음을 다잡으면 해결된다고 해석하지 않고 실행의 크기부터 조정합니다.',action=f'{resource}를 먼저 적고, 그 범위 안에서 가능한 가장 작은 행동 하나를 정해보세요.'),
  dict(id='facts',label='판단할 정보가 아직 부족해요',insight=f'확인이 필요한 것은 {facts}입니다. 아직 모르는 상태를 망설이는 성격의 증거로 삼지 않습니다.',action=f'{facts} 중 답을 알면 선택이 달라질 항목 하나를 골라 확인해보세요.'),
  dict(id='others',label='상대의 협의나 응답이 필요해요',insight=f'이번 행동에는 {others}의 응답도 필요하다는 답입니다. 혼자 노력해서 결과까지 보장해야 하는 상황으로 읽지 않습니다.',action=f'{others}에게 확인할 질문과 답을 기다릴 시점을 따로 정해보세요.'),
  dict(id='unknown',label='다른 조건이거나 아직 모르겠어요',insight='실행을 막는 조건을 아직 특정하지 않았습니다. 시간·돈·상대 반응 중 하나를 임의로 원인으로 정하지 않습니다.',action='지금 고른 이유가 드러났던 실제 장면 하나를 떠올리고, 그때 가능했던 선택부터 적어보세요.'),
 ]

def depth(p,item,topic,c,reason):
 from .personal_portrait import select
 from .self_knowledge_synthesis import natal
 from .self_problem_editorial import editorial
 e=editorial(topic,c,reason)
 q=select(p);a=ROLE[q.primary];b=ROLE.get(q.secondary)
 from .problem_application import get
 first=get(topic,q.primary)
 second=get(topic,q.secondary) if q.secondary else None
 n=natal(p,q)
 placement={
  'hidden_only':'계산에서는 이 역할이 겉글자보다 안쪽에 있습니다. 겉으로 한 말뿐 아니라 아직 표현하지 않은 기준도 비교하는 관점입니다.',
  'expressed_only':'계산에서는 이 역할이 겉글자에 있고 안쪽 받침은 확인되지 않습니다. 밖으로 보인 행동과 계속 감당할 여유를 따로 비교하는 관점입니다.',
  'expressed_rooted':'계산에서는 이 역할이 겉과 안쪽에 함께 있습니다. 자연스럽게 택한 행동인지, 기대에 맞추느라 이어가는 행동인지 나눠 보는 관점입니다.',
 }.get(n['mode'],'계산에서 확인한 역할의 범위 안에서 비교할 관점을 제안합니다.')
 outer=get(topic,n['month']);inner=get(topic,n['day'])
 if n['month']==n['day']:
  application=f'사주 관점이 경험과 맞는다면, 밖에서와 가까운 생활에서 모두 다음 질문을 비교해보세요. “{outer["question"]}” {outer["action"]} 같은 기준을 써도 실제 부담이 같은지는 따로 확인합니다.'
 else:
  application=f'사주 관점이 경험과 맞는다면, 밖에서 맡은 일에서는 “{outer["question"]}”, 가까운 생활에서는 “{inner["question"]}”를 나누어 비교해보세요. 이번 한 번에는 {first["action"]}'
 return dict(
  scene=e['scene'],
  perspective=f'“{reason["label"]}”라는 답에서 비교할 질문은 “{first["question"]}”입니다. {placement}',
  comparison=(f'“{first["question"]}”에 답한 뒤에도 막힌다면 다음 질문은 “{second["question"]}”입니다. {second["action"]} 직접 고른 이유를 다른 성향으로 바꾸는 설명은 아닙니다.' if second and second!=first else '뚜렷하지 않은 두 번째 동기를 덧붙이지 않습니다. 제안한 관점과 다른 실제 경험이 있다면 그 경험을 우선합니다.'),
  check=f'{first["action"]} 이번 고민의 선택인 “{c["choices"][0]}”와 “{c["choices"][1]}”를 이 기준으로 비교하되, 확인되지 않은 사정까지 추측하지 않습니다.',
  boundary=f'실제로는 “{e["alternative"]}”에 더 가깝다면 지금의 설명 대신 이유를 바꿔 읽어야 합니다. {c["stop"]}',
  basis=item['basis'],roles=[q.primary,q.secondary],
  first_action=reason['action']+' '+application,
 )

def constraint_step(topic,value):
 resource,facts,others=DOMAINS[topic]
 return {
  'resource':f'먼저 {resource}를 확인하고 지금 유지해야 할 몫을 남깁니다. 그 범위를 넘는 실행은 약속하지 말고 더 작은 시도나 다음 시점을 선택합니다.',
  'facts':f'먼저 {facts}를 확인할 질문과 출처를 정합니다. 답이 없는 동안에는 되돌리기 어려운 선택을 확정하지 않고, 확인 후에 두 선택을 다시 비교합니다.',
  'others':f'먼저 {others}에게 요청할 조정과 답을 받을 시점을 정합니다. 수락·거절·무응답을 구분하고, 답이 없다는 것을 동의로 간주해 내 몫을 늘리지 않습니다.',
  'unknown':'현재 제약을 아직 특정하지 않았으므로 다음 방법을 확정된 처방으로 적용하지 않습니다. 실제 장면에서 무엇이 막혔는지 먼저 확인합니다.',
 }.get(value)
