"""Keep the reader's question and readiness ahead of examples and suggestions."""
from html import escape
from .chart_synthesis import section

GOAL_SLOT={'money':3,'people':3,'love':3,'work':2,'dir':2,'health':3,'real_estate':3}
MONEY_GOALS={
 'earn':('그대는 수입을 늘리는 방법이 궁금하다고 하셨소.', '그대가 수입을 늘리고 싶다면, 일을 더 하는 것과 같은 일에 더 나은 보상을 받는 것을 나누어 보오. 들이는 시간만 늘고 보상은 그대로라면, 바빠져도 원하는 변화는 작을 수 있소.'),
 'keep':('그대는 번 돈을 지키는 방법이 궁금하다고 하셨소.', '그대가 번 돈을 지키려면 들어오는 돈의 크기와 이미 쓰기로 정해진 돈을 함께 보오. 수입이 늘어도 계속 나갈 돈이 같이 늘면 남는 돈은 달라지지 않을 수 있소.'),
 'debt':('그대는 빚이나 고정지출의 부담을 줄이는 방법이 궁금하다고 하셨소.', '그대가 매달 감당하는 반복되는 부담과 한 번만 나가는 비용은 다르게 보아야 하오. 지금의 지출만 줄여 버틸 수 있는 문제인지, 계속 이어지는 약속 자체가 부담인지 나누어 읽겠소.'),
 'decision':('그대는 큰돈이 드는 결정을 앞두고 있다고 하셨소.', '그대의 마음이 끌리는 정도와 결정 뒤에도 계속 감당할 조건을 함께 보겠소. 기회를 놓칠까 걱정되는 마음만으로 부담까지 작아지는 것은 아니오.'),
}
CONCERN_READINGS={
 'work':'그대가 맡은 일을 끝냈는데 수정 요청이 계속 온다면, 일을 못해서인지 처음 약속한 일이 늘어난 것인지부터 달라지오. 뒤의 경우에는 더 오래 일해도 끝이 나지 않을 수 있소.',
 'money':'그대가 매달 비슷하게 버는데 돈이 남지 않는다면, 월세·생활비처럼 계속 나가는 돈과 이번에 한 번 쓴 돈이 얼마나 되는지에 따라 이유가 달라지오. 수입이 부족한 문제를 무조건 아끼라는 말로 바꾸지는 않겠소.',
 'love':'그대가 먼저 연락하고 약속도 늘 먼저 잡는다면, 상대가 표현만 적은 사람인지 만나려는 노력도 하지 않는 사람인지에 따라 이야기가 달라지오. 다정한 말 한 번보다 약속을 어떻게 지켜 왔는지가 더 분명한 단서가 될 수 있소.',
 'people':'그대가 한 번 도와준 뒤 같은 부탁을 계속 받고 있다면, 처음에 허락한 범위가 서로 달랐을 수 있소. 이번만 돕겠다는 뜻과 앞으로도 맡겠다는 뜻은 같은 약속이 아니오.',
 'dir':'그대가 새 직업이나 공부를 고민한다면, 이름이 좋아 보이는지와 그 일을 하며 보낼 하루가 맞는지는 다르오. 매일 할 일, 배울 동안의 생활비, 수입이 생기기까지 걸리는 시간에서 선택이 달라질 수 있소.',
 'health':'이번에는 그대의 몸 상태를 판정하는 대신, 그대가 쉬는 데 방해되는 부담을 돌아보는 내용이오. 불편한 증상의 원인을 성격이나 사주 탓으로 돌리지 않겠소.',
 'real_estate':'그대가 마음에 든 집으로 옮기면 출퇴근은 짧아지지만 매달 내는 돈이 늘어날 수 있소. 반대로 더 싼 집이 멀어서 매일 이동 시간이 길어질 수도 있소. 집의 장점 하나보다, 이사 뒤 그대의 하루와 남는 돈이 어떻게 바뀌는지가 중요하오.',
}

def wants_rest(ctx):
    t=ctx.topic or {}
    return t.get('choice5')=='pause' or t.get('choice4')=='overloaded'

def goal(ctx):
    return next((a for a in ctx.answers if a['slot']==GOAL_SLOT[ctx.concern]),None)

def orientation(ctx):
    from .concern_reading import NAMES
    t=ctx.topic or {};g=goal(ctx)
    if ctx.concern=='money' and t.get('choice3') in MONEY_GOALS:
        opening=MONEY_GOALS[t['choice3']][0]
        if t.get('choice2')=='spread':opening+=' 여러 일을 벌이는 과정에서 돈이 나간다고도 알려 주셨소.'
    elif g:
        opening='이번에는 그대가 고른 “'+g['label']+'”에 관한 고민부터 보겠소.'
    elif ctx.answers:
        first=next((a for a in ctx.answers if a['slot']<=3),None)
        opening=('“'+first['label']+'”라고 알려 주신 상황부터 보겠소.') if first else '그대가 지금 감당할 여유에 맞춰 풀이를 읽겠소.'
    else:
        opening=f'그대는 {NAMES[ctx.concern]} 고민을 골랐지만 아직 세부 상황은 듣지 못했소. 먼저 이 고민을 사주에서 어떻게 읽는지 설명하겠소.'
    if t.get('choice5')=='pause':
        opening+=' 그대는 지금 결정을 미루고 쉬고 싶다고 하셨소. 고민의 답을 알고 싶은 것과 오늘 바로 움직일 여유가 있는 것은 별개요.'
    elif t.get('choice4')=='overloaded':
        opening+=' 그대는 지금 지쳐서 결정하기 어렵다고 하셨소. 그 답을 먼저 받아들이고, 새 결정을 재촉하지 않겠소.'
    return opening

def meaning(ctx):
    from .free_answers import answer
    return answer(ctx)

def closing(ctx):
    if ctx.revised:return '그대에게 맞지 않았던 설명은 결론에서 빼겠소. 추가로 답하거나 다른 예시를 찾아 맞출 필요는 없소.'
    if wants_rest(ctx):return '그대는 오늘 이 풀이를 읽는 데서 마치고 쉬어도 되오. 새 일을 정하거나 메모를 남기는 과제는 없소. 지금 결정하기 어렵다는 답을 그대로 받아들이겠소.'
    return '여기까지가 그대의 고민에 드리는 첫 풀이요. 더 궁금하다면 자세한 근거를 이어 읽을 수 있고, 지금은 여기서 마쳐도 되오.'

def suggestion(ctx,title='원할 때 참고할 방법'):
    if wants_rest(ctx) or ctx.revised:return ''
    return '<details class="reading-suggestion"><summary>'+escape(title)+'</summary>'+section('풀이를 읽고 방법도 궁금하다면',ctx.action,ctx.review)+'</details>'

def supporting_details(ctx):
    from .interpretation_plan import build
    p=build(ctx)
    return ('<details class="reading-calculation"><summary>이 풀이에 사용한 사주 근거</summary>'
            +section('계산에서 확인한 내용',p['primary']['evidence'],p['secondary']['evidence'])
            +section('이 계산을 읽는 범위',p['primary']['meaning'],p['primary']['condition'])+'</details>')
