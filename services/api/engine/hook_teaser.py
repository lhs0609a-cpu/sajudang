"""A useful first insight, followed by an explicit question and its free answer."""
from .chart_synthesis import section
from .calendar import year_ganji
from .constants import TEN_GOD_GROUP, ten_god

QUESTIONS={
 'money':('돈을 더 벌어도, 남는 돈이 늘지 않는 때는?', '그대가 더 받은 돈만큼 매달 낼 돈도 늘었다면, 수입이 늘어도 남는 돈은 그대로일 수 있소. 반대로 맡은 일만 늘고 월급은 그대로라면, 지출보다 그 일의 보상을 먼저 구분할 문제요.'),
 'work':('잘해서 맡긴 일인데, 왜 그대만 더 바빠질 수 있소?', '그대가 일을 잘 끝내서 다음 부탁도 받았는데, 예전 일은 다른 사람에게 넘어가지 않았다면 일이 쌓이오. 잘한다는 평가와 일을 덜어 주겠다는 약속은 별개요. 추가 업무가 평가나 보상에 들어가는지도 따로 봐야 하오.'),
 'love':('표현이 적은 것과 마음이 멀어진 것은 어떻게 다르오?', '말이 적어도 만나기로 한 날짜를 지키고 어려운 일을 함께 의논한다면, 표현 방식이 다른 경우일 수 있소. 반대로 다정한 말을 하면서 만남과 대화를 계속 피한다면, 그 말만으로 같은 마음이라고 정하기 어렵소.'),
 'people':('한 번 도운 일이 왜 계속 그대의 몫이 되오?', '그대는 이번 한 번을 도왔는데 상대는 앞으로도 맡아 주는 것으로 이해했을 수 있소. 처음 허락한 부탁과 지금 요구받는 일을 나란히 보면, 사이가 나빠진 것인지 부탁의 양이 늘어난 것인지 구분할 수 있소.'),
 'dir':('다 그만둬야 할까, 한 가지만 바꾸면 될까?', '하는 일 자체는 좋지만 시간이나 함께 일하는 사람이 힘든 경우와, 그 일을 매일 반복하고 싶지 않은 경우는 다르오. 앞의 경우에는 장소나 맡는 일을 바꿀 여지가 있고, 뒤의 경우에는 다른 일의 실제 하루를 알아볼 이유가 있소.'),
 'health':('일을 멈췄는데도, 왜 쉬는 느낌이 없을 수 있소?', '누워 있어도 연락이 오면 바로 답해야 하거나 밀린 집안일을 계속 생각한다면, 몸을 멈춘 시간에도 해야 할 일은 남아 있소. 이 풀이는 그런 생활의 부담을 돌아보는 것이며, 증상이나 질환의 원인을 정하는 것은 아니오.'),
 'real_estate':('마음에 든 집인데, 살면서 후회하는 이유는 무엇이오?', '집을 볼 때 마음에 든 점과 살면서 매일 겪는 일은 다를 수 있소. 넓은 거실은 그대로여도 긴 출근길이 매일 힘들 수 있고, 싼 월세보다 관리비와 교통비가 더 늘 수 있소. 사진에 보이는 장점과 하루에 반복될 불편을 나누어 읽는 이유요.'),
}

MONEY_HEADLINES={
 '비겁':'그대가 끝까지 지킨 선택이, 돈을 오래 묶는 선택이라면?',
 '식상':'그대에게는 더 바빠지는 길과 더 버는 길이 다를 수 있소.',
 '재성':'그대는 작은 손해를 피하려다 더 큰돈을 묶을 수 있소.',
 '관성':'그대가 일을 더 잘해도, 보상 대신 부탁만 늘어난다면?',
 '인성':'그대에게 필요한 것은 새 강의요, 이미 아는 것에 대한 대가요?',
}

def money_year(ctx):
    """First wealth stem in a bounded window, NOT a profitability ranking."""
    if ctx.concern!='money':return None
    for year in range(ctx.f.year_num, min(ctx.f.year_num+5,2101)):
        gan,ji=year_ganji(year)
        if TEN_GOD_GROUP[ten_god(gan,ctx.f.day_gan)]=='재성':
            return {'year':year,'gan':gan,'ji':ji,'start':ctx.f.year_num}
    return None

def question(ctx):
    y=money_year(ctx)
    if y:return f'{y["year"]}년을 돈 문제로 짚은 이유는 무엇이오?'
    return QUESTIONS[ctx.concern][0]

def preview(ctx):
    from .reading_story import PORTRAITS
    from .reading_intent import orientation
    if ctx.revised:return section('맞지 않았던 설명은 거두겠소','그대가 다르다고 답한 설명으로 성향이나 앞으로의 일을 단정하지 않겠소. 다음 내용에서는 어떤 설명을 거두었는지부터 확인하겠소.')
    ranked=sorted(ctx.roles.values(),key=lambda r:r.counted,reverse=True)
    peers=[r for r in ranked if r.counted==ranked[0].counted]
    title=QUESTIONS[ctx.concern][0]
    if ctx.concern=='money' and len(peers)==1:title=MONEY_HEADLINES[peers[0].group]
    y=money_year(ctx)
    if y:title=f'그대의 사주에서 돈 문제로 먼저 짚을 해는 {y["year"]}년이오.'
    # A complete observation is given now; only its explanation is deferred.
    observation=' '.join(PORTRAITS[r.group][1] for r in peers[:2])
    body=section(title,observation)
    if ctx.answers:body+=section('그대가 알려 준 고민',orientation(ctx))
    if y:
        body+=section(question(ctx),
            '돈에 관한 글자가 나오는 해라도 월급이 오르거나 이익이 생긴다는 뜻은 아니오. 왜 이 해를 먼저 짚었는지, 그대가 고른 돈 고민에서는 무엇을 구분해야 하는지 다음 내용에서 바로 풀겠소.')
    else:
        from .concrete_reading import SCENES
        body+=section('이 성향이 그대의 고민에서 드러나는 때',SCENES[ctx.concern][peers[0].group].split('. ')[0]+'.')
        body+='<p>다음 내용에서는 '+question(ctx)+' 이 질문에 바로 답하겠소.</p>'
    if not ctx.answers:body+='<p class="conversion-note">구체적인 상황은 아직 듣지 않았소. 지금은 계산한 사주와 고른 고민을 바탕으로 읽소.</p>'
    body+='<details class="reading-calculation"><summary>첫 문장을 읽은 근거</summary>'+section('출생 글자에서 확인한 내용',*(r.proof() for r in peers))
    if y:body+=section('연도를 고른 기준',f'{y["start"]}년부터 5년 안에서 해의 윗글자를 출생일 윗글자와 비교했소. 돈을 뜻하는 재성에 처음 해당하는 해를 고른 것이며, 가장 돈을 잘 버는 해를 계산한 것은 아니오. 해의 경계는 입춘이오.')
    return body+'</details>'

def answer(ctx):
    from .reading_story import concern_depth
    from .reading_intent import supporting_details
    if ctx.revised:
        from .interpretation_plan import overview
        return overview(ctx,include_context=False)
    y=money_year(ctx)
    body=''
    if y:
        body=section(question(ctx),f'{y["year"]}년을 짚은 것은 그 해의 윗글자를 그대가 태어난 날의 윗글자와 비교했을 때, 전통적으로 돈을 다루는 뜻에 해당하기 때문이오. 올해부터 5년 안에서 이 뜻이 처음 나오는 해이며, 실제 수입을 예측하거나 다른 해에 돈을 벌 수 없다는 뜻은 아니오.')
        body+='<details class="reading-calculation"><summary>연도 계산 확인하기</summary>'+section('비교한 글자',f'출생일의 윗글자 {ctx.f.day_gan} · {y["year"]}년의 글자 {y["gan"]}{y["ji"]}. 해의 경계는 입춘이며 양력 1월 1일이 아니오.')+'</details>'
    body+=section(QUESTIONS[ctx.concern][0],QUESTIONS[ctx.concern][1])
    return body+concern_depth(ctx)+supporting_details(ctx)
