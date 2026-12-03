"""One concrete open sentence and its actual free resolution.

The selected rule supplies the interpretation; scenarios are conditional, not
claims about a reader's past. A preview never serializes the answer field.
"""
from dataclasses import dataclass, replace
from . import rule_reading as r
from .rule_consultation import frame, choice


@dataclass(frozen=True)
class Story:
    title: str
    lead: str
    before: str
    answer: str
    after: str
    cta: str
    anchor: str

    @property
    def sentence(self):
        return self.before + self.answer + self.after


# Questions name a recognizable tension in the concern's principal role.
# These are editorial entry points, not assertions that an event occurred.
QUESTIONS = {
    'money': '일은 해냈는데, 내 값은 누가 정하고 있습니까?',
    'work': '책임은 내 것인데, 결정은 왜 남이 할까?',
    'love': '함께하는 사이인데, 약속은 나만 지키고 있다면?',
    'people': '좋은 마음으로 받은 부탁, 어디까지 내 일이 됩니까?',
    'dir': '하고 싶은 건 많은데, 왜 선택은 더 어려워질까?',
    'health': '쉬려고 비운 시간에, 왜 할 일이 다시 들어올까?',
    'real_estate': '살 때 낼 돈은 계산했는데, 그다음은?',
}
SCENES = {
    'money': '일을 먼저 끝내고 대가는 나중에 이야기하기로 했다면, 일을 잘한 사람과 값을 정하는 사람이 달라질 수 있습니다.',
    'work': '일을 맡을 때는 믿는다고 했는데 작은 결정도 허락을 받아야 한다면, 일을 잘할수록 책임만 늘어날 수 있습니다.',
    'love': '같은 관계를 원한다고 말해도, 서로 지키기로 한 약속이 다르면 한쪽만 기다리는 시간이 길어질 수 있습니다.',
    'people': '한 번 도와준 일이 어느새 당연한 내 몫이 됐다면, 다음 부탁을 받는 순간에도 같은 일이 이어질 수 있습니다.',
    'dir': '머릿속에서는 할 수 있는 일이 많은데, 직접 해본 결과는 없다면 선택지를 늘릴수록 결정은 더 멀어질 수 있습니다.',
    'health': '일정에는 휴식이라고 적었는데 답할 연락과 끝낼 일이 그대로라면, 비운 시간도 다시 채워질 수 있습니다.',
    'real_estate': '처음 들어가는 돈만 맞춰 놓았다면, 집을 고른 다음부터 매달 남는 돈이 예상과 달라질 수 있습니다.',
}
OPENERS = {
    'money': ('대가를 뒤로 미루지 않으려면, 먼저 “', '얼마를, 언제 받는 일인가요?', '”를 꺼내야 합니다.'),
    'work': ('이때 일을 맡기 전에 할 질문은 “', '어디까지 제가 결정할 수 있나요?', '”입니다.'),
    'love': ('마음이 같다는 말 다음에 필요한 것은 “', '우리 둘 다 지킬 수 있는 약속은 무엇인가요?', '”라는 질문입니다.'),
    'people': ('다음 부탁에서 먼저 꺼낼 말은 “', '여기까지는 돕지만, 그다음은 맡기 어렵습니다', '”입니다.'),
    'dir': ('선택을 가르는 것은 더 많은 고민보다 “', '이 일을 작게 해본 뒤에도 다시 하고 싶은가?', '”에 대한 답입니다.'),
    'health': ('쉬기 전에 비워야 하는 것은 “', '쉬는 동안에도 내가 끝내야 한다고 남겨 둔 일', '”입니다.'),
    'real_estate': ('계약 전에 끝까지 계산할 것은 “', '집을 보유하는 동안 매달 남는 돈', '”입니다.'),
}
SUPPORTED = {
    'money': '내 몫을 받을 바탕은 있습니다. 이제 써야 할 차례입니다.',
    'work': '책임질 힘을, 남의 일만 해내는 데 쓰고 있지는 않습니까?',
    'love': '관계를 이어 갈 바탕, 실제 약속으로 쓰고 있습니까?',
    'people': '내 선을 지킬 바탕은 있습니다. 어디서 쓰고 있습니까?',
    'dir': '해볼 바탕은 있는데, 아직 선택지만 늘리고 있습니까?',
    'health': '쉴 여건을 마련했다면, 그 시간을 실제로 쓰고 있습니까?',
    'real_estate': '자금을 마련한 다음, 집을 고르는 답은 어디에 있을까?',
}
SHORTFALL = {
    'money': '더 벌 일을 잡았는데, 남는 돈은 줄어든다면?',
    'work': '인정받을수록 일이 몰린다면, 다음 기회도 기회일까?',
    'love': '더 잘하려고 할수록, 혼자 지치는 관계라면?',
    'people': '도울 수 있는 것과, 끝까지 떠안을 수 있는 것은 다릅니다.',
    'dir': '하고 싶은 일이 생겼는데, 버틸 여유도 있습니까?',
    'health': '쉬는 것까지 혼자 해내려고 하고 있지는 않습니까?',
    'real_estate': '살 수 있는 집과, 계속 감당할 수 있는 집은 다릅니다.',
}


def primary(p):
    concern=p.packet['concern']; f=frame(p); d=p.decision
    before,answer,after=OPENERS[concern]
    story=Story(QUESTIONS[concern],SCENES[concern],before,answer,after,
                '내가 바꿔야 할 한 가지 보기', 'free-core')
    # Unknown chart evidence does not become a confident personal diagnosis.
    if d in ('unobserved','period_only'):
        title=('올해 새로 들어온 역할, 내 생활에도 나타났을까?' if d=='period_only'
               else '사주에 없다고, 내 가능성도 없는 걸까?')
        return replace(story,title=title,
            lead=f'이번 사주에서 {p.term(p.target)}의 글자는 원래 배치에 없습니다. 이 빈칸을 가능성의 한계로 읽으면 중요한 것을 놓칩니다.',
            before='이 부분의 답은 사주 밖의 “',answer=f.document,after='”에서부터 이어집니다.',
            cta='이 빈칸을 어떻게 읽는지 보기')
    if d=='hidden_unexpressed':
        story=replace(story,lead=story.lead+' 이 사주에서는 속으로 정한 것을 밖에 꺼내는 쪽에 답을 둡니다.')
    elif d=='supply_without_target':
        story=replace(story,title=f'“{f.start}” 다음에서, 흐름이 끊긴다면?',
            lead=f'앞단계를 해내는 것과 원하는 대가를 얻는 것은 별개의 일입니다. {SCENES[concern]}')
    elif d=='visible_unrooted':
        story=replace(story,title='한 번은 됩니다. 그런데 왜 다음번은 달라질까?',
            lead=f'“{f.finish}”까지 정해도 그 약속을 계속 지킬 여건이 비어 있다면, 매번 처음부터 시작해야 할 수 있습니다. 이 사주는 시작한 뒤를 먼저 짚습니다.',
            before='두 번째에도 이어지게 만드는 것은 “',answer=f.support,
            after='”입니다.',cta='한 번을 꾸준함으로 바꾸는 답 보기')
    elif d=='support_shortfall':
        story=replace(story,title=SHORTFALL[concern],
            lead=f'겉으로 좋아 보이는 제안에도 내가 더 내야 할 시간과 몫이 붙습니다. 그 몫을 혼자 감당한다면, 새 기회가 “{f.cost}”로 바뀔 수 있습니다.',
            before='하나를 더 맡기 전에, 먼저 있어야 할 것은 “',answer=f.support,
            after='”입니다.',cta='지금 늘려도 되는지 답 보기')
    elif d=='constrained':
        story=replace(story,title=f'“{f.finish}”, 정해 놓고도 못 지키는 이유는?',
            lead=f'바라는 것과 이미 맡은 일이 서로 부딪힌다면 의욕만으로 풀리기 어렵습니다. 이 사주는 원한 것을 늘리기 전에, 발목을 잡는 다른 약속을 짚습니다.',
            before='먼저 풀어야 할 매듭은 “',answer=frame(p,p.controller).finish,
            after='” 쪽에 있습니다.',cta='나를 막는 약속이 무엇인지 보기')
    elif d=='supported':
        story=replace(story,title=SUPPORTED[concern],
            lead=f'이 사주에서는 “{f.start}” 다음을 받칠 바탕까지 함께 읽힙니다. 준비가 됐는데도 쓰지 않으면, 갖춘 것과 얻는 것 사이가 계속 벌어질 수 있습니다.',
            before='이미 가진 것을 결과로 바꾸려면 “',answer=f.finish,
            after='”부터 실제로 써 봐야 합니다.',cta='이미 가진 것을 어디에 쓸지 보기')
    if concern=='money' and p.target=='재성' and d in ('hidden_unexpressed','supply_without_target'):
        if choice(p,'choice3')=='keep':
            story=replace(story,title='돈은 들어왔는데, 왜 내 돈 같지 않을까?',
                lead='수입이 늘 때마다 쓸 자리도 같이 늘어난다면, 더 버는 것으로는 이 문제가 끝나지 않습니다. 당신의 사주는 돈을 받은 뒤의 한 장면을 먼저 짚습니다.',
                before='남길 돈을 정할 때는 “',answer='다 쓰고 남은 금액',after='”부터 보면 순서가 뒤집힙니다.',
                cta='내 돈을 남기는 순서 보기')
        elif choice(p,'choice')=='pay':
            story=replace(story,title='성과는 내 것인데, 보상도 내 몫이 될까?',
                lead='잘했다는 말은 들었는데 보상 얘기는 다음으로 미뤄졌다면, 더 열심히 하는 것만으로는 답이 나지 않을 수 있습니다.',
                before='다음 성과를 맡기 전에 꺼낼 질문은 “',
                answer='이 성과는 언제, 어떤 기준으로 급여에 반영되나요?',after='”입니다.',
                cta='보상 앞에서 꺼낼 한마디 보기')
        elif choice(p,'choice')=='invest':
            story=replace(story,title='수익이 났다는 것과, 내 돈이 됐다는 것은 다릅니다.',
                lead='화면의 수익을 이미 쓸 수 있는 돈처럼 생각했다면, 계산에서 빠진 것이 있습니다. 이 사주는 들어올 것 같은 돈과 실제로 남긴 돈을 나눠 읽습니다.',
                before='수익이라고 부르기 전에 빼야 할 것은 “',answer='확정하지 않은 이익과 아직 치르지 않은 비용',
                after='”입니다.',cta='내 몫으로 남은 돈의 차이 보기')
    if concern=='work' and choice(p,'choice')=='exam':
        story=replace(story,title='공부한 양과, 시험장에서 쓸 수 있는 답은 다릅니다.',
            lead='해설을 읽으면 알겠는데 혼자 답을 쓰면 막힌다면, 더 읽는 것만으로는 같은 빈칸이 남을 수 있습니다. 이번 사주에서는 준비한 것을 실제 평가에 연결하는 장면을 짚습니다.',
            before='다음 연습에서 놓치지 말아야 할 것은 “',answer=frame(p).finish,
            after='”입니다.',cta='아는 것을 답으로 바꾸는 순서 보기')
    return story


def timing(p):
    current=p.facts.get('period.current_decade',{}).get('value')
    nxt=p.facts.get('period.next_decade',{}).get('value')
    concern=p.packet['concern']
    if current and nxt:
        now=frame(p,current['group']); then=frame(p,nxt['group'])
        same=current['group']==nxt['group']
        if same:
            return Story('다음 10년에도 같은 운이라면, 달라질 수 있는 건 뭘까?',
                f'{current["start_year"]}~{current["end_year"]}년과 {nxt["start_year"]}~{nxt["end_year"]}년, 둘 다 “{now.finish}”을 먼저 읽는 구간입니다. 같은 주제가 이어질 때, 기다리는 것만으로 풀이가 끝나지는 않습니다.',
                '다음 구간에서 다시 잡아야 할 것은 “',then.support,
                '”입니다. 같은 주제를 다르게 쓸 여지가 여기 있습니다.',
                '같은 운을 다르게 쓰는 답 보기','free-period')
        return Story(f'{nxt["start_year"]}년부터, 지금과 같은 방식으로 읽지 않습니다.',
            f'지금은 “{now.finish}”을 앞에 놓고 읽습니다. 다음 10년에는 먼저 봐야 할 곳이 바뀝니다. {r.NAMES[concern]} 고민도 무엇부터 챙길지 순서를 다시 잡게 됩니다.',
            '다음 구간의 첫 질문은 “',then.finish,
            '”입니다. 지금의 질문과 나란히 놓으면 차이가 보입니다.',
            f'{nxt["start_year"]}년, 무엇이 달라지는지 보기','free-period')
    annual=p.facts['period.annual']['value']; f=frame(p,annual['group'])
    return Story(f'{annual["year"]}년, 원래 사주에 올해의 글자가 더해지면?',
        f'올해는 “{f.start}”을 시작하는 것과 그 뒤를 끝내는 것을 함께 읽습니다. {r.NAMES[concern]}의 답도 시작한 자리에서 한 걸음 더 들어가야 합니다.',
        '올해 끝까지 봐야 할 것은 “',f.finish,'”입니다.',
        '올해의 질문, 끝까지 보기','free-period')


MONEY_TRAPS = {
    '비겁': ('함께 벌기로 했는데, 돈은 누가 쥐고 있습니까?',
             '함께 내기로 한 돈이 내 카드에서 먼저 나가고 있다면, 같이 쓰는 돈과 내가 떠안은 돈은 달라집니다.',
             '돈을 합치기 전에, 각자 정해 둘 것은 “'),
    '식상': ('잘해 준 추가 작업, 그 값도 받고 있습니까?',
             '조금만 더 해 달라는 부탁을 받고 일이 커졌는데 처음 가격은 그대로라면, 실력을 더 쓸수록 내 몫이 줄어들 수 있습니다.',
             '더 해주기 전에 선을 그을 곳은 “'),
    '재성': ('‘이번엔 더 준다’는 말, 언제 내 돈이 됩니까?',
             '약속한 금액은 커졌는데 실제로 받는 날은 미뤄졌다면, 큰 숫자만 보고 좋아하기에는 한 단계가 남아 있습니다.',
             '좋은 제안인지 가르는 마지막 한 줄은 “'),
    '관성': ('매달 빠지는 돈, 지금도 필요한 약속입니까?',
             '예전에 정한 지출을 지금도 그대로 내고 있다면, 새로 번 돈이 오래된 약속을 메우는 데 먼저 쓰일 수 있습니다.',
             '다음 수입이 들어오기 전에 펼쳐 볼 것은 “'),
    '인성': ('싸게 시작한 일이, 끝까지 싼 일일까요?',
             '처음 안내받은 금액만 보고 결정했다면, 나중에 붙는 비용이 이득을 바꿔 놓을 수 있습니다.',
             '싸다는 말 뒤에서 끝까지 물어야 할 것은 “'),
}


def perspective(p):
    f=frame(p,p.lens_group)
    if p.packet['concern']=='money':
        title,lead,before=MONEY_TRAPS[p.lens_group]
    else:
        title=f'“{f.start}”, 그다음까지 서로 같은 생각일까?'
        lead=f'앞의 이야기만 정하고 뒷부분을 알아서 될 일로 남겼다면, “{f.cost}”까지 이어질 수 있습니다. 이 상담자는 그 사이에서 빠진 한 줄을 짚습니다.'
        before='처음 이야기할 때, 같이 정했어야 할 것은 “'
    return Story(title,lead,before,f.finish,'”입니다.',
                 '내가 놓치기 쉬운 한 줄 보기','free-perspective')


def story(p,stage):
    if stage=='portrait' and p.packet['character']['id']=='pungun' and p.decision!='withdrawn':
        from . import personal_portrait as portrait
        q=portrait.select(p);a=portrait.application(p,q)
        result=Story(portrait.heading(p,q),portrait.interpretation(p,q).core,
            '이번 고민에서 먼저 정할 것은 “',a.handle,'”입니다.',
            '내 성향과 이번 고민의 답 이어 읽기','free-core')
    else:
        result={'portrait':primary,'0':timing,'2':perspective}[stage](p)
        if stage=='portrait':
            from .counselor_focus import select
            focus=select(p)
            if focus:
                result=Story(focus['question'],focus['scene'].split('. ',1)[0]+'. '+focus['method_scene'], '',focus['answer'],'',
                    '이 질문의 답과 첫 행동 읽기','free-core')
    if 'user_requests_rest' in p.packet['boundaries']:
        result=replace(result,lead=result.lead+' 쉬겠다는 선택을 반영해 실행 과제를 붙이지 않습니다.',
            before='지금 이 풀이에서 먼저 지킬 것은 “',answer='쉬겠다고 정한 내 선택',after='”입니다.',cta='편할 때 설명 이어서 읽기')
    if 'explicit_no_contact' in p.packet['boundaries']:
        result=replace(result,title='이미 들은 거절을, 다른 뜻으로 풀지 않겠습니다.',
            lead=r.boundary_action(p),before='지금 지켜야 할 관계의 기준은 “',
            answer='추가 연락을 원하지 않는다는 상대의 뜻',after='”입니다.',cta='경계를 지키는 설명 읽기')
    return result


def visible_value(p,stage):
    """A second useful paragraph is earned before asking for the next click."""
    from .rule_free_depth import situation
    if r.boundary_action(p):
        return '사주의 설명은 이미 정한 경계를 뒤집을 이유가 아닙니다. 지금 새로 증명하거나 더 애써야 할 과제를 붙이지 않고, 계산한 내용과 생활의 선택을 나누어 읽습니다.'
    if stage=='portrait':
        if p.packet['character']['id']=='pungun':
            from .personal_portrait import interpretation
            return interpretation(p).scene
        from .counselor_focus import select
        focus=select(p)
        if focus:return focus['context']
        role=p.facts['role.'+p.source]['value']
        s=situation(p,p.source)
        if role['mode']=='absent':
            return f'결과를 앞에서 받치는 역할은 사주에 드러나지 않습니다. 실제 생활에서는 {s.occasion}에서 무엇이 이미 준비됐는지를 따로 봐야 합니다.'
        return f'이 고민에서 앞단계로 쓸 수 있는 힘은 {s.useful}입니다. 다만 {s.blind_spot}까지 이어지면, 공을 들인 것과 내게 남는 것이 달라집니다.'
    if stage=='0':
        annual=p.facts['period.annual']['value']
        s=situation(p,annual['group'])
        return f'올해 {annual["year"]}년에는 {s.occasion}도 함께 짚습니다. 여기서 {s.blind_spot}이 있는지 보면, 긴 시기의 이야기를 지금의 선택에 대입할 수 있습니다.'
    s=situation(p,p.lens_group)
    return f'이 장면에서 쓸 수 있는 방법은 {s.useful}입니다. 잘하려고 들인 노력에 무엇이 포함되고 무엇이 빠졌는지 나누면, 같은 선택도 다르게 볼 수 있습니다.'
