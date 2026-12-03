"""Versioned editorial rules over calculated chart facts, never event predictions.

The adopted scope is role placement + seasonal support + total support + paired
roles. No school consensus, accuracy probability or expert approval is implied.
All rule IDs are reviewable; evidence and user answers remain separate.
"""
from .chart_synthesis import LABEL, POSITION, relation, section

VERSION = 'interpretation-plan-v4-direct-conversation'
ROLE = {
 '비겁': ('내 기준으로 결정하기', '남의 말에 바로 휩쓸리지 않고 내 선택을 지키는 데', '다만 도움까지 간섭으로 여기거나, 함께 정할 일도 혼자 결정한다면 관계에서 부담이 생길 수 있소.'),
 '식상': ('생각을 말과 결과로 보여주기', '생각만 하던 것을 설명하거나 직접 만들어 보는 데', '다만 말하거나 시작한 일이 늘어나면 마무리할 시간이 부족해질 수 있소.'),
 '재성': ('들일 비용과 얻을 것을 따져보기', '원하는 것과 실제로 쓸 수 있는 돈·시간을 비교하는 데', '다만 당장 얻을 것에 집중하면 이후에도 계속 들어갈 돈·시간을 놓칠 수 있소.'),
 '관성': ('맡은 책임과 약속 지키기', '기준이 분명한 일을 꾸준히 이어가는 데', '다만 거절하기 어려운 상황에서는 감당할 범위보다 많은 책임을 맡을 수 있소.'),
 '인성': ('충분히 이해하고 도움받기', '모르는 것을 배우고 다른 사람의 경험을 활용하는 데', '다만 준비와 확인을 계속하다 보면 직접 해볼 기회를 미룰 수 있소.'),
}
MODES = {
 'expressed_rooted': ('드러난 뜻과 안에 있는 뜻이 이어짐', '윗글자와 아래 글자 속에 같은 뜻이 함께 있소. 전통 해석에서는 밖으로 쓰는 방식과 익숙하게 기대는 방식이 이어진다고 읽소.', '익숙한 방법을 꾸준히 쓸 수 있다는 쪽으로 읽되, 다른 방법이 필요할 때도 같은 방식을 고집하는지는 따로 보오.'),
 'expressed_only': ('겉에 드러난 뜻을 받치는 조건 확인', '윗글자에는 있지만 아래 글자 속에는 같은 뜻이 없소. 전통 해석에서는 밖으로 드러나는 모습과 그것을 오래 이어갈 조건을 나누어 보오.', '할 수 있다고 말한 일과 실제로 쓸 수 있는 시간·도움이 맞는지가 중요하오. 지킬 조건이 갖춰져 있다면 이 배치만으로 무리한다고 판단하지 않소.'),
 'hidden_only': ('아래 글자 속에서 확인한 뜻', '윗글자에는 없고 아래 글자 속에 있소. 겉에 보이는 글자만 셌을 때 빠지는 뜻도 함께 살피는 근거요.', '글자가 놓인 위치만으로 실제 행동 방식을 알 수는 없소. 직접 알려 준 경험과 구분해서 읽소.'),
 'absent': ('없는 글자를 없는 능력으로 해석하지 않기', '확인한 글자에서는 이 뜻을 찾지 못했소. 이 항목만으로 그대의 행동 방식을 설명할 근거가 부족하오.', '못하는 일이라는 결론은 내리지 않소. 실제로 해온 방식과 다른 글자의 관계를 먼저 살피오.'),
}
# Pair order is canonical, independent of character or concern. The same chart
# relationship cannot change meaning merely because a different character speaks.
PAIRS = {
 ('비겁','식상'): '그대가 스스로 정한 생각을 다른 사람이 이해할 말이나 결과로 옮기는 성향으로 읽소. 내 기준이 분명해도 전달되지 않으면 함께 결정하기는 어렵소.',
 ('비겁','재성'): '그대가 원하는 선택과 그 선택에 드는 비용을 함께 읽소. 원하는 것을 지키더라도 함께 써야 할 돈·시간까지 정해 버리지는 않는지 보오.',
 ('비겁','관성'): '그대가 자기 방식대로 정하고 싶은 부분과 지켜야 하는 기준을 함께 읽소. 모두 따르거나 모두 거부하기보다 바꿀 수 있는 조건을 구분하는 것이 중요하오.',
 ('비겁','인성'): '그대가 스스로 결정하는 것과 도움을 받아 판단하는 것을 함께 읽소. 확인이 필요한 부분까지 혼자 정하거나, 내가 정할 일까지 남의 허락을 기다리는지 보오.',
 ('식상','재성'): '그대가 직접 해낸 결과를 다른 사람의 필요나 보상으로 이어가는 성향으로 읽소. 많이 만들거나 설명한 것과 상대에게 필요한 것은 다를 수 있소.',
 ('식상','관성'): '그대가 새롭게 말하고 바꾸려는 방식과 기존의 기준을 함께 읽소. 내용이 좋아도 전달 방식이나 서로 합의한 절차가 맞지 않으면 받아들여지기 어렵소.',
 ('식상','인성'): '그대에게 충분히 배우는 것과 직접 해보는 것 중 무엇이 먼저 필요한지 살피오. 더 알아야 하는 부분과 이미 아는 것으로 확인할 수 있는 부분을 나누는 것이 중요하오.',
 ('재성','관성'): '그대가 얻을 것과 그에 따라 맡아야 하는 책임을 함께 읽소. 보상이 늘어도 계속 지켜야 할 약속이 더 크게 늘면 부담이 될 수 있소.',
 ('재성','인성'): '그대가 당장 얻을 것과 앞으로를 위해 남겨 둘 시간·도움을 함께 읽소. 현재의 이익을 위해 배움이나 휴식을 계속 미루는지는 따로 살피오.',
 ('관성','인성'): '그대가 요구받는 책임을 배움과 도움으로 감당하는 성향으로 읽소. 책임만 늘고 필요한 정보나 도움이 따라오지 않는 상황과 구분하오.',
}

def role_id(group,mode):
    return 'role:'+str(tuple(ROLE).index(group))+':'+mode

def pair_key(a,b):
    return tuple(sorted((a,b),key=tuple(ROLE).index))

def pair_id(a,b):
    return 'pair:'+':'.join(str(tuple(ROLE).index(g)) for g in pair_key(a,b))

def catalog():
    rows=[dict(id=role_id(g,m),title=ROLE[g][0]+' · '+v[0],
               applies='역할='+g+' / 위치='+m,
               excludes='출생 시간을 모르면 시간의 글자를 넣지 않음. 실제 경험을 확인한 근거로 쓰지 않음.',
               rule=v[1],boundary=v[2]) for g in ROLE for m,v in MODES.items()]
    rows += [dict(id=pair_id(*k),title=ROLE[k[0]][0]+' + '+ROLE[k[1]][0],
                  applies='두 역할 중 어느 것도 absent가 아닐 때',excludes='한 역할이라도 계산 범위에 없으면 결합 해석 제외',rule=v,
                  boundary='글자가 함께 있다는 사실만으로 실제 성과나 갈등을 확정하지 않음') for k,v in PAIRS.items()]
    return rows

def role_reading(ctx,group):
    row=ctx.roles[group];title,benefit,cost=ROLE[group];mode=MODES[row.mode]
    return dict(id=role_id(group,row.mode),group=group,mode=row.mode,title=title,
                evidence=row.proof(),meaning=f'“{title}”에 관한 글자를 살폈소. '+mode[1],condition=mode[2],
                benefit=(f'그대가 이 방식을 쓸 때는 {benefit} 도움이 될 수 있소.' if row.mode!='absent' else '이 항목만으로 장점을 정하지 않겠소.'),
                cost=(cost if row.mode!='absent' else '이 뜻의 글자가 없다고 관련 능력이나 기회가 없다는 뜻은 아니오.'))

def build(ctx):
    """Fresh per call: rejected examples and new answers never reuse a stale plan."""
    from .concern_reading import NAMES, ANGLES, subject
    from .reading_journey import situation
    from .reading_scenarios import particle
    a,b=ctx.primary,ctx.secondary
    primary,secondary=role_reading(ctx,a),role_reading(ctx,b)
    key=pair_key(a,b);available=all(r['mode']!='absent' for r in (primary,secondary))
    pair=dict(id=pair_id(a,b) if available else None,
              meaning=PAIRS[key] if available else '두 역할 중 계산 범위에 없는 항목이 있어, 둘이 함께 작용한다는 설명은 하지 않겠소.',
              evidence=[primary['evidence'],secondary['evidence']])
    strength={'신강':'전체 계산에서는 나를 돕는 글자의 비중이 큰 편이오. 준비한 것을 어디에 써볼지까지 살피오.',
              '신약':'전체 계산에서는 나를 돕는 글자의 비중이 작은 편이오. 맡을 일과 실제로 받을 도움을 함께 살피오.',
              '중화':'전체 계산에서는 어느 한쪽으로 크게 기울지 않소. 더 많이 맡는 것보다 상황에 맞는 양을 정하는 쪽으로 읽소.'}[ctx.f.strength]
    seasonal=ctx.synthesis['season_support']
    support=(f'태어난 계절은 {ctx.synthesis["season"]}요. 계절만 보면 '+('나를 돕는 쪽이오.' if seasonal else '나를 돕는 쪽으로 계산되지 않았소.'))
    conflict=(seasonal and ctx.f.strength=='신약') or (not seasonal and ctx.f.strength=='신강')
    counter='계절만 본 결과와 전체 비중을 본 결과가 다르므로, 어느 하나만으로 강하거나 약하다고 정하지 않소.' if conflict else '전체 비중은 체력이나 의지를 재는 점수가 아니오. 실제로 감당한 경험이 다르면 그 경험을 먼저 보오.'
    from .reading_intent import orientation,meaning
    application=orientation(ctx)+' '+meaning(ctx)
    perspective=f'이 상담자는 같은 {NAMES[ctx.concern]} 고민에서도 {ANGLES[ctx.lens_id]}부터 살펴보오.'
    ids=[primary['id'],secondary['id']]+([pair['id']] if pair['id'] else [])
    most=max(r.counted for r in ctx.roles.values())
    ids=list(dict.fromkeys(ids+[role_id(r.group,r.mode) for r in ctx.roles.values() if r.counted==most]))
    return dict(version=VERSION,unit_ids=ids,primary=primary,secondary=secondary,pair=pair,
                support=dict(evidence=support,meaning=strength,counter=counter,conflicting=conflict),
                application=application,perspective=perspective,
                answers=[dict(a) for a in ctx.answers],unknown_hour=not ctx.f.hour_known,
                state='withdrawn' if ctx.revised else 'conditional',
                review_state='not_expert_reviewed',
                boundary='전통 사주 해석을 실제 상황과 비교하는 풀이요. 겪은 일이나 앞으로의 결과를 확인한 기록은 아니오.')

def overview(ctx,include_context=True):
    p=build(ctx)
    if ctx.revised:
        return section('맞지 않았던 설명은 거두겠소','앞선 예시가 실제와 다르다고 답했으므로 그 예시와 연결한 성향 판단은 보류하오. 계산한 글자는 같아도 실제 경험을 설명하는 방식은 다시 살펴야 하오.',ctx.action)
    from .reading_intent import orientation,meaning,supporting_details
    return ((section('지금 묻고 싶은 것부터',orientation(ctx)) if include_context else '')
            +section('이번 고민에서 나누어 읽을 점',meaning(ctx))
            +section('사주와 함께 읽으면',p['pair']['meaning'])
            +supporting_details(ctx))

def depth(ctx):
    p=build(ctx)
    if ctx.revised:return ''
    return (section('함께 나온 두 특징',p['pair']['meaning'])
            +section('계절과 전체 구성을 함께 보면',p['support']['evidence'],p['support']['meaning'],p['support']['counter'])
            +section('이 상담자가 먼저 살필 점',p['perspective'],p['application']))

def timing(ctx,period):
    """Compare the incoming role with its actual natal placement before advice."""
    from .constants import TEN_GOD_GROUP
    from .concern_reading import subject
    group=TEN_GOD_GROUP[period['ten_god']];r=role_reading(ctx,group)
    delta=relation(ctx.primary,group)
    bridge={'same':'그대의 고민에서 살핀 뜻이 이 기간의 글자에도 반복되오. 익숙한 방법이 여전히 도움이 되는지, 같은 불편을 반복하는지 함께 보오.',
            'produces':'그대의 고민에서 살핀 뜻이 이 기간의 글자에서 다음 단계로 이어지오. 준비하거나 결정한 것을 실제로 써보는 쪽으로 읽소.',
            'controls':'그대에게 이 두 뜻을 함께 적용하면, 늘리려는 것과 줄여야 하는 것을 나누어 보는 풀이요. 원하는 만큼 늘리기 전에 감당할 비용과 약속의 범위를 살피오.',
            'controlled_by':'그대가 바깥의 기준에 맞춰야 하는 조건을 함께 살피는 풀이요. 내 뜻대로 바꾸기 어려운 조건과 조정할 수 있는 조건을 나누어 보오.',
            'supported_by':'그대가 어떤 도움을 받을 수 있는지 함께 살피는 풀이요. 혼자 떠맡기보다 얻을 수 있는 정보와 실제 도움을 어떻게 쓸지 보오.'}[delta]
    return [bridge,f'태어난 사주에서 “{LABEL[group]}”은 '+({'absent':'확인되지 않았소. 이 기간에 그 능력이나 사건이 생긴다고 단정하지 않소.',
              'hidden_only':'아래 글자 속에만 있었소. 준비한 것을 쓸 기회가 실제로 생기는지 보오.',
              'expressed_only':'윗글자에만 있었소. 기대나 계획을 이어갈 조건도 함께 확인하오.',
              'expressed_rooted':'윗글자와 아래 글자 속에 함께 있었소. 익숙한 방법의 장점과 부담을 다시 살피오.'}[r['mode']]),
            '이 기간의 글자는 앞서 고른 고민을 읽는 참고 근거요. 질문의 주제를 바꾸거나 지금 결정을 내려야 한다는 뜻은 아니오.']
