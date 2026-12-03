"""Expose what changes the reading: placement, disclosed stage and real evidence.

The chart proposes a checking order. It never confirms that an agreement,
resource, motive or outcome exists. Paid fields stay out of free serializers.
"""
from . import rule_reading as r
from .rule_consultation import frame, choice


def build(p):
    if r.boundary_action(p):
        return None
    from .paid_decision_brief import select
    from .paid_pair_decisions import select as pair_select
    from .free_reading_cases import choose
    actual=select(p)
    if not actual:
        return None
    f=frame(p)
    pair=pair_select(p)
    scene=choose(p)
    route=actual['route']
    titles={
        'A':'기대를 확인된 조건으로 바꾸는 순서',
        'B':'정한 조건을 실제로 지킬 여건을 보는 순서',
        'trial':'이미 확인한 것은 유지하고 달라진 부분만 보는 순서',
    }
    checks={
        'A':f'{f.document}에서 “{f.finish}”에 관해 실제로 확인한 말과 내 예상으로 남은 부분을 나눠보세요. 이미 확인한 항목은 다시 준비하지 않습니다.',
        'B':f'“{f.finish}” 항목을 정했다면 이제 “{f.support}”까지 가능한지 비교해보세요. 여건이 달라졌다면 같은 약속을 더 크게 하기보다 범위를 조정합니다.',
        'trial':f'“{f.finish}” 항목을 실제로 확인했고 유지할 여건도 있다면 작은 한 번에 적용해보세요. 아직 확인하지 않았다면 갖췄다고 가정하지 않고 그 빈칸부터 살핍니다.',
    }
    # Different natal placements change the question; missing roles are never
    # interpreted as absent abilities or missing real-life resources.
    placement={
        'hidden_only':f'“{f.finish}”에 해당하는 역할은 사주 안쪽에 있고 겉글자에는 없습니다. 이 차이를 생활에 비춰볼 때는 혼자 정한 기준과 밖에서도 확인된 약속을 나눕니다.',
        'expressed_only':f'“{f.finish}”에 해당하는 역할은 겉글자에 있고 안쪽 받침은 확인되지 않습니다. 시작할 수 있다는 말과 다음에도 이어갈 조건을 별도로 비교합니다.',
        'expressed_rooted':f'“{f.finish}”에 해당하는 역할은 겉과 안쪽에 함께 있습니다. 처음부터 부족하다고 놓기보다 이미 사용한 방식이 달라진 상황에도 맞는지 묻습니다.',
        'absent':f'“{f.finish}”에 해당하는 글자는 이번 원국에서 확인되지 않습니다. 실제 능력이나 준비가 없다는 뜻이 아니므로, {f.document}에 남은 사실로 먼저 확인합니다.',
    }[p.role['mode']]
    stage=choice(p,'choice4')
    disclosure={
        'unclear':'아직 모르는 조건이 있다고 답했으므로, 답을 들으면 선택이 달라질 질문을 먼저 확인합니다.',
        'shared':'함께 결정할 사람과 생각이 다르다고 답했으므로, 혼자 더 준비하기보다 서로 동의한 범위와 남은 차이를 구분합니다.',
        'ready':'조건은 알지만 결정이 어렵다고 답했으므로, 정보를 더 모으기 전에 이미 아는 조건 중 감당하기 어려운 부담부터 비교합니다. 알고 있다는 답을 상대와 합의했다는 뜻으로 읽지는 않습니다.',
    }.get(stage,'')
    if stage=='shared':
        checks[route]=f'“{f.finish}”에서 각자가 동의한 부분과 생각이 다른 부분을 나눠보세요. 함께 부담할 범위는 상대의 답을 듣고 정하며, 혼자 더 준비한 것으로 그 답을 대신하지 않습니다.'
    elif stage=='ready':
        checks[route]=f'이미 아는 “{f.finish}”의 조건 중 받아들이기 어려운 비용이나 부담 하나를 골라보세요. 그 부담을 줄일 수 있는지와 지금 범위로 감당할지를 나눠 비교합니다.'
    case=actual['case']
    # This is the actual selected interpretation, not a fresh marketing claim.
    preview=pair['preview'] if pair else case.a_when.split('. ',1)[0]+'.'
    return dict(route=route,title=titles[route],first_check=checks[route],placement=placement,
        disclosure=disclosure,reason=actual['reason'],scene=scene.scene,scene_title=scene.title,
        case=case,pair=pair,preview=preview,key=actual['key'],evidence_ids=actual['evidence_ids'])


def free_fields(p):
    item=build(p)
    if not item:return None
    return {k:item[k] for k in ('route','title','first_check','placement','disclosure','reason','scene','scene_title','evidence_ids')}
