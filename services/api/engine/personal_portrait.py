"""Natal-evidence selection -> authored portrait -> concern application.

Ranking is an explicit editorial priority among computed symbolic roles, not a
psychometric score. Birth ID, name, stated problem, and current year cannot
select a natal personality. Equal evidence is reported, never randomised.
"""
from dataclasses import dataclass, replace
from html import escape
from . import rule_reading as r
from .constants import TEN_GOD_GROUP
from .portrait_library import (PATTERNS, PLACEMENTS, APPLICATIONS, COUNTERS,
                              LEADING, GOD_DETAILS, SAVING, EXAMS, INVESTING,
                              GROUNDED_PAIRS, VISIBLE_REWARD)

from . import portrait_combinations as combinations
from . import portrait_month_library as month_library
from . import portrait_position_library as position_library
from . import portrait_lived_reading as lived

VERSION = 'personal-portrait-v8-natal-distinction'
MEANINGS = {'비겁':'내 기준으로 결정하는 힘', '식상':'생각을 말과 결과로 꺼내는 힘',
            '재성':'시간과 돈을 쓰고 남는 몫을 보는 힘', '관성':'맡은 역할과 약속을 지키는 힘',
            '인성':'이유를 이해하고 배움을 쌓는 힘'}


@dataclass(frozen=True)
class Portrait:
    primary: str
    secondary: str | None
    pattern_key: tuple
    mode: str
    counter: str | None
    gods: tuple
    evidence_ids: tuple
    secondary_ties: tuple
    variant: str

    @property
    def pattern(self):
        if self.variant=='both_grounded':return GROUNDED_PAIRS[self.pattern_key]
        if self.variant=='reward_expressed':return VISIBLE_REWARD
        return PATTERNS[self.pattern_key]


def rank(v):
    # Calendar position first, main branch roots next, then visible expression.
    # The day position is a tie-breaker, not a claim about observed behaviour.
    return (int(v['season']), len(v['main_roots']), len(v['stems']),
            int('일주' in v['main_roots']), len(v['roots']))


def select(p):
    roles={g:p.facts['role.'+g]['value'] for g in r.GROUPS}
    present=[g for g in r.GROUPS if roles[g]['mode']!='absent']
    ordered=sorted(present,key=lambda g:rank(roles[g]),reverse=True)
    primary=ordered[0]
    # A minor hidden component alone cannot license a second central tendency.
    eligible=[g for g in ordered[1:] if roles[g]['main_roots'] or roles[g]['stems']]
    secondary=eligible[0] if eligible else None
    ties=tuple(g for g in eligible if rank(roles[g])==rank(roles[secondary])) if secondary else ()
    key=tuple(g for g in r.GROUPS if g in (primary,secondary))
    controller=r.GROUPS[(r.GROUPS.index(primary)-2)%5]
    remaining=[g for g in ordered if g not in key]
    counter=controller if controller in remaining else remaining[0] if remaining else None
    ids=['role.'+g for g in (*key,*([counter] if counter else []))]
    counts={}
    for ident,row in p.facts.items():
        if ident.endswith('.stem_role'):
            god=row['value']['ten_god']
            if TEN_GOD_GROUP[god]==primary:
                counts[god]=counts.get(god,0)+1;ids.append(ident)
        elif ident.endswith('.hidden'):
            main=max(row['value'],key=lambda v:v['weight'])
            if TEN_GOD_GROUP[main['ten_god']]==primary:
                god=main['ten_god'];counts[god]=counts.get(god,0)+1;ids.append(ident)
    high=max(counts.values(),default=0)
    gods=tuple(sorted(g for g,n in counts.items() if n==high))
    ids+=['chart.scope','chart.strength']
    variant=('both_grounded' if secondary and all(roles[g]['mode']=='expressed_rooted' for g in key)
             else 'reward_expressed' if key==('식상','재성') and roles['재성']['stems'] else 'base')
    return Portrait(primary,secondary,key,roles[primary]['mode'],counter,gods,
                    tuple(dict.fromkeys(ids)),ties,variant)


def base_application(p,q=None):
    q=q or select(p)
    from .salary_context import applies as salary, SCENES as SALARY_SCENES
    if salary(p):
        title,scene,reason,say,check=SALARY_SCENES[q.primary]
        return replace(APPLICATIONS['money'][q.primary],title=title,scene=scene,action=say+' '+check)
    def choice(slot):return p.facts.get('input.'+slot,{}).get('value',{}).get('option_id')
    concern=p.packet['concern']
    if concern=='money':
        if choice('choice')=='invest':return INVESTING[q.primary]
        if choice('choice')=='estate':return APPLICATIONS['real_estate'][q.primary]
        if choice('choice3')=='keep':return SAVING[q.primary]
    if concern=='work' and choice('choice')=='exam':return EXAMS[q.primary]
    return APPLICATIONS[concern][q.primary]


def application(p,q=None):
    q=q or select(p)
    base=base_application(p,q)
    from .salary_context import applies as salary
    if salary(p):return base
    consultation=lived.select(p,q)
    if consultation.get('turning_point'):
        title,scene,reason,say,check=consultation['scene']
        return replace(base,title=title,scene=scene+' '+reason,action=say+' '+check)
    if p.packet['concern'] in ('love','people','health'):
        return base
    reading=combinations.resolve(p,q)
    month=month_library.select(p)
    if reading['limited']:
        action=combinations.CAPACITY[q.primary][1]
    elif month and q.secondary:
        action=month['reading'].action
    elif reading['pair']:
        action=reading['pair'].action
    else:
        return base
    return replace(base,action=base.action+' '+action)


def interpretation(p,q=None):
    q=q or select(p)
    pair=combinations.resolve(p,q)['pair']
    if not pair:return q.pattern
    month=month_library.select(p)
    return replace(q.pattern,headline=month['reading'].headline if month else pair.headline,
                   core=month['reading'].scene if month else pair.core,
                   scene=pair.scene,cost=pair.risk,motive='')


def heading(p,q=None):
    q=q or select(p)
    exam=p.packet['concern']=='work' and p.facts.get('input.choice',{}).get('value',{}).get('option_id')=='exam'
    return ('시험을 준비하는 나 — ' if exam else '')+interpretation(p,q).headline


def readable_basis(p,q=None):
    q=q or select(p)
    pieces=[]
    month=month_library.select(p)
    if month and q.secondary:
        pieces.append(f'첫 문장은 월주의 겉글자 {r.particle(month["key"][0],("과","와"))} 안쪽 중심 글자 {r.particle(month["key"][1],("을","를"))} 함께 읽었습니다. 겉으로 드러내는 태도와 선택을 받치는 기준을 구분한 해석입니다.')
    for group in q.pattern_key:
        v=p.facts['role.'+group]['value']
        at='·'.join(v['stems'])
        inside='·'.join(v['roots'])
        position=(f'{at}의 겉으로 드러난 글자와 {inside}의 안쪽 글자' if at and inside
                  else f'{at}의 겉으로 드러난 글자' if at else f'{inside}의 안쪽 글자')
        pieces.append(f'{position}에서 “{MEANINGS[group]}”을 뜻하는 {r.particle(group,("을","를"))} 확인했습니다.')
    main=p.facts['role.'+q.primary]['value']
    if main['season']:
        pieces.append(f'그중 {r.particle(q.primary,("은","는"))} 태어난 달의 중심 글자에도 있어 먼저 읽었습니다.')
    else:
        pieces.append('여러 자리에 받치는 글자가 있는지와 겉으로 드러난 위치를 함께 비교했습니다.')
    if len(q.secondary_ties)>1:
        pieces.append('함께 읽을 역할 중 '+'·'.join(q.secondary_ties)+'의 비교값은 같습니다. 그중 한 조합을 먼저 설명하되 나머지 역할이 약하다고 단정하지 않습니다.')
    return ' '.join(pieces)


def contrast(p,q=None):
    q=q or select(p)
    if q.counter:
        return COUNTERS[q.counter]
    return '이 계산 범위에는 첫 설명과 다른 역할을 중심 근거로 삼을 만큼 드러난 글자가 없습니다. 반대 성향이 전혀 없는 사람이라는 뜻은 아닙니다. 실제로 다른 방식으로 행동하는 장면이 있다면 그 경험을 먼저 봅니다.'


def capacity(p):
    s=p.facts['chart.strength']['value']
    support=sum(p.facts['role.'+g]['value']['counted'] for g in ('비겁','인성'))
    load=sum(p.facts['role.'+g]['value']['counted'] for g in ('식상','재성','관성'))
    if s['classification']=='신약' and load>support:
        return '한 가지는 더 짚겠습니다. 이번 계산에서는 밖으로 쓰는 역할에 비해 나를 받치는 역할이 적습니다. 무엇을 더 잘할지 정하기 전에, 그 일을 계속할 시간과 도움부터 함께 보는 쪽으로 해석합니다. 체력이나 건강을 측정한 결과는 아닙니다.'
    if s['classification']=='신강':
        return '이번 계산에서는 스스로를 받치는 힘이 강한 쪽입니다. 하고 있는 방식을 유지하는 힘을 읽되, 혼자 더 떠안는 선택이 언제나 유리하다고 보지는 않습니다. 다른 사람의 의견을 받아 바꿀 여지도 함께 남겨 두세요.'
    return '강약 계산만으로 더 밀어붙이거나 물러나라고 정하지 않습니다. 지금 맡은 양과 실제로 쓸 수 있는 시간·도움을 함께 놓아야 이 성향을 내 생활에 적용할 수 있습니다.'


def audit(p,q=None):
    q=q or select(p)
    from .portrait_specificity import select as specificity
    combination=combinations.resolve(p,q)
    position=combinations.positional(p,q)
    month=month_library.select(p)
    other_positions=position_library.select(p)
    return dict(version=VERSION,primary=q.primary,secondary=q.secondary,
        natal_distinction=specificity(p,q),
        pattern_key=list(q.pattern_key),variant=q.variant,placement=q.mode,counter=q.counter,
        ten_gods=list(q.gods),secondary_ties=list(q.secondary_ties),
        evidence_ids=list(dict.fromkeys((*q.evidence_ids,*combination['evidence_ids'],*position['evidence_ids'],*(month['evidence_ids'] if month else []),*(ident for row in other_positions for ident in row['evidence_ids'])))),
        month_combination=dict(outer=month['key'][0],inner=month['key'][1],evidence_ids=month['evidence_ids']) if month else None,
        turning_point=lived.select(p,q).get('turning_point') if not r.boundary_action(p) and p.decision!='withdrawn' else None,
        other_positions=other_positions,
        positional=position,
        combination=dict(direction=[q.primary,q.secondary],limited=combination['limited'],
                         contacts=combination['contacts'],evidence_ids=combination['evidence_ids']),
        ranking_policy='season, main roots, visible stems, day main root, hidden positions; editorial priority, not probability',
        candidates=[dict(group=g,rank=list(rank(p.facts['role.'+g]['value'])),
                         eligible=p.facts['role.'+g]['value']['mode']!='absent') for g in r.GROUPS],
        scope='traditional symbolic interpretation, not an observed personality or life event',
        disclosure_ids=list(p.packet['user_disclosure_ids']))


def render(p):
    if p.decision=='withdrawn':
        return r.section('맞지 않았던 해석은 내려놓겠습니다.',r.boundary_action(p))
    q=select(p);a=application(p,q);pattern=interpretation(p,q)
    coherent=lived.select(p,q).get('turning_point') is not None
    combination=combinations.resolve(p,q)
    position=combinations.positional(p,q)
    boundary=r.boundary_action(p)
    body='<div class="personal-portrait" data-personal-portrait="'+VERSION+'">'
    body+='<p class="portrait-overline">풍운도령이 이 사주에서 먼저 짚은 성향</p>'
    verdict=heading(p,q)
    if coherent and p.packet['concern']=='love':
        verdict=lived.select(p,q)['scene'][0]
    body+='<h2 class="portrait-verdict">'+escape(verdict)+'</h2>'
    sentences=pattern.core.split('. ',1)
    lead=sentences[1] if len(sentences)==2 and any(word in sentences[0] for word in ('역할','조합','겉에서는','안쪽에는')) else pattern.core
    if not coherent:body+='<p class="portrait-lead">'+escape(lead)+'</p>'
    body+='<p class="portrait-scope">태어난 사주의 글자 조합을 읽은 해석입니다. 아래 장면이 실제 나와 닮았는지 비교해 보세요.</p>'
    body+=lived.render(p,q)
    from .portrait_specificity import render as specificity
    body+=specificity(p,q)
    body+='<details class="portrait-other-positions"><summary>다른 사주 자리에서 읽은 성향과 예외</summary>'
    # The lived section now carries the directed scene; avoid repeating its
    # shorter predecessor immediately afterwards.
    if not lived.select(p,q).get('turning_point'):
        body+=r.section('혹시, 이런 장면이 익숙한가요?',pattern.scene)
    placement=PLACEMENTS[q.primary][q.mode]
    body+=r.section('같은 성향이어도, 이 사주에서는 이렇게 드러납니다',*placement)
    if q.secondary:
        body+='<p>'+escape(LEADING[q.primary])+'</p>'
        secondary_mode=p.facts['role.'+q.secondary]['value']['mode']
        body+=r.section('함께 있는 또 하나의 반응',*PLACEMENTS[q.secondary][secondary_mode])
    if len(q.gods)==1:
        body+=r.section('조금 더 구체적으로 짚으면',*GOD_DETAILS[q.gods[0]])
    if len(position['secondary_gods'])==1:
        body+='<p>'+escape(combinations.SECONDARY_DETAILS[position['secondary_gods'][0]])+'</p>'
    if position['day_god']:
        title,detail,action=combinations.DAY_DETAILS[position['day_god']]
        body+=r.section(title,detail)
        if not boundary and p.packet['concern'] in ('love','people'):
            body+='<p>'+escape(action)+'</p>'
    for reading in position_library.select(p):
        body+=r.section(reading['title'],reading['text'])
    body+=r.section('잘하려던 마음이 나를 힘들게 하는 순간',*[x for x in (pattern.cost,pattern.motive) if x])
    if combination['limited']:
        body+=r.section(combinations.CAPACITY[q.primary][0],
            '이 사주는 밖으로 쓰는 역할에 비해 나를 받치는 역할이 적은 쪽으로 계산됩니다. 그래서 같은 성향이라도 더 맡는 조언보다 감당할 범위를 먼저 정하는 쪽으로 읽습니다. 실제 체력을 측정한 결과는 아닙니다.')
    body+=r.section('그렇다고 늘 같은 모습은 아닙니다',contrast(p,q))
    body+='</details>'
    if boundary:
        body+=r.section('지금은 이 선택을 먼저 지킵니다',boundary,
            '이 해석을 지금 실행할 과제로 두지 않습니다.' if 'user_requests_rest' in p.packet['boundaries'] else '')
    else:
        from .teaser_story import story
        if coherent:
            body+='<details class="portrait-first-answer"><summary>첫 풀이에서 다룬 확인사항도 다시 읽기 · 무료</summary>'
            body+=r.section('첫 풀이에서 가려졌던 답',story(p,'portrait').sentence)
            body+='</details>'
        else:
            body+=r.section(a.title,a.scene)
            body+=r.section('첫 풀이에서 가려졌던 답',story(p,'portrait').sentence)
            body+=r.section('지금 바꿔볼 것은 한 가지입니다',a.action)
    body+='<details class="portrait-basis"><summary>왜 나를 이렇게 읽었나요?</summary>'
    if verdict!=heading(p,q):body+=r.section('고민에 적용하기 전의 성향',heading(p,q))
    body+=r.section('실제로 확인한 두 가지',pattern.core,readable_basis(p,q),capacity(p))
    for contact in combination['contacts']:
        body+=r.section(contact['title'],contact['text'])
        if not boundary:body+='<p>'+escape(contact['action'])+'</p>'
    if not p.facts['chart.scope']['value']['hour_known']:
        body+='<p>태어난 시간을 몰라 시주는 제외했습니다. 시간을 알게 되면 함께 비교할 역할과 설명의 순서가 달라질 수 있습니다.</p>'
    body+='<p>이 설명과 다른 경험이 반복된다면 그 경험이 우선입니다. 맞는 기억을 억지로 찾아 성향을 확정할 필요는 없습니다.</p>'
    body+='</details></div>'
    return body
