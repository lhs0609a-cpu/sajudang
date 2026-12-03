"""Complete free consultation: resources, a causal comparison, and a worked case.

The domain vocabulary describes possible situations, never a user's biography.
Placement, season, relative counts and the selected rule determine the argument.
Nothing in this module calls a model or withholds the answer for checkout.
"""
from dataclasses import dataclass
from . import rule_reading as r, rule_consultation as c
from .constants import TEN_GOD_GROUP

# Ten-god distinctions retain information lost by a five-group-only summary.
# They name symbolic interpretive functions, not measured personal traits.
FACETS = {
 '비견':('자기 기준','내가 감당할 몫을 정하는 관점'), '겁재':('공동의 몫','다른 사람과 자원과 결정권을 나누는 관점'),
 '식신':('반복해서 만드는 결과','일정한 과정을 끝까지 이어 보는 관점'), '상관':('표현과 개선','기존 기준에서 바꿀 부분을 찾아 전달하는 관점'),
 '정재':('정해진 대가','약속한 몫을 구체적으로 맞추는 관점'), '편재':('움직이는 자원','여러 기회 사이에 시간과 비용을 배분하는 관점'),
 '정관':('정해진 역할','합의한 기준과 책임을 지키는 관점'), '편관':('대응할 요구','달라지는 조건에 우선순위를 세우는 관점'),
 '정인':('받아들이는 지원','배운 내용과 주어진 도움을 바탕으로 준비하는 관점'), '편인':('골라 쓰는 정보','내 상황에 맞는 방법을 따로 찾아보는 관점'),
}


@dataclass(frozen=True)
class Situation:
    occasion: str
    useful: str
    blind_spot: str
    question: str


# In GROUPS order. These are semantic inputs to the rules below, not ready-made
# personal readings: each is explicitly an example or a question to verify.
SITUATIONS = {
 'money': (
  Situation('공동 비용을 나누는 자리', '내가 정할 몫과 상대가 정할 몫을 구분하는 일', '다른 사람의 지출까지 내 여유 자금처럼 계산하는 것', '각자 얼마까지 부담하기로 동의했는가'),
  Situation('일이나 상품을 제안하는 자리', '상대가 값을 지불할 결과물을 구체적으로 보여 주는 일', '준비 시간과 추가 작업을 가격에서 빼놓는 것', '이번 금액에 포함한 결과와 제외한 작업은 무엇인가'),
  Situation('완료한 일의 대가를 받는 자리', '약속한 보상과 실제로 들어온 금액을 맞추는 일', '매출과 아직 받지 못한 돈을 같은 수입으로 보는 것', '누가 언제 얼마를 지급하며 어떤 비용이 빠지는가'),
  Situation('정기적으로 돈이 빠져나가는 시점', '납부일과 생활비가 겹치는 구간을 미리 나누는 일', '이번 한 번만 넘기면 된다고 반복 부담을 놓치는 것', '다음 수입 전까지 반드시 지급할 금액은 얼마인가'),
  Situation('돈이 드는 제안을 검토하는 자리', '알고 있는 조건과 확인하지 못한 조건을 구분하는 일', '설명이 자세하다는 이유로 비용까지 확인됐다고 여기는 것', '결정을 바꿀 미확인 비용은 무엇인가')),
 'work': (
  Situation('여러 사람이 한 업무를 나누는 자리', '책임과 함께 내게 주어진 결정권을 확인하는 일', '맡은 일은 늘어나는데 순서와 범위는 정하지 못하는 것', '내가 결정할 수 있는 범위는 어디까지인가'),
  Situation('결과물을 제출하고 수정하는 과정', '완료 기준을 먼저 정하고 그 기준에 맞춰 전달하는 일', '약속한 수정과 스스로 더한 개선을 같은 일로 처리하는 것', '어떤 세 가지가 충족되면 이번 작업은 끝나는가'),
  Situation('성과와 보수를 이야기하는 자리', '완료한 성과를 평가에 반영되는 항목으로 옮기는 일', '일을 많이 했다는 사실만으로 보상 조건도 바뀌었다고 여기는 것', '어떤 성과가 언제 어떤 기준으로 보상에 반영되는가'),
  Situation('마감과 책임을 정하는 자리', '담당자와 승인 권한을 함께 확정하는 일', '승인은 다른 사람이 하는데 지연 책임은 혼자 맡는 것', '승인이 늦어지면 마감과 책임은 어떻게 조정되는가'),
  Situation('새로운 일을 배우거나 준비하는 과정', '모르는 부분을 좁혀 필요한 피드백을 받는 일', '이미 할 수 있는 일까지 준비 부족으로 미루는 것', '한 번의 검토를 받으면 바로 진행할 수 있는 부분은 무엇인가')),
 'love': (
  Situation('서로의 시간을 정하는 대화', '함께할 시간과 혼자 지킬 시간을 말하는 일', '거절하면 마음이 없는 것으로 받아들여 각자의 경계를 지우는 것', '서로 편안하게 지킬 수 있는 연락과 만남의 범위는 어디인가'),
  Situation('서운함을 꺼내는 대화', '평가 대신 바라는 행동을 구체적으로 전하는 일', '상대의 마음을 증명받으려 같은 질문을 반복하는 것', '다음에 같은 상황이 오면 어떤 행동을 바라는가'),
  Situation('만남을 위해 일정을 맞추는 과정', '서로 낼 수 있는 시간과 비용을 함께 조정하는 일', '많이 내준 사람이 더 사랑한다는 기준으로 부담을 키우는 것', '둘 다 지속할 수 있는 만남의 방식은 무엇인가'),
  Situation('관계의 다음 단계를 이야기하는 자리', '기대하는 관계와 동의한 약속을 구분하는 일', '앞날을 이야기했다는 이유로 역할까지 합의됐다고 여기는 것', '지금 두 사람이 실제로 동의한 약속은 무엇인가'),
  Situation('상대의 말뜻이 마음에 남는 순간', '들은 말과 내가 덧붙인 해석을 분리하는 일', '불안한 추측을 상대의 확정된 마음으로 받아들이는 것', '상대가 실제로 한 말은 무엇이며 아직 묻지 않은 것은 무엇인가')),
 'people': (
  Situation('부탁을 받아들일지 정하는 자리', '가능한 도움의 범위를 먼저 밝히는 일', '이번 부탁을 받아들인 것을 앞으로의 모든 동의로 만드는 것', '이번에는 어디까지 도울 수 있고 무엇은 어려운가'),
  Situation('불편했던 일을 이야기하는 자리', '한 가지 행동과 바라는 변화를 연결해서 말하는 일', '여러 불만을 한꺼번에 꺼내 문제를 사람 전체로 넓히는 것', '다음에 달라졌으면 하는 행동 한 가지는 무엇인가'),
  Situation('시간이나 비용을 서로 나누는 과정', '드러나지 않은 준비와 뒷정리까지 부담에 포함하는 일', '눈에 보이는 도움만 세고 뒤에서 쓰는 시간을 빼는 것', '준비부터 정리까지 각자가 맡은 몫은 무엇인가'),
  Situation('여러 사람이 함께 맡은 일', '막연한 책임감을 담당자와 마감으로 바꾸는 일', '누군가 하겠지 하는 일이 마지막에 한 사람에게 모이는 것', '이 일의 담당자와 완료로 볼 기준은 무엇인가'),
  Situation('도움이 필요하지만 말하지 못한 순간', '상대가 답할 수 있을 만큼 요청을 작게 만드는 일', '알아주길 기다리면서 요청하지 않은 일을 실망의 근거로 삼는 것', '지금 부탁하고 싶은 도움을 한 문장으로 말하면 무엇인가')),
 'dir': (
  Situation('여러 선택지 사이에서 기준을 정하는 자리', '바꿀 조건과 지킬 조건을 먼저 나누는 일', '주변의 평가가 바뀔 때마다 선택 기준도 함께 바꾸는 것', '다른 조건이 좋아도 포기하고 싶지 않은 기준은 무엇인가'),
  Situation('관심 있는 일을 직접 시험하는 과정', '작은 결과물을 만들어 실제 반응을 확인하는 일', '그 일을 좋아하는 마음과 실제로 하는 경험을 같게 보는 것', '짧게 해본 뒤 적성보다 구체적으로 알 수 있는 사실은 무엇인가'),
  Situation('변화를 준비하며 생활을 유지하는 과정', '준비 기간과 생활에 필요한 비용을 함께 계산하는 일', '시작 비용만 세고 결과가 나오기 전의 생활을 빼놓는 것', '성과가 늦어져도 유지할 수 있는 준비 범위는 어디까지인가'),
  Situation('채용이나 진입 조건을 확인하는 자리', '이름이 주는 이미지와 실제 맡을 책임을 비교하는 일', '합격이나 입사가 그 뒤의 생활까지 맞는다는 뜻으로 받아들이는 것', '들어간 뒤 반복해서 맡을 일은 내가 원하는 일인가'),
  Situation('공부와 탐색을 이어가는 과정', '선택을 바꿀 질문부터 확인하는 일', '새 정보를 모으면서도 처음의 질문은 해결하지 못하는 것', '이 답을 알면 어느 선택을 제외하거나 남길 수 있는가')),
 'health': (
  Situation('하루에 맡은 일정을 조정하는 자리', '내가 바꿀 일정과 도움받아야 바꿀 일정을 나누는 일', '조정 권한이 없는 일정까지 의지로 해결하려는 것', '누구와 나누면 비울 수 있는 시간이 생기는가'),
  Situation('활동을 시작하고 마치는 과정', '시작 전에 활동을 멈출 기준을 정하는 일', '할 수 있는 만큼 한다는 기준으로 쉬는 시간을 계속 미루는 것', '어디까지 한 뒤에는 다음 일정으로 넘길 것인가'),
  Situation('필요한 일과 휴식 시간을 함께 배치하는 과정', '하루에 남길 여유를 먼저 확보하는 일', '빈 시간이 생기면 쉬겠다고 모든 시간을 먼저 채우는 것', '일을 더 넣지 않고 남겨 둘 시간은 어디인가'),
  Situation('쉬는 동안에도 연락과 책임이 이어지는 상황', '당장 처리할 일과 다른 사람에게 넘길 일을 나누는 일', '자리를 비워도 업무 판단은 계속 맡는 것', '쉬는 동안 대신 결정할 사람과 남겨 둘 일은 무엇인가'),
  Situation('쉬려고 했던 시간과 실제 생활을 돌아보는 과정', '휴식을 방해한 조건을 생활 기록에서 찾는 일', '시간을 비웠다는 이유로 충분히 쉬었다고 결론 내리는 것', '어떤 방해가 줄어야 비운 시간을 실제 휴식으로 쓸 수 있는가')),
 'real_estate': (
  Situation('가족이나 공동 부담자와 조건을 정하는 자리', '각자의 기대와 동의한 비용을 분리하는 일', '같이 고른다는 이유로 부담 능력도 같다고 여기는 것', '누가 얼마를 부담하고 어떤 결정에 함께 동의해야 하는가'),
  Situation('공간을 직접 보고 비교하는 과정', '보기 좋은 부분과 실제로 사용할 부분을 나누는 일', '첫인상이 좋아 일상에서 반복될 불편을 빼놓는 것', '평일의 이동과 생활을 이 공간에서 그대로 할 수 있는가'),
  Situation('주거에 필요한 자금을 비교하는 자리', '처음 드는 비용과 계속 드는 비용을 나누는 일', '초기 가격만 맞으면 유지도 가능하다고 판단하는 것', '입주 뒤에도 반복해서 감당할 총비용은 얼마인가'),
  Situation('설명과 문서를 대조하는 과정', '설명받은 조건이 문서의 어느 항목인지 찾는 일', '친절한 설명이나 익숙한 관계를 문서 확인의 대체로 삼는 것', '중요한 권리와 의무는 어느 문서에서 확인할 수 있는가'),
  Situation('살 집의 조건을 비교하는 자리', '이미지보다 반복되는 생활 조건을 먼저 확인하는 일', '가끔 누릴 장점 때문에 매일 겪을 불편을 감수하는 것', '매일 필요한 이동과 생활 조건은 실제로 맞는가')),
}


def situation(p, group):
    concern=p.packet['concern']
    if concern=='money' and c.choice(p,'choice')=='estate':
        return SITUATIONS['real_estate'][r.GROUPS.index(group)]
    if concern=='money' and c.choice(p,'choice3')=='keep' and c.choice(p,'choice')!='invest':
        return (
            Situation('함께 쓴 돈을 나누는 자리','내 생활비와 다른 사람에게 쓸 한도를 나누는 일','한 번 대신 낸 돈을 계속 내 몫으로 두는 것','서로 부담하기로 한 금액은 얼마인가'),
            Situation('반복 결제를 확인하는 자리','실제로 쓰는 서비스와 남아 있는 결제를 비교하는 일','작은 결제라는 이유로 합계를 보지 않는 것','사용하지 않는데 계속 나가는 돈은 무엇인가'),
            Situation('수입은 있었는데 남은 돈이 적은 달','같은 기간의 입금과 지출을 맞추는 일','잔액만 보고 수입과 결제 시점의 차이를 혼동하는 것','비정기 비용까지 낸 뒤 남는 금액은 얼마인가'),
            Situation('고정 지출과 납부일을 맞추는 자리','반드시 내야 하는 돈을 먼저 구분하는 일','저축할 돈에 이미 정한 납부금까지 포함하는 것','다음 수입 전 반드시 낼 금액은 얼마인가'),
            Situation('기억과 지출 내역을 비교하는 자리','예상과 실제 지출의 차이를 찾는 일','기억에 남지 않은 작은 지출을 빠뜨리는 것','내역에서 새로 발견한 반복 지출은 무엇인가')
        )[r.GROUPS.index(group)]
    value=SITUATIONS[concern][r.GROUPS.index(group)]
    if concern=='money' and group=='식상' and c.choice(p,'choice')=='pay':
        return Situation('맡은 업무의 성과를 설명하는 자리', '완료한 결과와 기여한 범위를 구체적으로 보여 주는 일',
            '업무량이 늘어난 사실과 평가에 반영되는 성과를 같은 것으로 보는 것', '추가로 맡은 일 중 어떤 결과가 평가 항목에 해당하는가')
    if concern=='money' and group=='재성':
        source=c.choice(p,'choice');goal=c.choice(p,'choice3')
        if goal=='keep' and source not in ('invest','estate'):
            return Situation('수입은 있었는데 남은 돈이 적은 달', '들어온 돈에서 같은 기간에 나간 비용을 맞추는 일',
                '잔액 하나만 보고 수입 부족과 지출 시점의 차이를 혼동하는 것', '반복 지출 뒤에도 실제로 남는 금액은 얼마인가')
        if source=='pay':
            return Situation('급여와 평가를 이야기하는 자리', '맡은 성과를 보상 기준에 맞춰 설명하는 일',
                '추가 업무를 받으면 급여도 저절로 달라질 것이라 기대하는 것', '늘어난 역할은 언제 어떤 평가 항목에 반영되는가')
        if source=='biz':
            return Situation('견적을 내고 대금을 정산하는 자리', '제공 범위와 비용과 지급일을 함께 정하는 일',
                '주문이 늘어난 것을 비용을 뺀 수입 증가로 받아들이는 것', '추가 요청까지 마친 뒤 실제로 남는 금액은 얼마인가')
        if source=='invest':
            return Situation('자금의 입출금과 평가액을 돌아보는 자리', '확정된 손익과 아직 변하는 평가액을 분리하는 일',
                '아직 확정하지 않은 평가이익을 쓸 수 있는 돈으로 보는 것', '투입 자금과 비용과 확정된 손익은 각각 얼마인가')
    if concern=='work' and c.choice(p,'choice')=='exam':
        value=(
            Situation('여러 과목에 시간을 나누는 과정','하루에 집중할 범위를 정하는 일','불안할 때마다 과목과 교재를 더하는 것','오늘 정한 범위를 끝낼 시간은 확보했는가'),
            Situation('배운 내용을 답안으로 쓰는 과정','아는 내용을 정해진 시간 안에 설명하는 일','읽으면 아는 것을 혼자서도 풀 수 있다고 여기는 것','자료 없이 직접 풀었을 때 어디에서 막히는가'),
            Situation('응시까지 드는 비용을 정하는 과정','접수와 교재와 준비 기간의 비용을 함께 보는 일','수강료만 보고 준비 전체의 부담을 빼는 것','응시일까지 유지할 총비용은 얼마인가'),
            Situation('실제 시험 안내를 확인하는 과정','평가 기준에 맞춰 연습의 범위를 정하는 일','공부한 양과 실제로 평가받는 항목을 혼동하는 것','접수 조건과 평가 항목 중 놓친 것은 없는가'),
            Situation('틀린 문제를 다시 확인하는 과정','틀린 이유를 찾고 같은 유형을 다시 풀어 보는 일','이해했다는 느낌만으로 복습을 끝내는 것','며칠 뒤 자료 없이 다시 풀어도 설명할 수 있는가')
        )[r.GROUPS.index(group)]
    return value


def placement(p, group):
    v=p.facts['role.'+group]['value'];term=p.term(group)
    stems='·'.join(v['stems']);roots='·'.join(v['roots'])
    if v['mode']=='absent':return f'{term}의 글자는 태어난 사주에서 확인되지 않습니다.'
    if v['mode']=='hidden_only':return f'{term}의 글자는 {roots} 안쪽에 있고 윗줄에는 없습니다.'
    if v['mode']=='expressed_only':return f'{term}의 글자는 {stems} 윗줄에 있지만 안쪽의 받침은 없습니다.'
    return f'{term}의 글자는 {stems} 윗줄에 드러나고 {roots} 안쪽에도 있습니다.'


def facet_rows(p, group):
    rows={god:dict(stems=[],roots=[]) for god in FACETS if TEN_GOD_GROUP[god]==group}
    for ident,fact in p.facts.items():
        if ident.endswith('.stem_role'):
            god=fact['value']['ten_god']
            if god in rows:rows[god]['stems'].append(ident.split('.')[1])
        elif ident.startswith('natal.') and ident.endswith('.hidden'):
            for hidden in fact['value']:
                god=hidden['ten_god']
                if god in rows:rows[god]['roots'].append(ident.split('.')[1])
    return rows


def facets(p, group):
    rows=facet_rows(p,group);present=[god for god,v in rows.items() if v['stems'] or v['roots']]
    if not present:return ''
    body=''
    for god in present:
        v=rows[god];label,meaning=FACETS[god]
        places=[]
        if v['stems']:places.append('·'.join(v['stems'])+' 윗줄')
        if v['roots']:places.append('·'.join(v['roots'])+' 안쪽')
        finding=f'{god}는 {"과 ".join(places)}에 있습니다. 여기서는 {r.particle(label,("을","를"))} 살피는 말로 씁니다.'
        use=f'같은 {p.term(group)} 안에서도 {meaning}입니다.'
        body+=r.section(god+' · '+label,finding,use)
    if len(present)==2:
        left,right=present
        exposed=[god for god in present if rows[god]['stems']]
        if len(exposed)==1:
            g=exposed[0];hidden=next(god for god in present if god!=g)
            message=f'두 갈래가 모두 있지만 {g}만 밖으로 드러납니다. {r.particle(FACETS[g][0],("과","와"))} {r.particle(FACETS[hidden][0],("을","를"))} 같은 정도로 준비된 조건이라고 보지 않습니다.'
        else:
            message=f'{left}와 {right}가 함께 있습니다. 한 가지 성향으로 묶기보다 {r.particle(FACETS[left][0],("과","와"))} {r.particle(FACETS[right][0],("을","를"))} 구분해서 활용할 배치로 읽습니다.'
    else:
        missing=next(god for god in rows if god not in present)
        message=f'이번 계산에서는 {present[0]} 쪽을 설명할 근거가 확인됩니다. {missing}의 글자가 없다는 이유로 그 방식의 일을 못 한다는 결론을 내리지는 않습니다.'
    return body+r.section('이 구분이 이번 고민에서 중요한 이유',message)


def resource(p):
    observed=[g for g in r.GROUPS if p.facts['role.'+g]['value']['mode']!='absent']
    # Counts do not establish ability. Season/root distinctions select which
    # observed resource to examine first, and experience remains conditional.
    group=max(observed,key=lambda g:(p.facts['role.'+g]['value']['season'],
        len(p.facts['role.'+g]['value']['main_roots']),p.facts['role.'+g]['value']['counted'],
        g==p.lens_group))
    v=p.facts['role.'+group]['value'];s=situation(p,group)
    finding=placement(p,group)
    finding+=(' 특히 태어난 달의 중심에 있어 이번 고민에서 활용할 역할로 먼저 짚습니다.' if v['season'] else
              ' 보이는 글자뿐 아니라 안쪽의 받침도 비교해 활용할 역할을 골랐습니다.')
    application=f'이 역할을 생활에 쓰는 예는 {s.useful}입니다. {s.occasion}에서 이미 그렇게 해 본 경험이 있다면, 그 방식을 다시 쓸 출발점으로 삼을 수 있습니다.'
    if group==p.target:
        link=f'활용할 역할과 이번 고민의 중심이 같습니다. 새 능력을 계속 더하기보다 {r.particle(c.frame(p).finish,("을","를"))} 실제 조건으로 옮기는 데 초점을 둡니다.'
    else:
        link=f'이 역할이 맡는 일과 이번에 원하는 결과는 구분됩니다. {r.particle(c.frame(p,group).finish,("을","를"))} 잘 챙겨도, {r.particle(c.frame(p).finish,("이","가"))} 저절로 정해지는 것은 아닙니다.'
    return dict(kind='resource',title='이미 있는 힘을 어디에 쓸 수 있는가',paragraphs=[finding,application,link],
                evidence_ids=['role.'+group,'role.'+p.target],status='traditional_interpretation')


def connection(p):
    a,b=p.source,p.target;ar=p.facts['role.'+a]['value'];br=p.role
    af,bf=c.frame(p,a),c.frame(p,b)
    ss,ts=situation(p,a),situation(p,b)
    observed=f'출발에 해당하는 {r.particle(p.term(a),("과","와"))} 결과에 해당하는 {r.particle(p.term(b),("을","를"))} 나란히 읽었습니다.'
    if ar['mode']=='absent':
        interpretation=f'원하는 결과를 준비하는 앞 단계는 사주만으로 확인하기 어렵습니다. 따라서 {r.particle(bf.finish,("을","를"))} 재촉하기 전에 {r.particle(af.finish,("을","를"))} 마련할 실제 여건부터 봅니다.'
    elif br['mode']=='absent':
        interpretation=f'앞 단계의 글자는 있지만 결과 단계의 글자는 없습니다. {r.particle(af.finish,("을","를"))} 갖춘 것과 {r.particle(bf.finish,("을","를"))} 확보한 것을 같은 일로 보지 않는 이유입니다.'
    elif ar['stems'] and not br['stems']:
        interpretation=f'출발 단계는 밖에 드러나는데 결과 단계는 안쪽에 머뭅니다. {r.particle(af.finish,("을","를"))} 더 늘리는 일보다, {r.particle(bf.finish,("을","를"))} 밖에서도 확인할 수 있게 만드는 일이 먼저입니다.'
    elif br['stems'] and not ar['stems']:
        interpretation=f'결과의 조건은 드러나지만 앞 단계는 안쪽에 있습니다. {r.particle(bf.finish,("을","를"))} 약속할 때, {r.particle(af.finish,("을","를"))} 실제로 준비할 시간까지 함께 봐야 합니다.'
    else:
        interpretation=f'두 단계의 글자는 모두 있습니다. 이번에는 {r.particle(af.finish,("과","와"))} {r.particle(bf.finish,("을","를"))} 이어 주는 구체적인 약속을 확인하는 쪽으로 읽습니다.'
    example=f'생활에서 구분할 두 일은 “{ss.useful}”과 “{ts.useful}”입니다.'
    takeaway=f'앞의 일을 마쳤다면 다음 질문은 이것입니다. “{ts.question}?” 이 답까지 있어야 준비한 일이 원하는 결과로 이어졌는지 판단할 수 있습니다.'
    return dict(kind='connection',title='노력이 결과로 이어지는 사이에 있는 것',paragraphs=[observed,interpretation,example,takeaway],
                evidence_ids=['role.'+a,'role.'+b],status='traditional_interpretation')


def worked_case(p):
    f=c.frame(p);s=situation(p,p.target);other=situation(p,p.controller)
    if p.decision in ('visible_unrooted','support_shortfall'):
        mechanism=f'{r.particle(f.finish,("을","를"))} 늘릴수록 {r.particle(f.support,("이","가"))} 더 필요해집니다. 그 여건이 그대로라면, 새 기회도 {r.particle(f.cost,("으로","로"))} 바뀔 수 있습니다.'
        first=f'그래서 먼저 정할 것은 양이 아니라 지속할 조건입니다. {r.particle(f.support,("을","를"))} 누가 언제 마련할 수 있는지 확인한 뒤 범위를 정합니다.'
        proof=f'바뀌었는지 볼 기준도 분명합니다. 같은 {r.particle(f.finish,("을","를"))} 지킬 때, 새로 떠안는 부담이 줄었는지 비교합니다.'
    elif p.decision=='constrained':
        mechanism=f'이번에는 {p.term(p.controller)} 쪽의 제한이 먼저 잡혔습니다. {s.useful}만 반복하면, 그 일을 막는 다른 약속은 그대로 남을 수 있습니다.'
        first=f'이 경우에는 {r.particle(c.frame(p,p.controller).finish,("과","와"))} 이번 목표가 함께 성립하는지 먼저 맞춥니다. “{other.question}?”가 조정할 조건을 찾는 질문입니다.'
        proof='나아졌다는 기준은 더 참게 됐는지가 아닙니다. 서로 부딪히던 두 약속을 실제로 함께 지킬 수 있게 됐는지를 봅니다.'
    elif p.decision=='supported':
        mechanism=f'이번에는 드러난 조건과 안쪽의 받침이 함께 있습니다. {s.useful}에 필요한 조건을 실제로도 갖췄다면, 준비만 더 하기보다 작은 한 건에 적용할 단계로 읽습니다.'
        first=f'적용할 때 놓치기 쉬운 부분은 {s.blind_spot}입니다. “{s.question}?”에 답할 수 있는 범위부터 정하면 됩니다.'
        proof=f'잘됐다는 기준은 시작했다는 사실이 아닙니다. 처음 정한 {r.particle(f.finish,("이","가"))} 결과에서도 지켜졌는지를 봅니다.'
    elif p.decision=='hidden_unexpressed':
        mechanism=f'이번에는 안쪽에 있는 조건을 밖으로 꺼내는 단계가 먼저입니다. {s.useful}의 필요성을 혼자 알고 있어도, 실제 약속에는 빠져 있을 수 있습니다.'
        first=f'빈칸을 채우는 질문은 “{s.question}?”입니다. {r.particle(f.document,("을","를"))} 함께 보는 사람이 같은 답을 할 수 있을 만큼 구체적으로 정합니다.'
        proof='변화의 기준은 마음을 알아줬다는 느낌보다 분명해야 합니다. 이전에는 혼자 생각하던 조건을 서로 같은 말로 확인할 수 있게 됐는지 봅니다.'
    else:
        mechanism=f'사주에서 결과의 근거가 비어 있다고 실제 가능성까지 없는 것은 아닙니다. {s.occasion}의 실제 조건으로 판단을 보완해야 합니다.'
        first=f'이때 빠뜨리기 쉬운 비교는 {s.blind_spot}입니다. “{s.question}?”에 답할 자료가 있으면 그 답을 먼저 사용합니다.'
        proof=f'실제 조건이 갖춰졌다면 사주에 없는 글자를 기다릴 이유는 없습니다. {r.particle(f.finish,("이","가"))} 확인됐다는 사실 자체를 판단에 반영합니다.'
    return dict(kind='worked_case',title='한 장면으로 끝까지 풀어 보면',paragraphs=[
        f'다음은 {s.occasion}에 적용해 보는 예입니다. 실제로 겪었다고 단정한 이야기가 아니라, 이번 해석이 맞는지 비교할 장면입니다.',
        mechanism,first,proof],evidence_ids=list(dict.fromkeys(p.evidence_ids+['role.'+p.controller])),status='conditional_example')


def sections(p):
    # Rest, no-contact and a withdrawn interpretation override examples and
    # exercises. Richness must never mean adding tasks against a user's boundary.
    if r.boundary_action(p) or p.decision=='withdrawn':return []
    return [resource(p),connection(p),worked_case(p)]


def render(p):
    rows=sections(p)
    return '<div class="free-reading-analysis" data-free-analysis="complete">'+''.join(
        r.section(row['title'],*row['paragraphs']) for row in rows)+'</div>' if rows else ''
