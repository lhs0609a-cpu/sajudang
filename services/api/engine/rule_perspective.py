"""Character viewpoints are comparisons, not names attached to shared advice."""
from . import rule_reading as r, rule_consultation as c
from .constants import TEN_GOD_GROUP,ELEMENT_OF_GAN,ten_god


def observation(p,axis):
    g=p.lens_group;role=p.facts['role.'+g]['value'];f=c.frame(p,g)
    subject=p.term(g)
    if axis=='balance':
        b=p.facts['chart.balance']['value'];element=b['balancing_element']
        if not element:return '보완할 조건을 정하는 근거','이 계산에서는 별도의 보완 오행을 확정하지 않았습니다.','부족해 보인다는 이유만으로 특정 역할을 더하라고 읽지 않습니다.'
        gan=next(k for k,v in ELEMENT_OF_GAN.items() if v==element)
        other=TEN_GOD_GROUP[ten_god(gan,p.facts['natal.일주']['value']['gan'])];obj=c.frame(p,other)
        return ('이미 많은 것과 보완할 것',f'강약과 오행 분포를 함께 계산한 보완 오행은 {element}입니다. 이번 고민에서는 {p.term(other)}에 해당합니다.',
                f'{r.particle(obj.finish,("을","를"))} 현재 계획에서 어떻게 마련할지 비교합니다. 가장 적은 오행을 무조건 늘리는 설명과는 구분합니다.')
    if axis=='strength':
        s=p.facts['chart.strength']['value']
        support=sum(p.facts['role.'+x]['value']['counted'] for x in ('비겁','인성'))
        load=sum(p.facts['role.'+x]['value']['counted'] for x in ('식상','재성','관성'))
        thin=s['classification']=='신약' and load>support
        finding=f'받치는 역할 {support}개와 밖으로 쓰는 역할 {load}개를 전체 강약과 함께 비교했습니다.'
        meaning=(f'이번에는 {r.particle(f.support,("을","를"))} 확보하기 전에 맡을 양을 늘리지 않는 쪽에 무게를 둡니다.' if thin else
                 f'이 계산만으로 감당할 힘이 부족하다고 읽을 근거는 없습니다. {r.particle(f.finish,("을","를"))} 실제로 쓰고 있는지부터 봅니다.')
        return '맡을 양과 받칠 여건',finding,meaning
    if axis=='calendar':
        d=p.facts['period.annual']['value'];obj=c.frame(p,d['group'])
        return ('올해의 질문과 긴 시기의 질문',f'{d["year"]}년의 윗글자는 {p.term(d["group"])}에 해당합니다.',
                f'올해에는 {r.particle(obj.finish,("을","를"))} 확인할 조건으로 놓습니다. 10년 전체의 설명을 올해 안에 모두 일어날 일처럼 줄이지 않습니다.')
    if axis=='period':
        ids=[k for k in ('period.current_decade','period.next_decade') if k in p.facts]
        if not ids:return '아직 정할 수 없는 시기','현재 계산 범위에는 비교할 대운이 없습니다.','날짜를 만들어 행동의 근거로 삼지 않습니다.'
        values=[p.facts[k]['value'] for k in ids]
        matched=[d for d in values if d['group']==g]
        if matched:
            d=matched[0]
            finding=f'{d["start_year"]}~{d["end_year"]}년의 윗글자는 {subject}에 해당합니다.'
            meaning=f'{r.particle(f.finish,("을","를"))} 살필 시기와 {r.particle(f.support,("을","를"))} 마련할 일을 나눕니다. 시기가 왔다는 이유만으로 준비가 끝난 것은 아닙니다.'
        else:
            finding=f'현재·다음 대운의 윗글자는 {r.particle(subject,("과","와"))} 다른 역할입니다.'
            meaning=f'{r.particle(f.finish,("을","를"))} 대운이 대신 만들어 준다고 읽지 않습니다. 이 조건은 지금의 {r.particle(f.document,("으로","로"))} 따로 확인해야 합니다.'
        return '때를 기다릴 일과 지금 확인할 일',finding,meaning
    if axis in ('season','roots','hidden','expression','positions'):
        if axis=='season':
            active=role['season'];finding=f'{subject}의 글자'+('가 태어난 달의 중심을 차지합니다.' if active else '는 태어난 달의 중심 글자가 아닙니다.')
            meaning=f'{r.particle(f.finish,("을","를"))} '+('다른 조건을 정할 때도 먼저 비교합니다.' if active else '사주 전체를 설명하는 가장 큰 특징으로 확대하지 않습니다.')
        elif axis=='roots':
            active=bool(role['main_roots']);finding=f'{subject}의 중심 뿌리는 {len(role["main_roots"])}곳입니다.'
            meaning=f'{r.particle(f.support,("을","를"))} '+('이미 마련한 경험이 있는지 비교합니다.' if active else '겉으로 정한 계획과 별도로 확인합니다.')
        elif axis=='expression':
            active=bool(role['stems']);finding=f'{subject}의 글자는 윗줄 {len(role["stems"])}곳에 드러납니다.'
            meaning=f'{r.particle(f.finish,("을","를"))} '+('말로 정하는 단계와 실제로 지키는 단계를 나누어 봅니다.' if active else '마음속 생각에서 확인 가능한 말로 옮겼는지 살핍니다.')
        else:
            places='·'.join(role['roots']) or '확인된 위치 없음'
            finding=f'{subject}의 안쪽 글자 위치는 {places}입니다.'
            meaning=f'{r.particle(f.start,("과","와"))} {r.particle(f.finish,("을","를"))} 한 가지로 묶지 않습니다. 겉에 보이는 설명만으로 안쪽 조건까지 갖췄다고 판단하지 않기 때문입니다.'
        return subject+'의 드러남과 받침',finding,meaning
    if axis=='day_branch':
        value=p.facts['natal.일주.hidden']['value'];main=max(value,key=lambda x:x['weight']);group=TEN_GOD_GROUP[main['ten_god']]
        obj=c.frame(p,group)
        return ('가장 가까운 생활의 조건',f'태어난 날의 아래 중심 글자는 {p.term(group)}에 해당합니다.',
                f'같은 고민이라도 일상에서는 {r.particle(obj.finish,("을","를"))} 어떻게 정하는지 비교합니다. 가까운 사람의 마음을 대신 추측하는 근거로 쓰지는 않습니다.')
    if axis=='contacts':
        hits=[v['value'] for k,v in p.facts.items() if k.startswith('contact.')]
        clash=[x for x in hits if x['relation']=='clash'];joins=[x for x in hits if x['relation']=='join']
        if clash:
            places='·'.join(clash[0]['positions'])
            return ('한꺼번에 지키기 어려운 조건',f'{places}의 아래 글자가 맞부딪히는 조합입니다.',
                    f'생활에서 비교할 것은 {r.particle(f.start,("과","와"))} {r.particle(f.finish,("이","가"))} 서로를 막는지입니다. 실제 충돌이 없다면 다툼을 가정하지 않습니다.')
        if joins:
            return ('함께 정해야 하는 조건',f'{"·".join(joins[0]["positions"])}의 아래 글자가 짝을 이루는 조합입니다.',
                    f'{r.particle(f.finish,("을","를"))} 다른 사람의 약속과 함께 정해야 하는지 비교합니다. 합이 있다는 사실만으로 상대의 동의를 대신할 수는 없습니다.')
        return ('관계가 없다는 계산도 반영합니다','원래 글자끼리 직접 맞부딪히거나 짝을 이루는 조합은 없습니다.',
                f'{r.particle(f.finish,("을","를"))} 주변 갈등 탓으로 돌릴 근거를 억지로 더하지 않습니다.')
    if axis=='roles':
        counts={x:p.facts['role.'+x]['value']['counted'] for x in r.GROUPS};high=max(counts.values());leaders=[x for x,n in counts.items() if n==high]
        names='·'.join(p.term(x) for x in leaders)
        return ('많이 쓰는 역할과 원하는 결과',f'겉글자와 중심 글자 집계에서 {names} 쪽이 각각 {high}개로 가장 많습니다.',
                f'그 역할을 많이 갖췄다는 것과 이번에 바라는 {r.particle(c.frame(p).finish,("을","를"))} 얻는 것은 별개입니다. 출발에서 결과까지 빠진 단계가 있는지 비교합니다.')
    if axis in ('relations','controls'):
        other=p.source if axis=='relations' else p.controller;v=p.facts['role.'+other]['value']
        return ('연결할 조건' if axis=='relations' else '먼저 조정할 제약',
                f'{r.particle(subject,("과","와"))} 함께 볼 {p.term(other)}의 글자는 윗줄 {len(v["stems"])}곳, 안쪽 {len(v["roots"])}곳입니다.',
                f'{r.particle(f.finish,("을","를"))} 정할 때 {r.particle(c.frame(p,other).finish,("을","를"))} '+('함께 준비했는지 봅니다.' if axis=='relations' else '어디까지 지킬 수 있는지 비교합니다.'))
    group={'agency':'비겁','resources':'재성','production':'식상','support':'인성'}[axis]
    other=c.frame(p,group);v=p.facts['role.'+group]['value']
    return (p.term(group)+'의 실제 조건',f'{p.term(group)}의 글자는 윗줄 {len(v["stems"])}곳과 안쪽 {len(v["roots"])}곳에서 확인됩니다.',
            f'{r.particle(other.document,("을","를"))} 기준으로 {r.particle(other.start,("과","와"))} {r.particle(other.finish,("을","를"))} 구분합니다. '+
            ('이 역할이 없는 사람으로 읽지 않고, 이미 있는 조건을 어떻게 쓸지 봅니다.' if v['mode']!='absent' else '사주에서 보이지 않는 부분은 실제 기록으로 확인합니다.'))


def render(p):
    lead=r.section('이 상담자가 추가로 살핀 관점',f'이번에 추가로 비교한 중심은 {p.term(p.lens_group)}입니다.')
    f=c.frame(p,p.lens_group)
    if p.decision!='withdrawn':
        from .teaser_story import story
        lead+=r.section('첫풀이에서 짚은 함정을 더 살펴보면',story(p,'2').sentence,f.cost,
            r.boundary_action(p) or f'{f.document}에서 {r.particle(f.start,("과","와"))} {r.particle(f.finish,("을","를"))} 따로 확인해 보세요. 뒤의 조건까지 정해져 있다면 이 함정이 있다고 단정하지 않습니다.')
    body=''
    # Each character has a different ordered triple of analytical axes. All
    # three comparisons must be visible; a hidden evidence dump is not variety.
    for axis in p.packet['character']['axes']:
        title,finding,meaning=observation(p,axis)
        body+=r.section(title,finding,meaning)
    return lead+body
