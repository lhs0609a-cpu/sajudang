"""Concern-specific tradeoffs, selected priority, and falsifying observations.

The natal rule orders questions. Actual records decide whether its application
holds. No investment, clinical, legal, or relationship outcome is predicted.
"""
from . import rule_reading as r
from .rule_consultation import frame
from .paid_reading_offer import topic

# Two paths are legitimate alternatives, not an inevitable event prediction.
# Each row: A title, A tradeoff, B title, B tradeoff, evidence, revision condition.
CASES={
 'money':(
  '받을 대가를 먼저 분명히 하는 선택',
  '금액·평가 기준·지급 시점이 서로 다르게 이해된 상태라면, 일을 더 하는 것만으로 차이는 없어지지 않습니다. 먼저 묻는 대화는 불편할 수 있지만 내가 기대한 몫이 실제 약속인지 확인할 수 있습니다. 상대가 아직 동의하지 않은 조건은 받을 돈으로 계산하지 않습니다.',
  '이미 정한 대가를 지킬 수 있게 부담을 조정하는 선택',
  '대가가 명확한데 추가 업무나 다른 지출 때문에 남지 않는다면 같은 보상 대화를 반복해도 핵심은 그대로입니다. 원래 범위를 지키거나 추가 부담을 줄이는 선택은 처리하는 양을 줄일 수 있지만, 무엇 때문에 몫이 사라지는지 구분하게 해줍니다.',
  '처음 정한 범위와 보상 / 나중에 추가된 일 / 실제 받은 금액을 같은 한 건으로 맞춰 보세요. 서로 다른 달이나 서로 다른 일을 섞으면 약속 문제와 비용 문제를 구분하기 어렵습니다.',
  '약속이 분명하고 추가 부담도 없는데 결과가 다르다면, 이 두 설명으로 원인을 확정하지 않습니다. 실제 정산 오류나 외부 조건처럼 사주 밖의 사실을 확인해야 합니다.'),
 'saving':(
  '남기려는 금액부터 정하는 선택',
  '수입이 들어온 뒤 남는 것을 저축하겠다고만 생각했다면 남길 금액이 생활비와 계속 경쟁합니다. 먼저 남길 몫을 정하면 선택 기준이 생기지만, 필수 지출을 확인하지 않고 큰 금액을 정하면 유지하기 어렵습니다.',
  '이미 정한 저축을 밀어내는 지출을 구분하는 선택',
  '목표가 분명해도 다른 사람과의 지출 약속이나 반복 결제가 계속 바뀌면 목표를 더 높이는 것은 부담만 늘릴 수 있습니다. 바꿀 수 있는 지출과 지금 바꿀 수 없는 지출을 나누면 유지 가능한 기준을 다시 정할 수 있습니다.',
  '같은 기간의 실제 수입 / 필수 지출 / 조정 가능한 지출 / 남은 금액을 맞춰 보세요. 예상 수입이나 아직 받지 않은 지원금은 실제 입금과 구분합니다.',
  '필수 지출만으로 수입이 부족하다면 의지가 약하거나 목표를 잘못 세웠다는 해석을 멈춥니다. 숫자로 확인된 생활 제약을 먼저 다뤄야 합니다.'),
 'invest':(
  '확정한 손익과 아직 변하는 평가액을 나누는 선택',
  '평가액을 이미 쓸 수 있는 돈처럼 생각하고 있다면 먼저 숫자의 성격을 분리해야 합니다. 구분하는 동안 기회가 달라질 수는 있지만, 사주를 근거로 그 불확실성을 없어진 것으로 취급할 수는 없습니다.',
  '다른 지출 약속이 판단을 재촉하는지 보는 선택',
  '손익의 뜻을 이미 구분한다면 같은 설명을 더 읽는 것보다 생활비나 다른 지급 약속 때문에 결정을 서두르고 있는지 확인할 필요가 있습니다. 이 비교는 특정 자산의 매수·매도나 수익을 추천하는 판단이 아닙니다.',
  '투입한 자금 / 확정된 손익 / 아직 변하는 평가액 / 확인된 비용 / 별도로 지켜야 할 지급 약속을 구분하세요. 값이 오를 것이라는 예상으로 빈칸을 채우지 않습니다.',
  '구체적인 투자 판단은 실제 위험과 재무 조건을 확인해야 합니다. 사주 배치나 이 비교만으로 손실 원인을 설명하거나 거래 결론을 정하지 않습니다.'),
 'work':(
  '내 역할과 평가 기준을 다시 맞추는 선택',
  '무엇을 끝내면 되는지와 누가 판단하는지가 다르다면 더 열심히 할수록 추가 요청도 늘 수 있습니다. 역할을 먼저 맞추면 책임 범위가 분명해지지만, 상대가 기대한 모든 일을 받아들이지 않는 대화가 필요할 수 있습니다.',
  '역할은 유지하되 실행을 막는 권한·시간을 조정하는 선택',
  '완료 기준이 이미 분명하다면 역할을 다시 설명하는 것보다 승인 절차나 다른 업무가 진행을 막는지 살펴야 합니다. 일정이나 권한을 조정하면 다른 사람과의 협의가 필요하지만, 개인의 성실함으로 해결할 수 없는 지점을 드러낼 수 있습니다.',
  '요청받은 결과 / 완료로 인정할 사람과 기준 / 내 권한으로 결정하지 못해 멈춘 단계 / 동시에 맡은 일을 한 작업 기준으로 비교하세요.',
  '권한과 시간을 조정해도 업무 내용 자체가 맞지 않는다면, 같은 조정만 반복하지 않습니다. 역할의 조건과 그 일을 계속하고 싶은 마음은 별개의 질문입니다.'),
 'exam':(
  '무엇을 알아야 하는지보다 무엇을 풀어야 하는지 확인하는 선택',
  '읽을 때 이해한 내용과 제한된 조건에서 직접 써낸 답은 다를 수 있습니다. 작은 문제를 먼저 풀면 빈칸이 드러나 불편할 수 있지만, 전체 내용을 처음부터 반복할지 특정 부분만 복습할지 구분할 수 있습니다.',
  '필요한 범위를 알지만 지키지 못하는 일정을 조정하는 선택',
  '무엇을 복습할지 이미 안다면 새 자료를 더하는 것보다 과목 수나 다른 일정 때문에 복습 시간이 사라지는지 보아야 합니다. 범위를 줄이면 빠지는 내용이 생기므로 실제 평가 기준과 접수 조건을 함께 확인해야 합니다.',
  '보지 않고 풀어낸 답 / 막힌 부분 / 실제로 다시 풀 시간 / 공식 평가·접수 조건을 나눠 적으세요. 공부한 시간만으로 준비가 됐다고 판단하지 않습니다.',
  '학습 방식이나 생활 여건을 바꿔도 어려움이 남는다면 사주로 능력이나 합격 여부를 단정하지 않습니다. 실제 답안과 적절한 학습 피드백을 우선합니다.'),
 'love':(
  '서로 같은 약속을 한 것인지 확인하는 선택',
  '나는 연락을 기대했고 상대는 정한 날 만나는 것으로 충분하다고 생각했다면, 애정을 더 증명하려는 행동만 늘려도 서로 부족하게 느낄 수 있습니다. 바라는 행동을 말하면 기대 차이가 드러나지만 상대가 같은 약속을 원하지 않을 가능성도 알게 됩니다.',
  '약속은 같지만 지키기 어려운 여건을 조정하는 선택',
  '상대가 무엇을 바라는지 이미 안다면 같은 요청을 반복하기보다 가능한 시간이나 다른 책임을 함께 봐야 합니다. 빈도나 방식을 바꾸는 것이 도움이 될 수 있지만, 한 사람만 계속 양보해야 유지되는 합의라면 그 부담도 남겨야 합니다.',
  '실제로 한 요청 / 상대가 동의한 말 / 그 뒤 확인한 행동 / 지키기 어려웠던 사정을 나눠 보세요. 사주로 상대의 숨은 마음을 대신 채우지 않습니다.',
  '상대가 명확히 거절했거나 관계를 이어갈 뜻이 없다고 밝혔다면 설득 방법을 더 찾는 비교를 멈춥니다. 연락·만남에 대한 경계와 실제 의사가 해석보다 우선합니다.'),
 'people':(
  '한 번의 도움과 계속 맡을 역할을 다시 나누는 선택',
  '내가 잠깐 도운 일을 상대가 고정된 몫으로 생각했다면, 다음 부탁마다 거절하는 것만으로는 기대 차이가 남을 수 있습니다. 앞으로 맡을 범위를 말하면 어색해질 수 있지만 도움의 끝을 서로 알 수 있습니다.',
  '합의한 역할을 유지할 권한과 분담을 조정하는 선택',
  '누가 무엇을 맡는지 이미 정했다면 역할을 다시 말하기보다 결정권이나 빠진 사람의 몫 때문에 내 부담이 늘어나는지 봅니다. 나눌 사람이 없다는 사실도 문제의 일부이며 내가 더 잘하면 해결된다고 대신 책임질 필요는 없습니다.',
  '처음 받은 부탁 / 내가 동의한 범위 / 이후 추가된 요구 / 내가 바꿀 권한이 있는 부분을 나눠 보세요. 상대가 서운해한다는 사실만으로 내 동의가 새로 생기는 것은 아닙니다.',
  '명확하게 말한 경계가 계속 무시된다면 표현을 더 잘하는 문제로만 읽지 않습니다. 같은 설명을 반복하기보다 실제로 지켜지는 관계인지 판단할 자료가 필요합니다.'),
 'dir':(
  '선택을 가를 경험을 먼저 만드는 선택',
  '내게 맞는 길인지 설명만으로 확신하려 한다면 자료가 늘어도 비슷한 질문으로 돌아올 수 있습니다. 작은 실제 작업은 낯설고 서툴 수 있지만, 좋아하는 이미지와 반복하고 싶은 생활을 나눌 단서가 됩니다.',
  '하고 싶은 길을 시험할 생활 여건부터 마련하는 선택',
  '해보고 싶은 작업이 구체적인데 시간과 비용이 없다면 실행력이 부족하다고 다그쳐도 시험할 자리가 생기지 않습니다. 기존 생활을 유지하며 가능한 크기를 정하면 속도는 느릴 수 있지만 감당하지 못할 전환을 피할 여지가 생깁니다.',
  '아직 모르는 일의 실제 모습 / 직접 해본 작은 작업 / 반복할 마음이 남은 부분 / 지금 쓸 수 있는 시간과 비용을 구분하세요.',
  '지금은 생활 여건상 시도할 수 없다면 실행하지 못한 나를 탓하지 않습니다. 먼저 여건을 만들 문제인지, 그 길 자체를 원하지 않는 것인지 따로 남깁니다.'),
 'health':(
  '쉬려는 시간과 그 시간을 쓰는 방식을 확인하는 선택',
  '시간을 비웠지만 밀린 일을 처리하는 시간으로 쓰고 있다면 휴식 방법을 더 찾는 것만으로는 여유가 생기지 않을 수 있습니다. 이 비교는 생활 일정을 살피는 것이며 증상이나 건강 상태를 평가하지 않습니다.',
  '쉬는 시간에 들어오는 요청과 의무를 나누는 선택',
  '어떻게 쉬고 싶은지 이미 아는데 계속 호출된다면 개인의 의지보다 누가 대신 맡을지와 나중에 답할 일을 나눠야 할 수 있습니다. 실제로 나눌 수 없는 여건도 있으므로 한 번에 모두 해결해야 하는 과제로 만들지 않습니다.',
  '쉬려고 비운 시간 / 자발적으로 채운 일 / 다른 사람이 요청한 일 / 도움을 받아야 줄일 일을 구분합니다. 기록 자체가 부담이면 하지 않아도 됩니다.',
  '몸의 증상이나 치료에 관한 판단은 이 풀이의 범위가 아닙니다. 생활 조정으로 설명을 끝내거나 필요한 진료를 미루지 않습니다.'),
 'real_estate':(
  '아직 확인하지 않은 조건을 먼저 찾는 선택',
  '마음에 든 이유는 분명해도 문서나 실제 생활 조건을 확인하지 않았다면 후보를 더 보는 것만으로 빈칸이 채워지지 않습니다. 확인 과정에서 기대와 다른 사실이 나올 수 있지만, 모르는 조건을 괜찮은 조건으로 계산하지 않게 됩니다.',
  '확인한 조건을 함께 감당할 수 있는지 비교하는 선택',
  '후보의 조건을 이미 알고 있다면 가족의 이동·비용 분담·계속 필요한 부담이 함께 가능한지 봐야 합니다. 더 좋은 후보를 찾는 일과 서로의 생활 기준을 합의하는 일은 다른 과정입니다.',
  '확인한 문서 / 아직 설명으로만 들은 내용 / 처음 필요한 비용 / 계속 필요한 비용 / 함께 사는 사람의 생활 조건을 나눠 보세요.',
  '권리·세금·대출·계약의 판단은 실제 자료와 해당 전문가 확인이 필요합니다. 사주가 후보나 거래 시점의 정답을 정해주는 근거로 사용되지 않습니다.'),
}

PRIORITIES={
 'unobserved':('A','사주에서 확인되지 않은 역할을 있다고 가정하지 않고, 실제 기록으로 빈칸을 확인하는 순서를 택했습니다.'),
 'period_only':('A','해당 역할이 시기에서 보인다는 이유만으로 생활에서도 달라졌다고 보지 않습니다. 실제로 생긴 변화가 있는지 먼저 확인합니다.'),
 'supply_without_target':('A','앞단계의 역할과 결과 역할 사이에 차이가 있어, 노력의 양보다 결과로 이어지는 조건을 먼저 확인합니다.'),
 'hidden_unexpressed':('A','결과 역할이 안쪽에는 있지만 겉으로 드러나지 않아, 속으로 기대한 기준과 실제로 확인된 기준을 나누는 순서를 택했습니다.'),
 'visible_unrooted':('B','결과 역할이 겉에는 있지만 안쪽 받침은 없어, 같은 말을 더 하는 것보다 유지할 여건을 먼저 비교합니다.'),
 'support_shortfall':('B','계산상 받치는 역할보다 밖으로 쓰는 역할의 부담을 먼저 살펴야 하므로, 새 약속보다 실제로 유지할 여건을 앞에 놓았습니다.'),
 'constrained':('B','원하는 결과를 제약하는 역할이 선택 근거에 포함되어, 이미 정한 조건과 다른 부담이 함께 가능한지 먼저 비교합니다.'),
 'supported':('trial','해당 역할의 표현과 받침이 함께 확인됩니다. 부족한 것으로 가정해 다시 준비시키기보다 이미 가진 조건을 실제로 쓰는 작은 확인을 우선합니다.'),
}

def select(p):
    if p.decision=='withdrawn' or r.boundary_action(p):return None
    key=topic(p);row=CASES[key]
    route,reason=PRIORITIES[p.decision]
    return dict(topic=key,route=route,reason=reason,row=row,evidence_ids=list(p.evidence_ids))

def interaction(p):
    """Different supporting/competing placements alter how to check a route."""
    start=frame(p,p.source);limit=frame(p,p.controller)
    source=p.facts['role.'+p.source]['value']
    controller=p.facts['role.'+p.controller]['value']
    first={
      'expressed_rooted':f'“{start.finish}”에 해당하는 역할은 겉과 안쪽에 함께 있습니다. 앞단계부터 부족하다고 가정하지 않습니다. 이미 해낸 것 한 건을 놓고, 그것이 이번 결과까지 이어졌는지를 확인하는 편이 이 배치에 맞는 질문입니다.',
      'hidden_only':f'“{start.finish}”에 해당하는 역할은 안쪽에 있습니다. 속으로 준비한 내용과 실제로 꺼내 사용한 내용을 구분합니다. 더 준비하기 전에 지금 가진 것을 써본 흔적이 있는지 확인해야, 준비 부족과 전달되지 않은 준비를 혼동하지 않습니다.',
      'expressed_only':f'“{start.finish}”에 해당하는 역할은 겉에는 있지만 안쪽 받침은 없습니다. 계획이나 설명이 있다는 사실과 실제로 반복해 해낸 사실을 나눕니다. 더 큰 약속을 하기 전에 같은 범위의 작은 한 건을 끝낼 여건이 있었는지 확인합니다.',
      'absent':f'“{start.finish}”에 해당하는 역할은 이 원국에서 확인되지 않습니다. 그렇다고 실제 준비나 능력이 없다는 뜻은 아닙니다. 사주로 빈칸을 채우지 않고, 이미 해낸 일이나 실제로 사용할 수 있는 자료로 앞단계의 상태를 확인해야 합니다.',
    }[source['mode']]
    if controller['season']:
        second=f'다른 부담을 뜻하는 역할이 태어난 달의 중심에도 있어 “{limit.finish}”을 뒤늦게 확인할 부수 조건으로만 두지 않습니다. A에서 원하는 기준을 정할 때 B의 부담도 함께 가능한지 봅니다. 실제로 두 조건이 충돌하지 않는다면 이 제약을 문제의 원인으로 삼지 않습니다.'
    elif controller['mode']=='absent':
        second=f'“{limit.finish}”에 해당하는 제약 역할은 원국에서 확인되지 않습니다. 따라서 다른 부담이 반드시 막고 있다고 설명하지 않습니다. 실제로 막힌 사실이 있을 때만 B를 선택할 근거가 생기며, 없으면 제약을 억지로 찾지 않습니다.'
    elif controller['mode']=='hidden_only':
        second=f'“{limit.finish}”에 해당하는 역할은 안쪽에서 확인됩니다. 밖으로 합의한 의무와 내가 속으로 더 지켜야 한다고 생각한 의무를 나눠 봅니다. 내가 중요하게 여기는 기준이라도 상대와 약속한 범위인지는 별도로 확인해야 합니다.'
    else:
        second=f'“{limit.finish}”에 해당하는 역할은 겉으로 드러나지만 태어난 달의 중심은 아닙니다. 눈에 띄는 다른 부담이 있다는 이유만으로 모든 문제를 그 탓으로 돌리지 않습니다. 이번 한 건을 실제로 막은 일정이나 조건이 있었을 때 B를 검토합니다.'
    return dict(source=first,constraint=second,evidence_ids=['role.'+p.source,'role.'+p.controller])

def render(p,*,include_evidence=True):
    item=select(p)
    if not item:return ''
    stop=item['row'][-1]
    from .paid_decision_brief import select as decision_select
    actual=decision_select(p)
    body='<div class="paid-decision-comparison" data-paid-route="'+actual['route']+'">'
    from .counselor_focus import paid as counselor_comparison
    focused=counselor_comparison(p)
    body+=focused
    if focused:
        # The worked decision is already complete above. Keep its detailed
        # natal derivation available without repeating every case in the body.
        from .paid_chart_thesis import render as chart_thesis
        body+='<details class="paid-comparison-evidence"><summary>이 선택을 제안한 원국과 자리별 근거</summary>'+chart_thesis(p)+'</details>'
        return body+r.section('이 비교만으로 판단하지 않을 경우',stop)+'</div>'
    from .paid_signature import render as signature
    body+=signature(p)
    from .paid_pair_decisions import render as pair_decision
    individual=pair_decision(p,include_evidence=include_evidence)
    if individual:
        body+=individual
    from .paid_decision_brief import render as decision_brief
    body+=decision_brief(p)
    body+=r.section('이 비교만으로 판단하지 않을 경우',stop)
    # One worked follow-up carries the decision. Do not restate the same A/B
    # choice in a second generic comparison (which also lost salary context).
    detail=interaction(p)
    body+='<details class="paid-comparison-evidence"><summary>앞단계와 제약의 배치를 함께 읽은 근거</summary>'
    body+=r.section('앞단계와 다른 부담',detail['source'],detail['constraint'])
    if include_evidence:
        for group in dict.fromkeys((p.target,p.source,p.controller)):
            body+=r.section(p.term(group),r.proof(p,group))
    return body+'</details></div>'
