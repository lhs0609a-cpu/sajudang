"""A concrete promise for the actual two-case comparison in depth.bridge."""
from .rule_consultation import frame,choice

QUESTIONS={
 'money':'다음에도 더 일하고 덜 받지 않으려면, 어떤 순간에 조건을 다시 꺼내야 할까요?',
 'saving':'큰 낭비는 없는데 왜 돈이 안 남을까요? 더 아끼기 전에 확인할 차이가 있습니다.',
 'invest':'예상한 수익과 실제 손익이 다를 때, 아직 확인하지 못한 비용은 무엇일까요?',
 'work':'잘해서 맡긴다는데 왜 부담만 늘까요? 다음 일을 받기 전에 바꿔야 할 조건을 봅니다.',
 'exam':'준비를 더하기 전에, 실제 평가에 필요한 조건 중 무엇이 빠졌는지 볼까요?',
 'love':'이미 말했는데 또 내가 기다린다면, 더 설명할 때일까요, 다른 판단을 할 때일까요?',
 'people':'거절했는데 결국 또 내 몫이라면, 다음 부탁에 어디까지 답해야 할까요?',
 'dir':'더 준비할까요, 선택을 막는 생활 조건부터 바꿀까요?',
 'health':'쉬기로 했는데 쉬지 못한다면, 비울 시간과 남은 의무를 어떻게 나눌까요?',
 'real_estate':'마음에 드는 집인데 망설여진다면, 모르는 조건과 감당하기 어려운 조건을 어떻게 구분할까요?',
}

def topic(p):
    key=p.packet['concern']
    if key=='money':
        if choice(p,'choice')=='invest':return 'invest'
        if choice(p,'choice')=='estate':return 'real_estate'
        if choice(p,'choice3')=='keep':return 'saving'
    if key=='work' and choice(p,'choice')=='exam':return 'exam'
    return key

def preview(p):
    from .paid_pair_decisions import select
    personal=select(p)
    if personal:return personal['preview']
    from .paid_decision_brief import select as decision
    item=decision(p)
    return item['case'].a_when if item else ''

def offer(p):
    from .counselor_focus import select
    focus=select(p)
    if focus:
        return focus['next_question'],('무료에서는 '+focus['route']['title']+'를 읽었습니다. 상세에서는 “'+focus['route']['case'].question+
            '”를 실제 조건·감수할 비용·돌아온 답 이후의 대응으로 나눠 읽습니다.')
    from .paid_decision_brief import deliverable, select as decision
    concrete=deliverable(p)
    answer=decision(p)
    question=answer['case'].question if answer else QUESTIONS[topic(p)]
    from .paid_pair_decisions import select
    personal=select(p)
    if personal:
        return question,(
            concrete+' '+
            f'특히 “{personal["reversal"]}”에는 앞의 조언을 어떻게 바꿔야 하는지 따로 짚습니다.')
    return question,concrete
