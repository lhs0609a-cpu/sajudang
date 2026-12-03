"""Deterministic interpretation: facts -> competing rules -> selected conclusion.

There is no answer bank, random variation, remote model or birth-ID lookup.
Lexical terms and grammar remain code; complete personal readings do not.
"""
from dataclasses import dataclass
from html import escape
from .evidence_packet import build as evidence, VERSION as EVIDENCE_VERSION
from .constants import TEN_GOD_GROUP

def particle(word, pair):
    final=word[-1:]
    consonant=bool(final and '가'<=final<='힣' and (ord(final)-0xAC00)%28)
    if pair==('으로','로') and final and '가'<=final<='힣' and (ord(final)-0xAC00)%28==8:
        consonant=False
    return word+pair[0 if consonant else 1]

VERSION='rule-reading-v40-personal-decision-outcomes'
GROUPS=('비겁','식상','재성','관성','인성')
NAMES={'money':'돈','work':'일','love':'연애','people':'사람 관계','dir':'진로','health':'회복과 생활','real_estate':'부동산'}
# Vocabulary names the domain of a calculated role; no advice paragraphs.
TERMS={
 'money':('자금의 결정권','수입을 만드는 결과','대가의 회수와 보유','고정된 지출 약속','정보와 지원'),
 'work':('업무의 자율성','제안과 산출물','일의 보상','책임과 권한','학습과 지원'),
 'love':('개인의 경계','감정의 표현','관계에 쓰는 시간','관계의 약속','상대의 말을 받아들이는 방식'),
 'people':('관계의 경계','요구를 전하는 방식','나누는 시간과 비용','역할의 분담','서로 제공하는 도움'),
 'dir':('선택의 주도권','재능을 쓰는 방식','현실적인 자원','외부의 기준','학습과 준비'),
 'health':('생활의 자율성','활동에 쓰는 힘','생활 자원의 배분','책임에 쓰는 힘','회복을 받치는 여건'),
 'real_estate':('공동 결정권','공간의 활용','자금의 운용','권리와 의무','거주를 받치는 여건'),
}
# Concrete objects used to turn a calculated decision into a checkable question.
# These are nouns, not canned diagnoses or completed situation-specific answers.
CHECK_ITEMS={
 'money':('함께 쓰는 돈의 결정권','판매하거나 제공할 결과물','보상액과 지급 조건','반복되는 지출의 한도','확인하지 못한 비용과 조건'),
 'work':('업무 순서를 정할 권한','제안이나 작업 결과','보상액과 지급 기준','담당 범위와 마감','검토받을 자료와 시간'),
 'love':('각자 지킬 시간과 경계','서운할 때 바라는 구체적인 행동','함께 쓰는 시간과 비용','서로 동의한 약속','서로의 말을 확인할 시간'),
 'people':('부탁을 받아들일 범위','상대에게 바라는 구체적인 행동','도움에 쓰는 시간과 비용','분담할 일과 마감','도움을 요청할 내용'),
 'dir':('선택에서 지킬 우선순위','직접 해볼 작은 작업','배우는 동안 필요한 자원','새 역할의 업무와 책임','아직 답하지 못한 질문'),
 'health':('생활에서 조정할 범위','활동을 마칠 기준','휴식을 위해 비울 일정','쉬는 시간에 남는 의무','회복할 시간을 지킬 여건'),
 'real_estate':('공동으로 결정할 범위','거주에 필요한 조건','계속 감당할 주거 비용','계약 문서의 권리와 의무','확인하지 못한 거주 조건'),
}
POSITIONS={'년주':'년주','월주':'월주','일주':'일주','시주':'시주'}
MODE_WORD={'expressed_rooted':'천간에 드러나고 지지에도 뿌리를 둔',
 'expressed_only':'천간에만 드러난','hidden_only':'지장간에만 놓인','absent':'계산 범위에서 발견되지 않은'}
# Operations are symbolic interpretation decisions, not guaranteed outcomes.
OPERATIONS={'supply_without_target':'연결 조건의 확보','unobserved':'다른 근거를 통한 보완',
 'period_only':'시기와 원국의 구분','visible_unrooted':'지속 조건의 확보',
 'hidden_unexpressed':'드러낼 통로의 확보','support_shortfall':'감당할 여건의 보강',
 'constrained':'제약의 조정','supported':'이미 있는 구조의 활용','withdrawn':'해석의 보류'}

class RuleContext:
    """Compatibility context containing inputs only; no prewritten verdicts."""
    def __init__(self,f,lens_id,concern,topic=None):
        from .reading_context import validated_topic,answers
        self.f,self.lens_id,self.concern=f,lens_id,concern
        self.topic=validated_topic(concern,lens_id,topic)
        self.answers=answers(concern,lens_id,self.topic)
        self.revised=False
    def revise(self):self.revised=True

@dataclass
class Plan:
    packet: dict
    facts: dict
    target: str
    source: str
    controller: str
    decision: str
    operation: str
    evidence_ids: list
    alternatives: list
    topic: str
    lens_group: str

    def term(self,group):
        if self.packet['concern']=='work' and self.facts.get('input.choice',{}).get('value',{}).get('option_id')=='exam':
            return ('학습 계획의 주도권','답안을 만드는 과정','준비 시간과 비용','시험 규칙과 평가 기준','이해와 복습')[GROUPS.index(group)]
        from .salary_context import applies as salary
        if salary(self):
            return ('업무의 결정권','평가에 드러나는 성과','급여와 보상 조건','업무 책임과 평가 일정','학습과 피드백')[GROUPS.index(group)]
        if self.packet['concern']=='money' and group=='재성':
            goal=self.facts.get('input.choice3',{}).get('value',{}).get('option_id')
            if goal=='earn':return '결과를 수입으로 바꾸는 통로'
            if goal=='keep':return '남기는 돈의 관리'
        return TERMS[self.packet['concern']][GROUPS.index(group)]
    @property
    def role(self):return self.facts['role.'+self.target]['value']
    @property
    def conclusion_key(self):
        return ':'.join((self.target,self.source,self.decision,self.lens_group,
                         self.facts['chart.strength']['value']['classification']))

def analyze(f,lens_id,concern,topic=None,*,revised=False,incoming=None):
    p=evidence(f,lens_id,concern,topic,incoming=incoming)
    facts={r['id']:r for r in p['facts']}
    principal=next(r for r in p['findings'] if r['id']==p['principal_finding_id'])
    if principal['rule']=='five-role-generation':source,target=principal['subject']
    else:
        target=principal['subject'];source=GROUPS[(GROUPS.index(target)-1)%5]
    controller=GROUPS[(GROUPS.index(target)-2)%5]
    r=facts['role.'+target]['value'];s=facts['role.'+source]['value'];c=facts['role.'+controller]['value']
    strength=facts['chart.strength']['value']
    support=sum(facts['role.'+g]['value']['counted'] for g in ('비겁','인성'))
    load=sum(facts['role.'+g]['value']['counted'] for g in ('식상','재성','관성'))
    annual=facts['period.requested' if incoming else 'period.annual']['value']
    # Priority is explicit and inspectable. Mutually exclusive placement rules
    # never both assert their conclusions. Context cannot manufacture a root.
    tests=[
      ('withdrawn',revised,['chart.scope']),
      ('supply_without_target',r['mode']=='absent' and s['mode']!='absent',['role.'+target,'role.'+source]),
      ('period_only',r['mode']=='absent' and annual['group']==target,['role.'+target,'period.requested' if incoming else 'period.annual']),
      ('unobserved',r['mode']=='absent',['role.'+target,'chart.scope']),
      ('visible_unrooted',r['mode']=='expressed_only',['role.'+target]),
      ('hidden_unexpressed',r['mode']=='hidden_only',['role.'+target]),
      ('support_shortfall',strength['classification']=='신약' and target in ('식상','재성','관성') and load>support,
       ['chart.strength',*('role.'+g for g in GROUPS)]),
      ('constrained',bool(c['season']) and len(c['main_roots'])>len(r['main_roots']),['role.'+target,'role.'+controller]),
      ('supported',r['mode']=='expressed_rooted',['role.'+target,'chart.strength']),
    ]
    selected=next(row for row in tests if row[1])
    alternatives=[{'rule':key,'matched':bool(match),'selected':key==selected[0],'evidence_ids':ids}
                  for key,match,ids in tests]
    # Character focus selects an actually observed secondary role. Keep ties
    # explicit: priority is editorial, never another calculation of the chart.
    focus=p['character']['role_focus']
    observed=[g for g in focus if facts['role.'+g]['value']['mode']!='absent']
    lens_group=max(observed,key=lambda g:(facts['role.'+g]['value']['season'],len(facts['role.'+g]['value']['main_roots']),len(facts['role.'+g]['value']['stems']))) if observed else focus[0]
    disclosures=[facts[i]['value']['answer'] for i in p['user_disclosure_ids']]
    return Plan(p,facts,target,source,controller,selected[0],OPERATIONS[selected[0]],selected[2],alternatives,
                ' · '.join(disclosures),lens_group)

def conclusion(p):
    from .rule_consultation import headline as compose
    return compose(p)


def proof(p,group=None):
    group=group or p.target;r=p.facts['role.'+group]['value']
    stem=[];hidden=[]
    for ident,row in p.facts.items():
        if ident.endswith('.stem_role') and TEN_GOD_GROUP[row['value']['ten_god']]==group:
            stem.append(ident.split('.')[1]+' '+row['value']['stem']+'('+row['value']['ten_god']+')')
        if ident.endswith('.hidden'):
            for item in row['value']:
                if TEN_GOD_GROUP[item['ten_god']]==group:
                    hidden.append(ident.split('.')[1]+' '+item['stem']+'('+item['ten_god']+')')
    return f'{group} · 천간(윗줄): {", ".join(stem) or "없음"}. 지장간(아래 글자 속): {", ".join(hidden) or "없음"}. 천간·지지 본기 집계 {r["counted"]}개, 월지 본기 '+('해당' if r['season'] else '비해당')+'.'

def application(p):
    label=p.term(p.target)
    # The object comes from the user's chosen question, not a guessed episode.
    context=f'직접 고른 상황은 “{p.topic}”입니다. ' if p.topic else '세부 상황은 아직 입력되지 않았습니다. '
    if 'explicit_no_contact' in p.packet['boundaries']:
        return context+boundary_action(p)
    if 'user_requests_rest' in p.packet['boundaries']:
        return context+f'{label}을 점검하는 일도 지금 실행할 과제로 두지 않습니다. 쉬겠다는 답을 이번 판단의 실행 조건으로 적용합니다.'
    if p.decision in ('unobserved','period_only'):
        return context+f'{label}에 관한 실제 경험이나 조건이 다음 판단에 필요한 정보입니다. 원국에서 없는 근거를 채워 넣어 결론을 강화하지 않습니다.'
    target=('천간에 드러난 '+label if p.decision=='visible_unrooted' else '지장간에 놓인 '+label if p.decision=='hidden_unexpressed' else label)
    return context+f'이 배치에서 선택한 판단 기준은 {p.operation}입니다. '+question(p)

def boundary_action(p):
    if 'explicit_no_contact' in p.packet['boundaries']:
        return '연락을 원하지 않는다는 뜻을 존중해 추가 연락을 멈춥니다. 다른 계정이나 지인을 통한 연락도 포함합니다.'
    if 'user_requests_rest' in p.packet['boundaries']:
        return '쉬겠다는 선택을 우선합니다. 지금 실행할 과제는 없습니다.'
    if p.decision=='withdrawn':return '앞선 결론을 보류합니다. 맞는 경험을 찾아 설명에 끼워 맞출 필요는 없습니다.'
    return ''

def question(p):
    obj=CHECK_ITEMS[p.packet['concern']][GROUPS.index(p.target)]
    if p.packet['concern']=='money' and p.facts.get('input.choice3',{}).get('value',{}).get('option_id')=='keep':obj='같은 기간의 수입·지출과 남길 금액'
    if p.decision=='supply_without_target':return f'{p.term(p.source)}의 결과가 {particle(obj,("으로","로"))} 이어지는 조건은 정해져 있습니까?'
    if p.decision=='hidden_unexpressed':return f'{particle(obj,("은","는"))} 생각 속에만 있습니까, 확인할 수 있는 말이나 기록으로 정해져 있습니까?'
    if p.decision=='visible_unrooted':return f'{particle(obj,("을","를"))} 반복해서 유지할 사람·시간·자원은 확보되어 있습니까?'
    if p.decision=='support_shortfall':return f'{particle(obj,("을","를"))} 늘리기 전에 필요한 지원을 누가, 어디까지 맡습니까?'
    if p.decision=='constrained':return f'{p.term(p.controller)}의 조건 중 {particle(obj,("을","를"))} 제한하는 것은 무엇입니까?'
    if p.decision in ('unobserved','period_only'):return f'{obj}에 관해 사주 밖에서 확인한 사실은 무엇입니까?'
    return f'현재의 {particle(obj,("을","를"))} 어떤 상황에서 실제로 사용하고 있습니까?'

def character(p):
    g=p.lens_group;r=p.facts['role.'+g]['value'];t=p.term(g)
    axes=p.packet['character']['axes']
    axis=axes[0]
    focus=f'이 상담자는 {g}에 해당하는 {particle(t,("을","를"))} 추가로 비교합니다. '
    observations=[]
    for axis in axes:
        if axis in ('strength','balance'):
            strength=p.facts['chart.strength']['value'];bal=p.facts['chart.balance']['value']
            observations.append(f'강약은 {strength["classification"]}, 보완 오행은 {bal["balancing_element"] or "미확정"}입니다. '+
                f'{t}의 배치와 감당 조건을 별개로 비교합니다.')
        elif axis in ('season','roots','hidden','expression','positions','day_branch'):
            labels={'season':'월지 본기','roots':'본기 뿌리','hidden':'지장간 위치','expression':'천간 위치','positions':'천간·지장간 위치','day_branch':'일지의 본기'}
            value=('해당' if r['season'] else '비해당') if axis=='season' else ', '.join(r['main_roots'] if axis=='roots' else r['stems'] if axis=='expression' else r['roots']) or '없음'
            if axis=='day_branch':
                value=', '.join(x['stem']+' '+x['ten_god'] for x in p.facts['natal.일주.hidden']['value'])
            observations.append(f'{g}의 {labels[axis]}: {value}.')
        elif axis in ('period','calendar'):
            observations.append(period_interpretation(p,'period.annual'))
        elif axis=='roles':
            observations.append('본기 집계: '+', '.join(f'{group} {p.facts["role."+group]["value"]["counted"]}개' for group in GROUPS)+'.')
        elif axis=='contacts':
            hits=[row['value'] for ident,row in p.facts.items() if ident.startswith('contact.')]
            observations.append('원국 지지 관계: '+(' / '.join('·'.join(x['positions'])+' '+{'clash':'충','join':'육합','repeat':'반복'}[x['relation']] for x in hits) if hits else '직접적인 충·육합·반복 없음')+'.')
        elif axis in ('relations','controls'):
            other=p.controller if axis=='controls' else p.source
            observations.append(f'{g}과 함께 비교한 {other}: {MODE_WORD[p.facts["role."+other]["value"]["mode"]]} 배치입니다.')
        else:
            group={'agency':'비겁','resources':'재성','production':'식상','support':'인성'}[axis]
            rr=p.facts['role.'+group]['value']
            observations.append(f'{p.term(group)}의 {group}: 천간 {len(rr["stems"])}곳, 지장간 {len(rr["roots"])}곳. '+
                ('이 역할을 확인할 근거가 있습니다.' if rr['mode']!='absent' else '이 역할은 원국에서 확인되지 않습니다.'))
    return focus+' '.join(dict.fromkeys(observations))

def period_interpretation(p,ident):
    d=p.facts[ident]['value'];g=d['group'];r=p.facts['role.'+g]['value'];t=p.term(g)
    origin='원국에 이미 드러난' if r['stems'] else '원국의 지장간에만 있던' if r['roots'] else '원국에서 확인되지 않던'
    contacts=d['contacts']
    interaction=' · '.join(x['position']+' '+x['branch']+' '+{'clash':'충','join':'합','repeat':'반복'}[x['relation']] for x in contacts)
    text=f'{origin} {g}이 시기의 천간에서 들어옵니다. 따라서 이 구간의 추가 해석 대상은 {t}입니다.'
    delta=(GROUPS.index(g)-GROUPS.index(p.target))%5
    if delta==0:
        text+=f' 원국에서 먼저 고른 {p.target}과 시기의 역할이 같습니다. 새로운 주제를 더하기보다 {p.term(p.target)}의 배치가 어떻게 드러나는지 집중해서 읽습니다.'
    elif delta==4:
        text+=f' 이 {g}은 중심 역할인 {p.target}을 생하는 쪽입니다. {p.term(p.target)} 자체보다 그것을 받칠 {t}의 조건을 추가로 살필 구간으로 분류합니다.'
    elif delta==3:
        text+=f' 이 {g}은 중심 역할인 {p.target}을 극하는 쪽입니다. {t}의 조건과 {p.term(p.target)}의 조건이 함께 충족되는지 비교하는 구간으로 분류합니다.'
    elif delta==1:
        text+=f' 중심 역할인 {p.target}에서 다음 역할 {g}으로 이어지는 관계입니다. {particle(p.term(p.target),("을","를"))} 갖춘 뒤 {t}까지 이어지는 조건을 읽습니다.'
    else:
        text+=f' 중심 역할인 {p.target}이 들어오는 {g}을 제어하는 관계입니다. {particle(p.term(p.target),("과","와"))} {t}의 범위를 구분해 살필 구간으로 분류합니다.'
    if interaction:text+=f' 지지에서는 {interaction}이 함께 성립합니다.'
    else:text+=' 원국 지지와 직접적인 육합·충·같은 지지의 반복은 없습니다.'
    return text

def audit(p):
    return {'version':VERSION,'evidence_version':EVIDENCE_VERSION,'fingerprint':p.packet['fingerprint'],
        'conclusion_key':p.conclusion_key,'selected_rule':p.decision,'evidence_ids':p.evidence_ids,
        'alternatives':p.alternatives,'facts':p.packet['facts'],'boundaries':p.packet['boundaries']}

def section(title,*paragraphs):
    return '<h3>'+escape(title)+'</h3>'+''.join('<p>'+escape(x)+'</p>' for x in paragraphs if x)

def core(p):
    from .rule_consultation import core as compose
    return compose(p)


def mechanism(p):
    a=p.facts['role.'+p.source]['value'];b=p.role
    start=f'{p.source}({p.term(p.source)})은 윗줄 {len(a["stems"])}곳, 아래 글자 속 {len(a["roots"])}곳에 있습니다. '
    if p.decision=='withdrawn':return '계산한 글자는 바뀌지 않았습니다. 이 배치를 실제 경험과 연결한 앞선 해석을 보류합니다.'
    if a['mode']=='absent':
        return start+f'{p.target}을 생하는 앞 단계가 확인되지 않습니다. {p.term(p.target)}의 글자만 보고 준비부터 결과까지 모두 갖춰졌다고 읽지 않는 이유입니다.'
    if b['mode']=='absent':
        return start+f'출발 역할 {p.source}은 있지만 도착 역할 {p.target}은 확인되지 않습니다. 시작할 조건이 있다는 것과 끝까지 연결된 배치라는 것을 구분해 읽었습니다.'
    if not b['counted'] and b['roots']:
        return start+f'{p.target}의 본기 집계는 0개지만 {", ".join(b["roots"])}의 안쪽 글자에는 존재합니다. 따라서 “{p.target}이 전혀 없다”는 해석은 이 명식에 맞지 않습니다. 겉의 집계와 안쪽의 배치를 구분해야 결론이 달라집니다.'
    if bool(a['stems'])!=bool(b['stems']):
        shown=p.source if a['stems'] else p.target
        hidden=p.target if a['stems'] else p.source
        return start+f'둘 중 겉으로 드러난 쪽은 {shown}이고 {hidden}은 윗줄에 없습니다. 두 역할의 양만 더하지 않고, 드러나는 단계가 다르다는 점을 이번 고민의 연결 조건으로 읽었습니다.'
    if a['season']!=b['season']:
        lead=p.source if a['season'] else p.target
        return start+f'두 역할 중 태어난 달의 본기를 차지한 쪽은 {lead}입니다. 단순히 둘 다 있다는 이유로 같은 비중을 주지 않고, 계절의 근거가 있는 {p.term(lead)} 쪽을 함께 반영했습니다.'
    return start+f'두 역할의 윗줄 유무와 월지 여부만으로는 한쪽을 우선할 차이가 없습니다. 그래서 이번 결론은 {p.target} 자체의 뿌리와 원국의 강약을 기준으로 선택했습니다.'


def acknowledgment(p):
    from .rule_consultation import acknowledgment as compose
    return compose(p)


def periods(p):
    from .rule_consultation import periods as compose
    return compose(p)


def scope(p):
    bits=['계산한 사주를 전통 명리 규칙으로 해석한 결과이며 실제 성격·사건·수익을 측정한 결과는 아닙니다.']
    if 'unknown_birth_time' in p.packet['boundaries']:bits.append('출생 시간을 몰라 시주는 계산과 해석에서 제외했습니다.')
    return ' '.join(bits)

def alternatives_html(p):
    body=''
    for row in p.alternatives:
        if row['selected'] or row['rule']=='withdrawn':continue
        values=[]
        for ident in row['evidence_ids']:
            v=p.facts[ident]['value']
            if ident.startswith('role.'):
                group=ident.split('.')[1]
                values.append(f'{group}: 윗줄 {len(v["stems"])}곳 · 아래 글자 속 {len(v["roots"])}곳 · 월지 본기 '+('해당' if v['season'] else '비해당'))
            elif ident=='chart.strength':values.append('강약: '+v['classification'])
            elif ident.startswith('period.'):values.append(v['gz']+' · '+v['ten_god'])
            elif ident=='chart.scope':values.append('확인한 기둥 '+str(v['pillar_count'])+'개')
        reason=(f'이 조건도 성립합니다. 다만 이번에는 {p.operation}의 조건이 먼저 걸려 중심 결론에서는 제외했습니다.' if row['matched'] else
                '아래 배치에서는 이 해석에 필요한 조건이 성립하지 않아 채택하지 않았습니다.')
        body+=section(OPERATIONS[row['rule']],reason,' / '.join(values)+'.')
    return body

def detail(p,kind):
    if kind=='core':return core(p)
    if kind=='period':return periods(p)
    if kind=='character':
        from .rule_consultation import perspective
        return perspective(p)
    if kind=='roles':return ''.join(section(p.term(g)+' · '+g,proof(p,g)) for g in GROUPS)
    if kind=='comparison':return alternatives_html(p)
    if kind=='relations':
        out=''
        for r in p.packet['findings']:
            if r['rule']!='five-role-generation':continue
            a,b=r['subject'];value=r['result']
            present={'both_present':'두 역할 모두 존재','source_only':'출발 역할만 존재','destination_only':'도착 역할만 존재','both_unobserved':'두 역할 모두 미확인'}[value]
            out+=section(p.term(a)+' → '+p.term(b),present,proof(p,a),proof(p,b))
        return out
    return section('이 항목의 사주 근거',proof(p),character(p))
