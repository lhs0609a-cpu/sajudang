"""A complete, readable decision brief derived from the consultation plan."""
from html import escape
from . import rule_reading as r
from . import rule_consultation as consultation


def takeaway(p):
    """One concrete answer, shared by the opening and the paid continuation."""
    from .counselor_focus import select
    focus=select(p)
    return focus['answer'] if focus else rule_takeaway(p)


def rule_takeaway(p):
    """Preserve the calculated condition underneath each counseling method."""
    boundary = r.boundary_action(p)
    if boundary:
        return boundary
    from . import exam_context
    if exam_context.active(p):return exam_context.takeaway(p)
    f = consultation.frame(p)
    return {
        'hidden_unexpressed': f'{r.particle(f.finish, ("은", "는"))} 마음속 기대에서 서로 확인한 약속으로 바꿔야 합니다.',
        'supply_without_target': f'{r.particle(f.start, ("을", "를"))} 해내도, {r.particle(f.finish, ("이", "가"))} 저절로 따라오지는 않습니다.',
        'visible_unrooted': f'한 번의 약속을 계속 지키려면, {r.particle(f.support, ("이", "가"))} 필요합니다.',
        'support_shortfall': f'지금 더할 것은 맡을 양보다 {f.support}입니다.',
        'constrained': f'{r.particle(f.finish, ("을", "를"))} 지키려면, 부딪히는 다른 약속부터 조정해야 합니다.',
        'supported': f'{r.particle(f.finish, ("을", "를"))} 실제로 확인했다면, 그 범위 안에서 작게 실행해 볼 수 있습니다.',
        'unobserved': f'{r.particle(f.finish, ("이", "가"))} 부족한지는 사주의 빈칸만으로 알 수 없습니다. 실제 기록이 먼저입니다.',
        'period_only': f'시기의 변화가 {r.particle(f.finish, ("을", "를"))} 대신 정해 주지는 않습니다. 실제로 달라진 조건부터 봅니다.',
    }[p.decision]


def recognition(p):
    """Expose a worked scene as an example, never as a discovered biography."""
    if r.boundary_action(p):
        return ''
    from .free_reading_cases import choose
    case = choose(p)
    answers = [p.facts[i]['value']['answer'] for i in p.packet['user_disclosure_ids']]
    body = ''
    if answers:
        body += '<p class="brief-context">직접 고른 상황 · ' + escape(' · '.join(answers[:2])) + '</p>'
    body += '<section class="brief-recognition" aria-label="내 고민에 비춰 볼 장면">'
    body += '<p class="brief-eyebrow">내 경험과 비교해 볼 예시</p>'
    body += r.section(case.title, case.scene)
    body += '</section>'
    return body


def comparison(p):
    """Compare observable conditions, without claiming the reader has met them."""
    f = consultation.frame(p)
    if r.boundary_action(p):
        return []
    from . import exam_context
    if exam_context.active(p):return exam_context.comparison(p)
    if p.decision in ('visible_unrooted', 'support_shortfall'):
        return [
            ('받쳐 줄 여건이 있다면', f'{f.support}까지 마련되어 있다면, {r.particle(f.finish, ("을", "를"))} 적용할 범위를 작게 정해 볼 수 있습니다.'),
            ('여건이 아직 없다면', f'{f.finish}만 먼저 약속하면 {r.particle(f.cost, ("이", "가"))} 남을 수 있습니다. 시작 전에 필요한 사람과 시간을 함께 정하는 쪽입니다.'),
        ]
    if p.decision == 'constrained':
        return [
            ('다른 약속과 함께 지킬 수 있다면', f'{r.particle(f.finish, ("을", "를"))} 실제로 지킬 범위가 확보된 것입니다. 그 범위 안에서 적용해 볼 수 있습니다.'),
            ('기존 약속과 부딪힌다면', f'{f.document}에서 충돌하는 항목부터 조정합니다. 그대로 더 맡으면 {r.particle(f.cost, ("이", "가"))} 남을 수 있습니다.'),
        ]
    if p.decision == 'hidden_unexpressed':
        return [
            ('생각을 말이나 기록으로 꺼냈다면', f'{r.particle(f.finish, ("을", "를"))} {f.document}에서 확인할 수 있다면, 이제 정한 내용이 실제로 지켜지는지 볼 차례입니다.'),
            ('나만 알고 있는 기준이라면', f'{r.particle(f.start, ("을", "를"))} 정했더라도 {r.particle(f.finish, ("이", "가"))} 기대 속에만 남아 있을 수 있습니다. 바라는 내용을 확인 가능한 말로 바꾸는 것이 먼저입니다.'),
        ]
    if p.decision == 'supply_without_target':
        return [
            ('노력 뒤의 조건까지 정해졌다면', f'{f.start} 다음에 {r.particle(f.finish, ("이", "가"))} 어떻게 이어지는지 확인했다면, 원국에서 해당 역할이 보이지 않는다는 이유로 그 연결을 부정하지 않습니다.'),
            ('시작만 정해져 있다면', f'{r.particle(f.start, ("을", "를"))} 더 늘려도 {r.particle(f.finish, ("이", "가"))} 자동으로 따라오지는 않습니다. 두 단계 사이에 빠진 합의나 기준을 먼저 살펴봅니다.'),
        ]
    if p.decision in ('unobserved', 'period_only'):
        return [
            ('실제 기록에서 확인된다면', f'{f.document}에 있는 사실을 우선합니다. 사주에서 역할이 보이지 않는다는 이유로 {r.particle(f.finish, ("이", "가"))} 부족하다고 해석하지 않습니다.'),
            ('아직 확인하지 못했다면', ('올해나 대운의 글자가 실제 변화를 보장하지는 않습니다. ' if p.decision == 'period_only' else '사주의 빈칸만으로 유리하거나 불리한 선택을 정할 수는 없습니다. ') + f'{f.document}에서 확인한 내용과 아직 모르는 내용을 나누어 판단을 열어 둡니다.'),
        ]
    return [
        ('말과 실제 조건이 일치한다면', f'{f.document}에서 {r.particle(f.finish, ("이", "가"))} 확인되고 실제로도 지켜진다면, 이 부분을 계속 문제로 볼 이유는 없습니다. 다음 선택은 그 이후에 생긴 차이를 기준으로 비교합니다.'),
        ('기대만 있고 확인한 조건이 없다면', f'{r.particle(f.start, ("을", "를"))} 더 늘리기 전에 {r.particle(f.finish, ("을", "를"))} 확인하는 순서입니다. 빠진 채로 넘어가면 {r.particle(f.cost, ("이", "가"))} 남을 수 있습니다.'),
    ]


def render(p):
    boundary = r.boundary_action(p)
    if not boundary:
        from .counselor_focus import free
        focused=free(p)
        if focused:return focused
    body = '<section class="free-decision-brief" data-free-decision-brief="complete" aria-label="내 고민의 핵심 답">'
    body += '<p class="brief-eyebrow">이번 ' + escape(r.NAMES[p.packet['concern']]) + ' 고민의 핵심</p>'
    body += '<h2>' + escape(takeaway(p)) + '</h2>'
    if boundary:
        return body + '</section>'
    body += '<p class="brief-context">사주에서 먼저 살필 지점으로 읽었습니다. 실제 경험과 맞는지는 아래 장면과 조건으로 확인해 보세요.</p>'
    body += recognition(p)
    body += '<div class="brief-comparison">'
    for title, text in comparison(p):
        body += '<section><h3>' + escape(title) + '</h3><p>' + escape(text) + '</p></section>'
    body += '</div><div class="brief-action">'
    body += r.section('지금 확인할 한 가지', consultation.action(p)) + '</div>'
    body += '<details class="reading-evidence"><summary>이 답을 고른 사주 근거와 달라지는 조건</summary>'
    body += r.section('이 순서로 읽은 이유', consultation.reason(p))
    body += r.section('이 설명이 맞지 않는 경우', consultation.counter(p))
    return body + '</details></section>'
