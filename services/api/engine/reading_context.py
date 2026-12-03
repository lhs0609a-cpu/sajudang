"""One request-local interpretation context, shared by every reading chapter.

Calculation remains in Features/calendar. Here we preserve provenance and
distinguish counted main roles, hidden components, seasonal support and actual
answers. No random prose, identity-based variation, or inferred life events.
"""
from dataclasses import dataclass
from .constants import HIDDEN, TEN_GOD_GROUP, ten_god
from .chart_synthesis import analyze, LABEL, POSITION, AREA, relation, contacts
from .specialist_reading import decide

VERSION = 'reading-context-v10-clear-journey'
GROUPS = tuple(LABEL)
FOCUS = {
    'pungun': ('비겁','관성'), 'baegun': ('인성','관성'), 'cheongam': ('인성','식상'),
    'sigye': ('관성','재성'), 'eunbyeol': ('식상','인성'), 'jeokhyeol': ('비겁','관성'),
    'monghwa': ('재성','인성'), 'seoyeok': ('비겁','관성'), 'paeseon': ('재성','비겁'),
    'myeonsang': ('식상','관성'), 'wolha': ('식상','관성'), 'hongmae': ('재성','비겁'),
    'yeondam': ('인성','식상'), 'hwagyeong': ('식상','관성'), 'haengsu': ('식상','재성'),
    'hunjang': ('인성','식상'), 'yakcho': ('인성','관성'), 'ilgwan': ('비겁','인성'),
    'nopa': ('관성','인성'), 'dongja': ('인성','식상'),
}
CONCERN_GROUP = {'money':'재성','work':'관성','people':'비겁','dir':'식상',
                 'health':'인성','real_estate':'재성','love':'관성'}

# Roles are interpreted as questions about conditions, not measured abilities.
MODE = {
    'expressed_rooted': '겉으로 맡는 역할과 안에서 받치는 조건을 함께 갖춘 배치요. 잘 드러나는 만큼 어디까지 맡을지 살피오.',
    'expressed_only': '밖으로 드러난 역할에 비해 아래에서 같은 역할을 받치는 글자가 없소. 기대받는 일과 실제 준비를 따로 확인하오.',
    'hidden_only': '윗줄에는 드러나지 않고 아래 글자 속에만 들어 있소. 알아서 드러나길 기다리기보다 쓸 기회를 어떻게 만들지 살피오.',
    'absent': '확인한 윗줄과 아래 글자 속에서 이 역할이 잡히지 않았소. 그 능력이 없다는 뜻은 아니며 생활에서 필요한 조건을 직접 확인하오.',
}
ROLE_QUESTION = {
    '비겁': ('스스로 고를 범위와 함께 나눌 범위가 구분되어 있소?', '내가 결정할 것과 함께 정할 것을 구분해 보시오.'),
    '식상': ('생각을 결과로 보여 줄 방법과 받아 줄 사람이 있소?', '설명만 하던 생각을 작은 결과로 보여 주시오.'),
    '재성': ('약속한 대가와 실제로 들일 시간·비용이 맞소?', '주고받을 범위와 비용을 약속 전에 확인하시오.'),
    '관성': ('맡은 책임을 해낼 권한과 기준도 함께 받았소?', '책임을 맡길 사람에게 우선순위와 결정권을 같이 확인하시오.'),
    '인성': ('도움과 정보를 얻은 뒤 실제로 써 볼 기회가 있소?', '도움받을 내용과 그것을 적용할 일을 연결해 보시오.'),
}


@dataclass(frozen=True)
class RoleEvidence:
    group: str
    counted: int
    stems: tuple
    roots: tuple
    main_roots: tuple
    season: bool

    @property
    def mode(self):
        if self.stems:
            return 'expressed_rooted' if self.roots else 'expressed_only'
        return 'hidden_only' if self.roots else 'absent'

    def proof(self):
        at = lambda positions: ' · '.join(POSITION[p] for p in positions) if positions else '없음'
        return (f'계산표에서 뜻이 “{LABEL[self.group]}”인 글자는 {self.counted}개요. '
                f'표의 윗줄에서 나온 곳: {at(self.stems)}. '
                f'이 개수와 별개로, 아래 글자 안에도 같은 뜻이 들어 있는 곳: {at(self.roots)}.')


def role_evidence(f):
    rows={}
    for group in GROUPS:
        stems=tuple(p['label'] for p in f.pillars if p['label']!='일주' and TEN_GOD_GROUP[ten_god(p['gan'],f.day_gan)]==group)
        roots=tuple(p['label'] for p in f.pillars if any(TEN_GOD_GROUP[ten_god(g,f.day_gan)]==group for g,_ in HIDDEN[p['ji']]))
        mains=tuple(p['label'] for p in f.pillars if TEN_GOD_GROUP[ten_god(HIDDEN[p['ji']][0][0],f.day_gan)]==group)
        rows[group]=RoleEvidence(group,sum(n for k,n in f.ten_gods.items() if TEN_GOD_GROUP[k]==group),
                                 stems,roots,mains,'월주' in mains)
    return rows


def answers(concern, lens_id, topic):
    """Read only labels validated against the current concern and character."""
    if not topic:
        return []
    from .topic import ask_spec
    from .character_consultation import enrich_spec
    spec=enrich_spec(ask_spec(concern),lens_id,concern)
    rows=[]
    for n in range(1,6):
        key='choice' if n==1 else f'choice{n}'
        options=spec.get('options' if n==1 else f'options{n}',[])
        picked=next((o for o in options if o['id']==topic.get(key)),None)
        question=spec.get('q' if n==1 else f'q{n}','')
        if not picked and n in (4,5):
            from .character_consultation import INTERVIEWS
            old=INTERVIEWS[lens_id]
            picked=next((o for o in old[2 if n==4 else 4] if o['id']==topic.get(key)),None)
            if picked:question=old[1 if n==4 else 3]
        if picked:
            rows.append({'slot':n,'question':question, 'label':picked['label']})
    return rows


def validated_topic(concern,lens_id,topic):
    """Keep independently valid answers, including an explicit rejection even
    when a different question contains a stale option from another concern."""
    if not isinstance(topic,dict):
        return None
    rows=answers(concern,lens_id,topic)
    return {('choice' if row['slot']==1 else f'choice{row["slot"]}'):
            topic['choice' if row['slot']==1 else f'choice{row["slot"]}'] for row in rows} or None


class ReadingContext:
    def __init__(self, f, lens_id, concern, topic=None):
        self.f, self.lens_id, self.concern = f,lens_id,concern
        self.synthesis=analyze(f)
        self.specialist=decide(f,lens_id)
        self.roles=role_evidence(f)
        self.topic=validated_topic(concern,lens_id,topic)
        self.answers=answers(concern,lens_id,self.topic)
        # User's concern anchors the analysis. Character preferences select
        # the counterweight; the largest count alone never chooses everything.
        self.primary=CONCERN_GROUP[concern]
        if concern=='love':
            from .bank import concern_group
            self.primary=concern_group(concern,f.sex)
        from .topic import focus_group
        focused=focus_group(f,concern,self.topic)
        if focused in self.roles:
            self.primary=focused
        if concern=='real_estate':
            from .real_estate_reading import focus
            self.primary=focus(self.topic) or self.primary
        self.secondary=next(g for g in FOCUS[lens_id] if g!=self.primary)
        # A concrete question overrides a broad income-source label.
        if concern=='money' and (self.topic or {}).get('choice3')=='earn':
            self.primary,self.secondary='식상','재성'
        self.action=self.specialist['action']
        self.review=self.specialist['counter']
        self.action_source='chart'
        self.answer_reading=None
        self.revised=False
        from .consultation_decisions import READINGS, ACTIONS
        if self.topic and self.topic.get('choice4') in ('a','b','c','d','e'):
            self.answer_reading=READINGS[lens_id][ord(self.topic['choice4'])-97]
        if self.topic and self.topic.get('choice5') in ('a','b','c','d','e'):
            self.action,self.review=ACTIONS[lens_id][ord(self.topic['choice5'])-97]
            self.action_source='answers'

        if self.topic and all(self.topic.get('choice'+str(n)) in ('a','b','c','d','e') for n in (4,5)):
            from .consultation_decisions import decide as answer_decision
            decision=answer_decision(lens_id,topic['choice4'],topic['choice5'])
            self.action,self.review=decision['action'],decision['review']
            self.action_source='answers'
        elif lens_id=='dongja' and self.topic and self.topic.get('choice4') in ('c','d'):
            # A request to rest is meaningful even without the fifth answer.
            self.action='고른 작은 일도 오늘은 미뤄도 되오. 새 해석을 더 읽지 않고 쉬는 것으로 마쳐도 좋소.'
            self.review='오늘의 쉼에 완료 조건을 더 붙이지 않겠소.'
            self.action_source='answers'

        if concern=='real_estate':
            from .real_estate_reading import action, question, subject
            # Keep explicit rest/no-contact boundaries in narrow consultations.
            if lens_id not in ('yeondam','dongja','yakcho') or self.action_source!='answers':
                self.action,self.review=action(self)
            if self.answer_reading:
                self.answer_reading=question(self)
            self.specialist={**self.specialist,'verdict':question(self),
                             'focus':subject(self),'action':self.action,'counter':self.review}

        from .concern_reading import action,question,subject
        self.action,self.review=action(self)
        if self.answers:self.action_source='answers'
        self.answer_reading=question(self) if any(a['slot']==4 for a in self.answers) else None
        self.specialist={**self.specialist,'verdict':question(self),'focus':subject(self),
                         'action':self.action,'counter':self.review}

    def revise(self):
        """An explicit mismatch withdraws the initial interpretation; it is
        not another hidden chart feature or proof of a contrary personality."""
        self.revised=True
        self.specialist={**self.specialist,'verdict':'앞선 설명과 다른 경험을 답했으므로 처음 결론을 보류하오. 계산한 배치와 실제 반응을 다시 나누어 살피겠소.'}
        if self.action_source!='answers':
            from .concern_reading import NAMES,subject
            self.action=f'앞선 {NAMES[self.concern]} 설명은 보류하겠소. 맞지 않는 이유를 다시 설명하거나 다른 경험을 찾아 맞출 필요는 없소.'
            self.review='사주에서 고른 질문이 실제 상황과 다르면 실제로 확인한 내용을 먼저 따르세요.'
            self.action_source='feedback'
        self.specialist.update(action=self.action,counter=self.review)

    def role_interpretation(self, group):
        from .concern_reading import role_interpretation
        return role_interpretation(self,group)

    def summary(self):
        from .concern_reading import insight
        return insight(self)['headline']

    def comparison(self):
        from .concern_reading import comparison
        return comparison(self)

    def timing(self,period):
        from .concern_reading import period_meaning
        return period_meaning(self,period)

    def scope(self):
        parts=['나를 나타내는 윗글자 하나는 빼고 셌소. 나머지 윗글자와, 아래 글자 안에서 중심이 되는 글자를 뜻별로 나누어 센 수요. 아래 글자에 담긴 다른 글자까지 계산에 넣은 값과는 다르오.']
        if not self.f.hour_known:
            parts.append('출생 시간을 몰라 세 기둥의 여섯 글자만 사용했어요. 실제 시간을 알게 되면 글자의 비중과 해석이 달라질 수 있어요.')
        if self.f.correction.get('boundary_note'):
            parts.append(self.f.correction['boundary_note'])
        if self.f.top_ten_god_tied:
            parts.append('가장 많은 역할은 동률입니다. 하나의 성격으로 단정하지 않습니다.')
        return parts

    def signature(self):
        """Internal semantic audit key: neither identity nor display-only numbers."""
        return (self.primary,self.secondary,self.f.strength,
                tuple((k,r.mode,r.season,r.stems,r.main_roots) for k,r in self.roles.items()),
                self.synthesis['month_role'],self.synthesis['private_role'],
                self.synthesis['period_year_relation'])
