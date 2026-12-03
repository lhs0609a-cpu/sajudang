"""Explain a real natal distinction and the advice it rules out."""
from . import rule_reading as r
from .rule_consultation import frame

MODES={
 'hidden_only':(
  '속으로 둔 기준과 실제로 전한 기준을 나눕니다',
  '이 역할은 겉글자에는 없고 안쪽 글자에 있습니다. 전통 해석에서는 기준을 안에 두는 모습으로 읽되, 실제로 말이 적거나 표현을 못 한다는 사실로 단정하지 않습니다.',
  '이미 충분히 말하고 있다면 더 표현하라는 조언을 반복할 이유가 없습니다. 상대가 내용을 이해했는지와 서로 같은 뜻으로 동의했는지가 다음 질문입니다.',
  '겉글자에도 같은 역할이 있었다면 기준을 꺼내는 단계보다, 꺼낸 기준을 계속 유지하거나 바꾸는 문제를 먼저 비교했을 것입니다.'),
 'expressed_only':(
  '분명히 말한 것과 계속 지킬 여건을 나눕니다',
  '이 역할은 겉글자에는 있지만 안쪽에서 받치는 글자는 없습니다. 전통 해석에서는 드러난 뜻과 지속할 기반을 따로 봅니다. 실제로 끈기가 없거나 실행할 능력이 없다는 뜻은 아닙니다.',
  '말을 더 강하게 하는 것보다 그 말을 지킬 시간·도움이 있는지 보세요. 이미 유지할 여건이 있다면 다시 준비시키기보다 실제로 써본 결과를 확인해야 합니다.',
  '안쪽에도 같은 역할이 있었다면 지속할 기반만 걱정하기보다, 이미 익숙한 방식을 이번에도 그대로 써야 하는지 비교했을 것입니다.'),
 'expressed_rooted':(
  '없는 능력을 채우기보다, 이미 쓰는 기준을 점검합니다',
  '이 역할은 겉글자와 안쪽 글자에서 모두 확인됩니다. 전통 해석에서는 기준을 꺼내는 쪽과 유지하는 쪽을 함께 읽습니다. 실제로 언제나 잘하고 있다는 보증은 아닙니다.',
  '처음부터 표현법이나 준비법을 모르는 사람으로 설명하지 않습니다. 이미 잘 쓰는 기준이 있는데도 같은 고민이 남는다면, 상황이 바뀌었는데 예전 방식만 계속 적용하는지 비교하세요.',
  '안쪽에만 있었다면 아직 전하지 않은 기준을, 겉에만 있었다면 지킬 여건을 먼저 물었을 것입니다. 여기서는 둘 다 확인되므로 그 질문만 반복하지 않습니다.'),
}

def select(p,q):
    if not q.secondary or p.decision=='withdrawn' or r.boundary_action(p):return None
    group=q.secondary;v=p.facts['role.'+group]['value'];mode=v['mode']
    if mode not in MODES:return None
    title,meaning,correction,alternative=MODES[mode]
    f=frame(p,group)
    positions=lambda values:'·'.join(values) if values else '없음'
    proof=f'함께 읽은 {group}: 겉글자 {positions(v["stems"])} / 안쪽 글자 {positions(v["roots"])}.'
    return dict(group=group,mode=mode,title=title,proof=proof,meaning=meaning,
        correction=correction,alternative=alternative,focus=f.finish,
        evidence_ids=['role.'+group],
        question=f'이번 고민에서는 “{f.finish}”에 적용합니다. 머릿속 기준, 실제로 전한 내용, 유지할 여건 중 어느 단계까지 확인했는지 비교해 보세요.')

def render(p,q):
    item=select(p,q)
    if not item:return ''
    from .paid_reading_offer import topic
    from .reading_next_step import moment
    key=topic(p)
    from .salary_context import applies as salary
    is_salary=salary(p)
    salary_moment={
        'hidden_only':'완료한 결과와 평가에 반영하기로 확인한 결과를 나눠 보세요. 좋은 피드백을 받은 사실만으로 급여에 반영된다는 약속까지 생기지는 않습니다.',
        'expressed_only':'평가에 반영된다는 말은 들었는데 기존 업무가 그대로 남아 있나요? 새 성과를 약속하기 전에 그 성과를 낼 시간과 조정할 업무를 함께 확인하세요.',
        'expressed_rooted':'성과를 인정받고 보상에 반영해 온 경험이 있다면 요구하는 법부터 다시 배우라고 하지 않습니다. 새 책임에도 기존 평가 조건이 그대로 맞는지 확인하세요.',
    }
    correction={
        'saving':'이미 남길 금액을 정하고 실제로 지키고 있다면 목표부터 다시 세울 필요는 없습니다. 계획과 잔액이 달랐던 달만 골라, 비정기 비용과 결제 시점의 차이를 확인하세요.',
        'exam':'이미 자료 없이 풀고 답안을 점검하고 있다면 준비법을 모르는 사람으로 읽지 않습니다. 실제 답안에서 반복해서 빠진 부분이 있는지를 기준으로 다음 연습을 정하세요.',
        'invest':'이미 투입 자금과 손익·비용을 구분했다면 같은 확인을 반복할 필요는 없습니다. 실제로 달라진 자금 조건이 있을 때 그 부분부터 검토하세요.',
        'health':'이미 쉬는 시간과 방해를 나누고 있다면 새 기록까지 숙제로 더하지 않아도 됩니다. 도움이 된 방식을 유지할 여건이 달라졌는지만 보세요.',
        'real_estate':'문서와 실제 생활 조건을 이미 확인했다면 막연히 더 알아보라고 하지 않겠습니다. 아직 동의하지 않은 비용 분담이나 확인되지 않은 조건이 남았는지를 좁혀 보세요.',
    }.get(key,item['correction'])
    return ('<div class="portrait-specificity" data-natal-distinction="'+item['mode']+'">'+
        r.section('여기까지 읽었다면, 이 차이 하나는 놓치지 마세요',salary_moment[item['mode']] if is_salary else moment(key,item['mode']))+
        r.section('이미 다르게 하고 있다면, 조언도 달라져야 합니다',correction)+
        '<details><summary>이 질문을 고른 사주 배치와 다른 경우의 차이</summary>'+
        r.section('같은 조합이어도, 이 사주에서 조언이 달라지는 이유',item['title'],item['proof'],item['meaning'])+
        r.section('이 배치가 아니었다면 질문도 달라집니다',item['alternative'])+
        r.section('이번 고민에 연결한 기준',item['question'],*([item['correction']] if correction!=item['correction'] else []))+'</details></div>')
