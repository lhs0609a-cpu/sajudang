"""Translate paid calculation chapters into bounded, concern-specific comparisons."""
from . import rule_reading as r
from .rule_consultation import frame
from .constants import ELEMENT_OF_GAN, TEN_GOD_GROUP, ten_god, HIDDEN


def element_role(f, element):
    stem=next(s for s,e in ELEMENT_OF_GAN.items() if e==element)
    return TEN_GOD_GROUP[ten_god(stem,f.day_gan)]


def weak(f,p):
    if r.boundary_action(p):return r.section('지금 지킬 선택',r.boundary_action(p))
    values=f.elements
    minimum=min(values.values())
    elements=[e for e,n in values.items() if n==minimum]
    body=''
    for element in elements:
        group=element_role(f,element);context=frame(p,group)
        mode=p.facts['role.'+group]['value']['mode']
        body+=r.section(element+'의 작은 비중을 이번 고민에 적용하면',
            f'이 오행은 이번 고민에서 {p.term(group)}에 대응합니다. 다른 오행보다 값이 작다는 사실과 실제로 {r.particle(context.finish,("이","가"))} 부족하다는 판단은 구분합니다.',
            (f'원국에 해당 역할이 확인되지 않아도 {context.document}에서 이미 해낸 사실이 있다면 그 사실을 우선합니다. 없는 글자를 만들려 하기보다 지금 가진 조건이 어디까지 적용되는지 봅니다.' if mode=='absent' else
             f'이 역할의 글자는 실제로 존재합니다. {context.document}에서 조건을 정한 부분과 아직 정하지 않은 부분을 나누면, 작은 비중을 생활 전체의 결함으로 확대하지 않을 수 있습니다.'),
            f'이미 {r.particle(context.finish,("을","를"))} 확인하고 유지하고 있다면 이 항목을 고칠 과제로 삼지 않습니다. 아직 확인하지 못했다면 정보를 더할 대상은 오행의 숫자가 아니라 그 실제 조건입니다.')
    return body


def support(f,p):
    if not f.yongsin:
        return r.section('보완 방향을 하나로 정하지 않은 이유','보완 오행을 확정하지 못한 경우에는 특정 역할을 더 키우라는 결론도 내리지 않습니다. 직접 확인한 여건과 이번 고민의 핵심 기준을 우선합니다.')
    group=element_role(f,f.yongsin);context=frame(p,group);main=frame(p)
    if r.boundary_action(p):
        return r.section('이번에는 실천 과제로 바꾸지 않습니다',r.boundary_action(p))
    body=r.section('보완 방향이 실제 선택에서 뜻하는 것',
        f'{r.particle(f.yongsin,("을","를"))} 보완 방향으로 읽으면 이번 고민에서는 {r.particle(context.finish,("을","를"))} 함께 확인하게 됩니다. 특정 색이나 물건을 더하면 결과가 좋아진다는 뜻은 아닙니다.')
    if group==p.target:
        body+=r.section('고민의 중심과 보완 방향이 같을 때',
            f'핵심 해석과 이 계산이 모두 {r.particle(main.finish,("을","를"))} 가리킵니다. 두 번 나온다고 독립적인 증거 두 개가 생긴 것은 아닙니다. 같은 확인을 반복하기보다 실제 답을 받은 뒤 다음 선택을 정합니다.')
    else:
        body+=r.section('원하는 결과와 받쳐야 할 조건을 나누면',
            f'이번에 바라는 중심은 {main.finish}이고, 보완 방향에서 함께 보는 것은 {context.finish}입니다. 앞의 결과를 더 요구하기 전에 뒤의 조건이 그 결과와 함께 가능한지 비교합니다.',
            f'{context.document}에서 이미 충족한 부분은 유지합니다. 이 조건을 늘리는 것이 오히려 {main.finish}에 필요한 시간이나 자원을 줄인다면, 보완이라는 이름으로 무조건 더하지 않습니다.')
    body+=r.section('바뀌었는지 확인할 기준',
        f'한 가지 조건을 바꿨다면 {main.document}에서 실제 결과가 달라졌는지 봅니다. 달라지지 않았다면 보완이 부족했다며 같은 노력을 계속 요구하지 않고 다른 사실을 확인합니다.')
    return body


def relationships(p):
    if r.boundary_action(p):return r.section('지금 지킬 선택',r.boundary_action(p))
    rows=[v['value'] for k,v in p.facts.items() if k.startswith('contact.')]
    if not rows:
        return r.section('부딪히는 글자가 없다는 결과의 의미',
            '표시한 충·합·반복이 없다는 것은 이 계산 항목에서 별도의 연결을 채택하지 않았다는 뜻입니다. 실제 갈등이 없거나 모든 선택이 순조롭다는 뜻은 아닙니다.',
            f'이번 고민은 {frame(p).document}에서 확인한 조건과 앞서 읽은 역할의 배치로 판단합니다. 실제로 문제가 생겼다면 없는 충을 이유로 만들지 않고, 달라진 요청이나 여건부터 확인합니다.')
    body=''
    day=p.facts['natal.일주']['value']['gan']
    for row in rows:
        groups=list(dict.fromkeys(TEN_GOD_GROUP[ten_god(HIDDEN[j][0][0],day)] for j in row['branches']))
        contexts=[frame(p,g) for g in groups]
        names=' · '.join(row['positions'])
        if len(contexts)==1:
            question=f'두 자리가 모두 {contexts[0].finish}에 연결됩니다. 서로 다른 문제가 두 개라고 늘려 읽기보다 같은 기준을 상황마다 다르게 적용하는지 비교합니다.'
        else:
            question=f'{r.particle(contexts[0].finish,("과","와"))} {r.particle(contexts[1].finish,("을","를"))} 함께 살펴봅니다. 한쪽을 지키려다 다른 쪽이 어려워진 실제 장면이 있는지 확인합니다.'
        operator={
            'clash':'두 조건을 동시에 지키기 어려운 경우에는 바꿀 범위와 결정할 사람을 나눕니다. 실제 충돌이 없다면 사건이 생길 것이라고 기다릴 이유가 없습니다.',
            'join':'함께 맞춰야 할 조건이 있다면 각자의 동의와 역할을 확인합니다. 합이라는 이유로 상대가 같은 뜻을 갖고 있다고 추정하지 않습니다.',
            'repeat':'비슷한 상황이 되풀이됐을 때 유지된 조건과 달라진 조건을 나눕니다. 글자가 반복된다는 사실만으로 같은 사건도 반복될 것이라고 단정하지 않습니다.',
        }[row['relation']]
        from .exam_context import active
        if active(p):
            operator={
                'clash':'두 준비 항목에 필요한 시간이나 비용이 겹친다면 실제 평가 비중과 마감을 기준으로 조정합니다. 계산에 충이 있다는 이유로 시험의 실패를 예상하지 않습니다.',
                'join':'함께 준비해야 할 항목이 있다면 한쪽만 끝내고 다른 쪽을 놓치지 않았는지 확인합니다. 합이 있다는 사실로 합격이나 도움을 보장하지 않습니다.',
                'repeat':'같은 조건에서 다시 풀었을 때 유지된 풀이와 반복된 오류를 나눕니다. 글자의 반복을 실제 시험 결과의 반복으로 해석하지 않습니다.',
            }[row['relation']]
        body+=r.section(names+'의 연결을 생활에서 확인하려면',question,operator)
    return body
