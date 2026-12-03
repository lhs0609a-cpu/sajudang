"""Concern-first reading contract shared by hooks, reports, summaries and days.

Facts describe chart symbols; examples and actions never claim to be life events.
Question option IDs are new so an older saved answer cannot silently change meaning.
"""
from .chart_synthesis import section, LABEL
from .reading_scenarios import OBJECTS, SCENES, GROUPS, particle

VERSION = 'concern-rule-v5'
NAMES = {'work':'일','money':'돈','love':'연애','people':'사람 관계',
         'health':'건강과 휴식','dir':'진로','real_estate':'부동산'}
ANGLES = {
 'pungun':'결정할 날짜와 준비할 것','baegun':'바꾸고 싶은 점과 지키고 싶은 점',
 'cheongam':'알고 있는 것과 더 알아볼 것','sigye':'지금 할 일과 나중에 할 일',
 'eunbyeol':'내 생각을 상대에게 전하는 방법','jeokhyeol':'내가 고를 것과 함께 정할 것',
 'monghwa':'바라는 것과 실제로 가능한 것','seoyeok':'혼자 할 일과 도움받을 일',
 'paeseon':'들어갈 돈과 남겨 둘 돈','myeonsang':'말로 들은 내용과 확인한 행동',
 'wolha':'상대에게 기대하는 것과 서로 정한 약속','hongmae':'서로 부담할 시간과 비용',
 'yeondam':'함께 정할 사람이 실제로 찬성했는지','hwagyeong':'반복되는 문제에서 바꿔 볼 행동',
 'haengsu':'시간과 돈을 들이기 전에 확인할 조건','hunjang':'배운 것을 작게 해볼 방법',
 'yakcho':'쉴 시간을 남기는 방법','ilgwan':'가족이 원하는 날과 내가 가능한 날',
 'nopa':'미루던 조건을 분명히 정하는 방법','dongja':'지금 감당할 수 있는 작은 일',
}
EXPERIENCE_CHECK = {
 'money':'최근 한 달의 수입에서 생활비와 이미 약속한 지출을 빼 보세요. 남는 금액이 예상과 다르다면 어떤 항목에서 차이가 났나요?',
 'work':'최근 맡은 일 하나에서 내가 책임진 결과와 직접 정할 수 있었던 조건은 각각 무엇이었나요?',
 'love':'최근 대화에서 내가 바란 행동과 상대가 실제로 약속한 행동을 한 가지씩 떠올려 보세요. 두 가지가 같았나요?',
 'people':'최근 들어준 부탁 하나를 고르면, 내가 먼저 제안한 범위와 나중에 추가된 몫은 어디까지였나요?',
 'health':'최근 편하게 쉴 수 있었던 날이 있다면, 그날 비워 둘 수 있었던 일정은 무엇이었나요?',
 'dir':'고민 중인 방향을 작게 경험해 본 적이 있나요? 해 보기 전에 예상한 점과 해 본 뒤 달라진 점을 나눠 보세요.',
 'real_estate':'관심 있는 집 한 곳에서 직접 확인한 조건과 아직 설명으로만 들은 조건을 나눠 보세요. 어떤 답에 따라 선택이 바뀌나요?',
}
LIMITS = {
 'work':'사주로 실제 업무 능력이나 취업 결과를 확인할 수는 없소.',
 'money':'사주로 현재 잔액이나 앞으로 벌 돈을 알 수는 없소.',
 'love':'상대의 마음은 사주로 확인할 수 없소. 상대가 말한 뜻과 실제 행동을 먼저 보시오.',
 'people':'사주로 다른 사람의 의도나 성격을 단정할 수는 없소.',
 'health':'사주는 몸 상태를 검사하는 방법이 아니오. 불편한 증상이 있다면 의료진에게 확인하시오.',
 'dir':'사주만으로 맞는 직업을 정할 수는 없소. 실제로 해본 경험과 필요한 조건을 비교하시오.',
 'real_estate':'사주로 집값이나 계약 결과를 알 수는 없소. 비용과 계약 조건은 실제 자료로 확인하시오.',
}

def questions(lens_id, concern):
    name=NAMES[concern]
    return {'character_axis':ANGLES[lens_id],
            'q4':f'{name} 고민에서 지금 가장 어려운 것은 무엇인가요?',
            'options4':[{'id':k,'label':v} for k,v in [
                ('ready','조건은 알지만 결정하기 어려워요'),('unclear','아직 모르는 조건이 있어요'),
                ('shared','함께 결정할 사람과 생각이 달라요'),('overloaded','지쳐서 지금은 결정하기 어려워요')]],
            'q5':f'{name} 풀이를 읽으며 어떤 도움을 받고 싶나요?',
            'options5':[{'id':k,'label':v} for k,v in [
                ('check','모르는 조건부터 알고 싶어요'),('ask','도움받을 방법이 궁금해요'),
                ('compare','선택을 비교하며 읽고 싶어요'),('pause','오늘은 결정하지 않고 쉬고 싶어요')]],
            'reading_version':VERSION}

def subject(ctx, group=None):
    if ctx.concern=='money' and (ctx.topic or {}).get('choice3')=='earn':
        return {'비겁':'혼자 할 일과 도움받을 일','식상':'수입으로 이어질 결과물','재성':'일에 들이는 시간과 받는 보상','관성':'보상이 정해지는 조건','인성':'수입을 높이는 데 필요한 배움과 정보'}[group or ctx.primary]
    return OBJECTS[ctx.concern][GROUPS.index(group or ctx.primary)]

def selected(ctx, slots=None):
    return ' · '.join('“'+a['label']+'”' for a in ctx.answers if slots is None or a['slot'] in slots)

def role_interpretation(ctx,group):
    from .interpretation_plan import role_reading
    if ctx.revised:return ['앞선 설명과 실제 경험이 다르므로 해당 성향 판단은 보류하오.',ctx.review]
    row=role_reading(ctx,group)
    return [row['meaning'],row['benefit'],row['cost'],row['condition'],question(ctx,group)]

def comparison(ctx):
    a,b=ctx.primary,ctx.secondary
    return [f'{subject(ctx,a)}, {subject(ctx,b)}: 두 조건을 함께 확인해요.',
            f'계산한 기본 글자 수는 “{LABEL[a]}” {ctx.roles[a].counted}개, “{LABEL[b]}” {ctx.roles[b].counted}개예요. 많이 나온 쪽이 더 좋은 선택이라는 뜻은 아니오.',
            question(ctx,a)+' '+question(ctx,b)]

def period_meaning(ctx,period):
    from .constants import TEN_GOD_GROUP
    from .chart_synthesis import contacts,relation
    group=TEN_GOD_GROUP[period['ten_god']]
    rel=relation(ctx.primary,group)
    relations={'same':'같은 뜻의 글자로 읽소.','produces':'앞의 역할에서 뒤의 역할로 이어지는 관계로 읽소.',
               'controls':'앞의 역할이 뒤의 역할을 조절하는 관계로 읽소.',
               'controlled_by':'뒤의 역할이 앞의 역할을 조절하는 관계로 읽소.',
               'supported_by':'뒤의 역할이 앞의 역할을 돕는 관계로 읽소.'}
    from .interpretation_plan import timing as explain_timing
    return explain_timing(ctx,period),contacts(ctx.f.pillars,period['ji'])

def question(ctx, group=None):
    if group is None:
        picked=(ctx.topic or {}).get('choice4')
        obj=subject(ctx)
        answer_questions={
            'ready':f'{obj}: 이미 확인한 조건 중 선택을 바꿀 만큼 중요한 것은 무엇인가요?',
            'unclear':f'{obj}: 아직 모르거나 확인하지 못한 조건은 무엇인가요?',
            'shared':f'{obj}: 함께 결정할 사람과 서로 다르게 생각하는 조건은 무엇인가요?',
            'overloaded':f'지금은 {NAMES[ctx.concern]} 결정을 미루고 쉴 수 있나요?',
        }
        if picked in answer_questions:return answer_questions[picked]
        from .reading_journey import situation
        chosen=situation(ctx)
        if chosen:return chosen[1]
    group=group or ctx.primary
    # Placement belongs in the evidence; the reader's question must still name
    # a real action, person or cost in the selected concern.
    return SCENES[ctx.concern][GROUPS.index(group)][3]

def action(ctx, group=None):
    from .personal_reading import EXAMPLES
    group=group or ctx.primary
    base=EXAMPLES[ctx.concern][group]
    from .reading_journey import situation
    chosen=situation(ctx)
    if chosen:base=chosen[2]
    review=f'{particle(subject(ctx,group),"을","를")} 이미 확인했다면, 같은 일을 반복할 필요는 없소. 아직 정하지 못한 조건을 보시오.'
    if chosen:review='이미 해본 일이라면 반복할 필요는 없소. 아직 막히는 점부터 살펴보시오.'
    topic=ctx.topic or {}
    if ctx.lens_id=='dongja' and topic.get('choice4') in ('c','d'):
        return ('오늘은 고른 작은 일도 미루고 쉬어도 돼요.','쉬기 전에 끝내야 할 일을 더 붙이지 않을게요.')
    if ctx.lens_id=='yakcho' and getattr(ctx,'action_source','chart')=='answers' and topic.get('choice5') in ('c','d','e'):
        return ctx.action,ctx.review
    if topic.get('choice5')=='pause' or topic.get('choice4')=='overloaded':
        return (f'오늘은 {NAMES[ctx.concern]}에 관한 새 결정을 미루고 쉬어도 되오.',
                '쉬기 전에 끝내야 할 과제를 더 붙이지 않겠소. 다시 살펴볼 여유가 생겼을 때 이어가시오.')
    if ctx.concern=='money' and topic.get('choice3')=='earn':
        return ('방법도 알아보고 싶다면, 지금 하는 일에서 보상이 달라지는 조건과 새 일을 시작하는 데 필요한 시간을 비교할 수 있소.',
                '일을 더 맡는 것만 수입을 늘리는 방법은 아니오. 쉬고 싶다면 이 비교도 나중으로 미뤄도 되오.')
    if topic.get('choice5')=='ask':
        base=(chosen[1]+' 이 질문에 답하는 데 필요한 정보 한 가지를 아는 사람에게 물어보시오.') if chosen else f'{particle(subject(ctx,group),"을","를")} 확인할 수 있는 자료나 담당자를 찾아, 모르는 점 하나를 물어보시오.'
    elif topic.get('choice5')=='compare':
        base=f'{NAMES[ctx.concern]}에서 비교 중인 선택 두 가지를 적으시오. {subject(ctx,group)}에 어떤 차이가 있는지 나란히 보시오.'
    elif topic.get('choice4')=='shared':
        base=f'{NAMES[ctx.concern]}에 관해 함께 결정할 사람과 각자 원하는 조건 하나를 말해 보세요. 서로 동의한 내용부터 적어 보세요.'
    # Explicit boundaries from earlier versions remain binding.
    if ctx.lens_id in ('yeondam','dongja','yakcho') and getattr(ctx,'action_source','chart')=='answers' and topic.get('choice5') in ('a','b','c','d','e'):
        return ctx.action,ctx.review
    if ctx.lens_id=='yeondam' and ctx.concern=='love':
        boundary='상대가 대화에 동의했는지 실제로 한 말을 먼저 확인해 주세요. 거절이나 차단이 있었다면 추가 연락을 멈춰 주세요.'
        if topic.get('choice5')=='compare':
            boundary+=' 연락을 보내지 않고, 지금 쉬는 것과 혼자 마음을 정리하는 것을 비교해 보세요.'
        return (boundary,
                '연락하고 싶은 마음이 상대의 동의를 대신하지는 않아요. 전하고 싶은 말은 보내지 않는 메모로 정리해도 돼요.')
    return base,review

def insight(ctx):
    from .interpretation_plan import build as interpretation
    plan=interpretation(ctx)
    row=ctx.roles[ctx.primary];name=NAMES[ctx.concern]
    cost,unsupported,unspoken,check=SCENES[ctx.concern][GROUPS.index(ctx.primary)]
    example={'expressed_rooted':cost,'expressed_only':unsupported,'hidden_only':unspoken,
             'absent':f'{particle(subject(ctx),"을","를")} 아직 확인하지 않은 경우예요.'}[row.mode]
    placement={'expressed_rooted':'윗글자와 아래 글자 속에 모두 있소.',
               'expressed_only':'윗글자에는 있고, 아래 글자 속에는 없소.',
               'hidden_only':'윗글자에는 없고, 아래 글자 속에 있소.',
               'absent':'확인한 글자와 아래 글자 속에는 없소.'}[row.mode]
    mechanism=plan['primary']['meaning']+' '+plan['primary']['condition']
    scene='예를 들어 '+example
    if ctx.lens_id=='yeondam' and ctx.concern=='love':
        scene='예를 들어 상대가 연락을 원하지 않는다고 했는데 다시 설득할 말을 찾는 경우예요. 거절이나 차단이 있었다면 추가 연락을 멈추고, 상대의 뜻을 존중해 주세요.'
    from .reading_journey import situation
    chosen=situation(ctx)
    if chosen:
        scene='예를 들어 '+chosen[0]
        # The selected situation changes the application, not chart evidence.
        mechanism+=' 이 예시는 직접 고른 상황에 맞춰 제시한 것이오.'
    picked=selected(ctx)
    if picked:scene='직접 고른 답: '+picked+'. 사주로 알아낸 사실이 아니라 직접 알려 준 내용이에요. '+scene
    headline=question(ctx)
    from .reading_intent import goal,orientation,meaning,wants_rest
    headline=orientation(ctx)
    scene=meaning(ctx)
    if ctx.revised:
        headline=f'앞선 {name} 설명의 처음 결론을 보류해요. 실제로 어려운 조건부터 다시 확인할게요.'
        scene='처음 예시와 다르다고 알려 주셨소. 그 예시를 실제 경험으로 단정하지 않겠소.'
        mechanism='계산한 글자는 같아도, 그 글자를 실제 경험과 연결한 설명은 보류하오.'
    return {'headline':headline,'scene':scene,'mechanism':mechanism,'proof':row.proof(),
            'counter':ctx.review,'action':ctx.action,'scene_source':'feedback' if ctx.revised else 'answers' if picked else 'example',
            'interpretation':plan}

def introduction(ctx):
    from .reading_journey import introduction as first_message
    return first_message(ctx)


def timing(ctx):
    f=ctx.f;name=NAMES[ctx.concern]
    body=section(f'{name} 고민을 시기와 함께 읽는 이유','태어난 사주와 이 기간의 글자를 비교해, 같은 고민에서 어떤 점을 함께 살피는지 설명하오. 결정을 서두르라는 뜻은 아니오.')
    body+=section(f'{f.year_num}년의 사주 글자',f'올해 글자의 뜻은 “{LABEL[ctx.synthesis["year_group"]]}”이오. 실제 일이 일어날 날짜를 뜻하지는 않소.')
    from .interpretation_plan import timing as explain_timing
    body+=section('태어난 사주와 올해를 함께 읽으면',*explain_timing(ctx,{'ten_god':f.year_ten_god}))
    if f.daeun_started:
        d=f.daeun[f.daeun_now]
        body+=section('현재 10년 구간',f'{f.birth_year+int(d["start_age"])}년에 시작한 {d["gz"]} 구간이오. 계산한 기간과 실제 결정할 날짜는 구분하시오.')
    else:body+=section('현재 10년 구간','아직 첫 구간이 시작되기 전이오.')
    return body

def hook_segment(ctx, stage):
    if stage in ('portrait','0','2'):
        from .first_reading_teaser import segment
        return {**segment(ctx,stage),'source':'고른 고민과 상담자의 해석 관점으로 구성한 예고 질문 · 실제 사건의 예측이 아니오.',
                'response_kind':'continue','question':'','yes':'무료 상세에서 이어서 보겠소.',
                'no':'맞지 않는 설명은 보류하고 다시 살펴보겠소.'}
    from .hook_teaser import preview,answer,question as next_question
    from .interpretation_plan import overview
    from .reading_intent import orientation,closing
    name=NAMES[ctx.concern];r=insight(ctx)
    titles={'portrait':f'{name} 고민에서 먼저 짚을 것','topic':'직접 고른 상황','specialist':'결정하기 어려운 점',
            '0':next_question(ctx),'1':'이 풀이의 근거','2':'그렇다면 그대의 고민에서는 무엇이 먼저요?',
            '2.5':f'{name}의 일정과 사주에서 나눈 기간','3':'무료 풀이에서 이어 볼 내용'}
    from .reading_intent import meaning
    bodies={'portrait':preview(ctx),'topic':section('직접 고른 상황',selected(ctx,(1,2,3)) or '아직 답하지 않았소.'),
            'specialist':section('직접 알려 준 어려움',selected(ctx,(4,5)))+section('함께 확인할 질문',r['headline']),
            '0':answer(ctx),
            '1':section('사주와 연결해서 읽은 이유',r['mechanism'])+section('사주로 알 수 없는 것',LIMITS[ctx.concern]),
            '2':section('그대의 고민에서 먼저 구분할 것',meaning(ctx))+section('여기까지 읽은 뜻',closing(ctx)),
            '2.5':timing(ctx),'3':section('무료 풀이로 이어집니다',f'{name} 고민의 자세한 해석과 근거를 이어서 읽을 수 있소.')}
    return {'label':titles[stage],'html':bodies[stage],'source':r['mechanism']+' '+r['proof'] if stage in ('0','1','2','2.5') else '',
            'response_kind':'continue',
            'question':'위 예시와 비슷한 일을 겪고 있소?' if stage=='0' else '','yes':'알려 주신 상황을 참고해 이어서 보겠소.',
            'no':'이 예시는 맞지 않는 것으로 받아들일게요. 다른 설명을 살펴보세요.'}


def present_hook_segments(ctx,segments,name=''):
    """Three computed previews, with no legacy narrative pipeline."""
    import hashlib
    from .guard import enforce
    from .first_reading_teaser import STAGES, segment
    result=[]
    for stage in STAGES:
        row=segment(ctx,stage)
        row.update(stage=stage,response_kind='continue',question='',source='',source_below=True,
            yes='',no='')
        row['html']=enforce(row['html'])
        row['reader_html']=row['html']
        row['statement_id']=VERSION+':'+stage+':text:'+hashlib.sha256(row['html'].encode()).hexdigest()[:16]
        result.append(row)
    return result
