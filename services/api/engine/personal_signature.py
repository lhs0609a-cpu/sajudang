"""Interpret combinations, not identities. Every branch has chart evidence.

These are traditional interpretive hypotheses, not measured personality traits.
The caller renders voice and keeps the evidence available to the reader.
"""
from .constants import HIDDEN, TEN_GOD_GROUP, ten_god

ROLE = {"비겁": "내 기준과 독립성", "식상": "표현과 결과물", "재성": "성과와 주고받는 몫",
        "관성": "책임과 약속", "인성": "이해와 준비"}

# Each pair contains a tension, a situation where it matters, and a distinction.
PAIRS = {
    frozenset(("비겁", "식상")): (
        "내가 정한 방식을 직접 결과로 보여 주려는 쪽",
        "방법까지 세세하게 정해진 일을 할 때보다 목표만 합의하고 과정을 맡을 때 장점을 쓰기 좋은 배치요.",
        "다만 의견을 낼 자유와 다른 사람의 수정 요청을 받는 일은 함께 가야 하오. 수정받는 것을 내 방식 전체에 대한 부정으로 받아들이는지 살펴보시오."),
    frozenset(("비겁", "재성")): (
        "내가 결정하고 싶다는 마음과 결과를 남기고 싶다는 기준이 함께 움직이는 쪽",
        "함께 일할 때 성과가 좋아도 비용이나 결정권이 불분명하면 만족하기 어려운 상황으로 읽소.",
        "돈 자체가 문제인지, 내가 들인 몫을 인정받지 못한 것이 문제인지 나누면 필요한 대화가 달라지오."),
    frozenset(("비겁", "관성")): (
        "내 판단을 지키려는 쪽과 맡은 약속을 지키려는 쪽이 맞서는 배치",
        "책임은 맡았는데 방법을 정할 권한은 없을 때 두 기준이 부딪칠 수 있소.",
        "일을 싫어하는 것과 결정권 없이 책임지는 것이 싫은 것은 다르오. 이 차이를 먼저 살피는 해석이오."),
    frozenset(("비겁", "인성")): (
        "충분히 이해한 뒤 내 판단으로 움직이려는 쪽",
        "설명을 납득하면 혼자 이어 갈 수 있지만, 이유 없이 빨리 결정하라는 요구에서는 멈추기 쉬운 배치로 읽소.",
        "정보가 더 필요한지, 이미 아는 내용인데 선택의 책임이 부담스러운지 구분하시오. 전자에는 확인이, 후자에는 작은 시험이 도움이 되오."),
    frozenset(("식상", "재성")): (
        "아이디어를 결과물로 만들고 그 결과가 실제로 쓰이기를 바라는 쪽",
        "잘 만들었다는 칭찬만 듣는 일보다 누가 쓰고 어떤 대가를 주는지 분명한 일에서 두 역할이 연결되오.",
        "더 잘 만드는 문제와 제값을 정하는 문제를 분리하시오. 완성도를 높여도 작업 범위와 대가를 정하지 않으면 정산 문제는 남을 수 있소."),
    frozenset(("식상", "관성")): (
        "더 나은 방법을 말하려는 쪽과 정해진 기준을 지키려는 쪽이 함께 있는 배치",
        "문제를 발견하고도 말하면 관계가 불편해질까 망설이는 상황에서 두 기준이 충돌하는 것으로 읽소.",
        "기준을 없애고 싶은지, 기준은 지키되 방법을 바꾸고 싶은지 구분하시오. 후자라면 비판과 함께 시험해 볼 대안을 제시하는 편이 뜻을 전달하기 쉽소."),
    frozenset(("식상", "인성")): (
        "충분히 이해하고 싶은 마음과 직접 해보고 싶은 마음이 번갈아 앞서는 쪽",
        "배운 것을 내 방식으로 바꾸는 일에서 두 역할을 함께 쓸 수 있소. 반대로 준비만 늘리거나 확인 없이 시작하면 한쪽이 남소.",
        "더 배워야 한다는 생각이 들 때, 실제로 막힌 질문을 한 문장으로 적으시오. 질문이 구체적이면 조사하고, 막힌 곳이 없다면 작은 결과부터 만들어 보시오."),
    frozenset(("재성", "관성")): (
        "결과와 책임을 함께 따지는 쪽",
        "목표가 분명한 일에서는 집중할 기준이 생기지만, 기대하는 성과만 커지고 권한이 그대로일 때 부담이 늘어나는 배치로 읽소.",
        "잘 해내는 것과 모든 요구를 받아들이는 것은 다르오. 추가로 맡을 일이 생기면 기존 일 중 무엇을 미룰지도 함께 정하시오."),
    frozenset(("재성", "인성")): (
        "현실에 쓸모가 있어야 한다는 기준과 충분히 이해해야 한다는 기준을 함께 가진 쪽",
        "배움에 시간과 돈을 쓰면서도 언제 실제 성과로 이어질지 따지는 상황으로 읽소.",
        "좋은 자료를 모은 것과 직접 써 본 것은 구별하시오. 이미 아는 내용 하나를 어디에 적용할지 정하면 준비를 계속할 이유도 더 분명해지오."),
    frozenset(("관성", "인성")): (
        "기준을 이해하고 준비해서 책임을 다하려는 쪽",
        "해야 할 일의 기준이 선명하면 준비 방향을 잡기 좋지만, 요구가 계속 바뀌면 확인과 수정이 길어지는 배치로 읽소.",
        "능력이 부족해서 더 준비하는지, 끝났다고 인정받을 기준이 없어서 준비를 멈추지 못하는지 나누시오. 후자에는 공부보다 완료 기준에 대한 합의가 먼저요."),
}


def portrait(x):
    ordered = sorted(x.grp, key=lambda g: (-x.grp[g], list(x.grp).index(g)))
    a, b = ordered[:2]
    tied = [g for g in ordered if x.grp[g] == x.grp[a]]
    evidence = " · ".join(f"{g} {x.grp[g]}자" for g in ordered)
    if x.grp[b] == 0:
        title = f"{ROLE[a]}이 뚜렷한 배치"
        ps = [f"이번 명식의 본기 집계에서는 **{ROLE[a]}**에 해당하는 글자가 {x.grp[a]}자로 모여 있소. 한 역할에 집중된 구성으로 읽되, 다른 능력이 없다고 해석하지는 않소."]
    else:
        tension, scene, distinction = PAIRS[frozenset((a, b))]
        title = tension
        ps = [f"핵심은 **{tension}**이라는 점이오. {ROLE[a]}({a} {x.grp[a]}자)과 {ROLE[b]}({b} {x.grp[b]}자)을 함께 보고 고른 해석이오.", scene, distinction]
    if len(tied) > 1:
        ps.append("가장 많은 역할은 " + " · ".join(ROLE[g] for g in tied) + "으로 동률이오. 한 성향이 압도한다고 말할 수 없으며, 위 두 역할의 조합만으로 전체를 설명하지는 않소.")
    month_pillar = next((p for p in x.pills if p['label'] == '월주'), None)
    month = TEN_GOD_GROUP[ten_god(HIDDEN[month_pillar['ji']][0][0], x.f.day_gan)] if month_pillar else None
    private = x.spouse
    if month and month != private:
        ps.append(f"또 하나의 차이는 글자가 놓인 자리요. 월지 본기는 {ROLE[month]}({month}), 일지 본기는 {ROLE[private]}({private})이오. 전통 해석에서는 월지를 일상 환경, 일지를 가까운 생활과 연결해 읽소. 바깥에서 요구받는 기준과 가까운 관계에서 편안한 기준이 다를 수 있다는 가설이지, 실제 직장이나 관계를 확인한 사실은 아니오.")
    strength = {
        "신강": "자기 쪽을 받치는 비중이 큰 신강으로 계산됐소. 위 조합을 읽을 때도 시작할 용기만 보태기보다, 이미 정한 방법을 언제 수정할지 함께 살피오. 이것이 실제 자신감이나 능력의 점수는 아니오.",
        "신약": "자기 쪽을 받치는 비중이 작은 신약으로 계산됐소. 위 조합을 의욕의 많고 적음으로 읽기보다, 맡은 일을 유지할 시간과 도움까지 갖췄는지 함께 살피오. 마음이 약하거나 능력이 부족하다는 뜻은 아니오.",
        "중화": "자기 쪽을 받치는 비중이 중화로 계산됐소. 밀어붙이거나 물러서는 한쪽 성격으로 묶기보다, 위 두 기준 중 어느 쪽을 먼저 적용할지 상황별로 살피오.",
    }
    ps.append(strength[x.f.strength])
    hidden = []
    absent = []
    for g in x.missing:
        positions = [p['label'] for p in x.pills if any(TEN_GOD_GROUP[ten_god(stem, x.f.day_gan)] == g for stem, _ in HIDDEN[p['ji']])]
        (hidden if positions else absent).append((g, positions))
    if hidden:
        g, positions = hidden[0]
        ps.append(f"놓치기 쉬운 차이도 있소. **{ROLE[g]}({g})은 본기 집계에서는 0자지만, {', '.join(positions)}의 안쪽 글자에는 있소.** 그러므로 그 역할이 아예 없다고 말하면 이 명식의 일부를 놓치오.")
    elif absent:
        g, _ = absent[0]
        ps.append(f"확인한 글자에서 {ROLE[g]}({g})은 잡히지 않았소. 이것은 계산 범위의 설명이며, 실제 생활에서 그 능력이나 관계가 없다는 판정은 아니오.")
    if not x.f.hour_known:
        ps.append("출생 시간을 몰라 시주는 제외했소. 시간을 알게 되면 역할의 순서와 지금의 조합 해석이 달라질 수 있소.")
    return dict(id="self", title=title, paragraphs=ps,
                source=f"근거 · 일간 {x.f.day_gan} · {evidence} · 강약 {x.f.strength} · 일간 자신을 뺀 천간과 지지 본기를 집계, 지장간 별도 확인",
                question="내 사주의 두드러진 역할들은 어떻게 함께 작용하나?")


def concern_reading(x, lens_id, concern, topic):
    """Use the same validated context as the existing answer-driven actions."""
    from .reading_context import ReadingContext
    from .rule_consultation import FRAMES
    ctx = ReadingContext(x.f, lens_id, concern, topic)
    role = ctx.roles[ctx.primary]
    frame = FRAMES[concern][list(ROLE).index(ctx.primary)]
    names = {"money": "돈", "work": "일", "love": "연애", "people": "사람 관계",
             "dir": "진로", "health": "생활과 휴식", "real_estate": "집과 계약"}
    subject = names[concern]
    if role.mode == 'absent':
        claim = f"이번 {subject} 풀이에서는 **{frame.finish}을 실제로 확인하는 것**을 먼저 두오."
        mechanism = f"{ROLE[role.group]}으로 읽는 {role.group}이 확인한 천간과 지장간에서 잡히지 않았소. 이 역할의 강점을 단정하는 대신, {frame.start}과 {frame.finish}이 실제로 연결되는지 보는 해석을 택했소."
        scene = f"예를 들어 {frame.start}은 정했는데 {frame.finish}은 아직 말로만 남아 있다면, 기대와 실제 조건 사이에 차이가 생길 수 있소. 없는 능력을 보충하라는 뜻이 아니라 미확인 조건을 알아보자는 뜻이오."
    elif role.mode == 'hidden_only':
        claim = f"이번 {subject} 풀이의 핵심은 **알고 있거나 생각한 것을 상대가 알 수 있는 조건으로 꺼내는 것**이오."
        mechanism = f"{role.group}이 천간에는 없지만 {', '.join(role.roots)}의 지장간에는 있소. {ROLE[role.group]}을 없다고 읽지 않고, 안쪽에 있는 역할을 어떻게 드러낼지 살피는 배치요."
        scene = f"생활에 대입하면 {frame.start}에 관해 내 생각은 있지만 {frame.finish}을 아직 함께 정하지 않은 상황을 먼저 보오. 이미 구체적으로 합의했다면 이 설명은 그 상황에 맞지 않소."
    elif role.mode == 'expressed_only':
        claim = f"이번 {subject} 풀이에서는 **겉으로 맡은 역할과 그것을 지속할 여건을 맞추는 것**이 먼저요."
        mechanism = f"{role.group}은 {', '.join(role.stems)} 천간에 드러나지만 같은 역할의 지장간 뿌리는 없소. 역할이 보이는 것과 꾸준히 유지할 조건이 있는 것을 따로 읽은 이유요."
        scene = f"예를 들어 {frame.finish}을 약속했더라도 {frame.support}이 없다면, 의지만으로 그 약속을 지키려다가 {frame.cost}이 생길 수 있소. 약속을 크게 하기 전에 받칠 조건을 확인하는 쪽이오."
    elif x.f.strength == '신약':
        claim = f"이번 {subject} 풀이에서는 **잘 해낼 방법보다 지금 감당할 범위를 먼저 정하는 것**에 무게를 두오."
        mechanism = f"{role.group}이 천간과 지장간에 함께 있지만 일간의 강약은 신약이오. {ROLE[role.group]}의 역할이 보인다는 것만으로 부담도 충분히 감당한다고 결론 내리지 않았소."
        scene = f"생활에서는 {frame.start}을 더 늘리기 전에 {frame.support}이 따라오는지 살피는 것으로 옮길 수 있소. 같은 목표라도 내가 전부 맡는 경우와 도움을 나누는 경우는 필요한 시간과 부담이 다르오."
    else:
        claim = f"이번 {subject} 풀이에서는 **이미 있는 조건을 구체적인 결과로 연결하는 것**에 무게를 두오."
        mechanism = f"{role.group}이 {', '.join(role.stems)} 천간에 드러나고 {', '.join(role.roots)} 지장간에서도 받치오. 강약은 {x.f.strength}이므로 이 역할이 드러나는 통로와 받침을 함께 확인한 배치요."
        scene = f"생활에 대입하면 {frame.start}을 마련한 뒤에도 {frame.finish}이 흐릿하게 남은 곳을 먼저 보오. 조건을 더 모으는 것보다 이미 정한 내용을 실제로 실행할 단계가 빠져 있지 않은지 확인하는 해석이오."
    seasonal = (f"특히 태어난 달의 본기도 {role.group}이므로, 단순한 개수뿐 아니라 월지의 역할까지 같은 방향으로 읽었소."
                if role.season else f"다만 태어난 달의 본기는 {role.group}이 아니오. 이 역할 하나가 사주 전체를 지배한다고 확대하지는 않소.")
    # Explicit answers take priority; otherwise the calculated branch must also
    # change the action, not just the explanation before a universal checklist.
    if ctx.answers:
        action, review = ctx.action, ctx.review
    elif role.mode == 'absent':
        action = f"{frame.document}에서 {frame.finish}에 해당하는 내용을 찾아보시오. 비어 있다면 그 답을 아는 사람이나 자료부터 정하시오."
        review = f"{frame.finish}이 이미 확인되어 있다면 이 점검은 끝난 것이오. 없을 것이라고 가정해 문제를 더 찾지 마시오."
    elif role.mode == 'hidden_only':
        action = f"{frame.finish}에 대한 내 생각을 한 문장으로 적어, 함께 결정할 사람에게 같은 뜻으로 이해했는지 확인하시오."
        review = "이미 같은 내용으로 합의했다면 말하지 못하는 성향이라고 억지로 연결하지 마시오. 다음으로 실제 실행에서 막힌 조건을 보시오."
    elif role.mode == 'expressed_only':
        action = f"{frame.finish}을 약속한 내용 옆에 {frame.support}이 확보됐는지 표시하시오. 빠진 조건 하나를 먼저 보완하시오."
        review = "지속할 여건까지 이미 갖췄다면 받침이 부족하다는 생활 해석은 맞지 않소. 계산 배치와 실제 여건을 구분하시오."
    elif x.f.strength == '신약':
        action = f"{frame.document}에서 현재 맡은 부분과 다른 사람에게 나눌 수 있는 부분을 구분하시오. 더 맡기 전에 {frame.support}을 확보할 수 있는지 먼저 보시오."
        review = "시간과 도움에 여유가 있다면 부담이 크다는 해석을 그대로 적용하지 마시오. 신약이라는 이름으로 실제 역량을 낮춰 보지 마시오."
    else:
        action = f"{frame.document} 한 건을 골라 {frame.start}에서 {frame.finish}까지 이어졌는지 확인하시오. 중간에 멈췄다면 바로 다음에 할 일과 담당자를 정하시오."
        review = "이미 결과까지 이어졌다면 같은 점검을 반복할 필요는 없소. 그때 도움이 된 조건을 다음에도 유지할 수 있는지 보시오."
    if not ctx.answers and role.mode == 'expressed_rooted':
        if concern == 'money':
            action = ("지금 맡은 일 하나의 보수, 직접 드는 비용, 필요한 시간을 나란히 적으시오. 추가 일을 받기 전에 실제로 남는 몫과 쓸 수 있는 시간을 비교하시오."
                      if x.f.strength == '신약' else
                      "최근 마친 일 하나에서 약속한 작업 범위와 실제로 한 일, 받을 금액과 지급일을 나란히 적으시오. 차이가 있다면 다음 일을 시작하기 전에 그 조건부터 맞추시오.")
        elif concern == 'love':
            action = ("다음 만남에서 각자 낼 수 있는 시간과 비용을 먼저 이야기하시오. 마음을 증명하려고 무리하기보다 지금 가능한 약속 하나를 함께 정하시오."
                      if x.f.strength == '신약' else
                      "다음에 만나자는 말에서 한 걸음 더 나아가, 둘 다 가능한 날짜와 장소를 함께 정하시오. 상대의 답이 없다면 혼자 계획을 확정하지 마시오.")
    ps = [claim, mechanism, scene, seasonal]
    if ctx.answers:
        ps.append("그대가 직접 알려 준 상황은 " + " · ".join(f"「{r['label']}」" for r in ctx.answers) + "이오. 이 부분은 사주로 알아낸 사실이 아니라 선택한 답이오. 그래서 아래 행동도 그 답을 우선해 골랐소.")
    else:
        ps.append("현재 생활 상황에 대한 답은 받지 못했소. 위 장면은 확인할 사례이며, 그대에게 이미 일어난 일로 단정하지 않소.")
    ps.append("**지금 적용할 한 가지.** " + action)
    if review:
        ps.append("**이 설명이 맞지 않을 때.** " + review)
    if concern == 'love':
        ps.append("상대의 감정과 만남의 결과는 이 명식으로 알 수 없소. 상대가 실제로 말한 뜻과 동의 여부를 우선하시오.")
    if concern == 'health':
        ps.append("이 내용은 일정과 휴식을 돌아보는 해석이며 몸 상태나 질병을 판단하는 분석은 아니오.")
    return dict(id={"health":"rhythm", "real_estate":"estate"}.get(concern, concern),
                title=f"{subject}에서 먼저 풀어야 할 연결", paragraphs=ps, key=0,
                key_q=f"지금 {subject} 고민에서 무엇부터 바꿔야 하나?",
                source=role.proof() + f" 강약 {x.f.strength} · 월지 본기 {'해당' if role.season else '비해당'} · 행동 근거: {'직접 고른 답' if ctx.answers else '명식 배치에서 고른 점검'}",
                question=f"지금 {subject} 고민에서 무엇부터 바꿔야 하나?")
