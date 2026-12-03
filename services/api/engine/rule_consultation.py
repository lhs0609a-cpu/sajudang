"""Compose a consultation argument from a calculated Plan.

Frames contain everyday objects, not finished readings. Operators are selected
by chart predicates; disclosures select the setting but cannot prove a cause.
Each node keeps its evidence and epistemic status for independent QA.
"""
from dataclasses import dataclass, replace
from html import escape
from . import rule_reading as r

VERSION = 'consultation-argument-v6-personal'


@dataclass(frozen=True)
class Frame:
    document: str
    start: str
    finish: str
    support: str
    cost: str


# Five objects per concern follow the five calculated roles, in r.GROUPS order.
# Nothing here asserts a personality, past event, future outcome or advice.
FRAMES = {
 'money': (
  Frame('공동 지출 내역','함께 쓸 금액','각자 결정할 한도','함께 확인할 사람','내 몫을 넘는 부담'),
  Frame('작업 목록','들일 시간','전달할 결과물','작업을 마칠 시간','값에 포함되지 않은 추가 작업'),
  Frame('수입 내역','제공한 일','받을 금액과 지급일','반복해서 수입을 만들 여건','일한 뒤에도 남는 정산 문제'),
  Frame('고정 지출 내역','지출 항목','금액과 납부일','지출을 확인할 자료','다른 생활비를 밀어내는 지출'),
  Frame('비용 비교표','알고 있는 조건','아직 확인하지 못한 비용','믿을 만한 원자료','확인 없이 떠안는 비용')),
 'work': (
  Frame('업무 분담표','맡은 일','내가 정할 수 있는 범위','함께 조정할 담당자','책임만 남는 업무'),
  Frame('작업 요청서','요청받은 작업','전달할 결과와 완료 기준','검토받을 시간','마감 뒤에도 이어지는 수정'),
  Frame('평가 자료','완료한 성과','보상에 반영할 기준','평가를 확인할 담당자','성과와 보상이 따로 움직이는 문제'),
  Frame('업무 분담표','맡은 책임','결정 권한과 마감','분담할 사람과 시간','권한 밖의 일까지 떠안는 부담'),
  Frame('준비 목록','현재 할 수 있는 일','더 배워야 할 항목','배움과 회복에 쓸 시간','준비에 밀리는 실행')),
 'love': (
  Frame('서로 나눈 대화','함께 정한 약속','각자 지킬 시간과 경계','서로 동의할 여유','한쪽만 맞추는 부담'),
  Frame('최근 대화','서운했던 행동','다음에 바라는 구체적인 행동','서로 이야기할 시간','같은 말로 반복되는 다툼'),
  Frame('함께 쓸 일정','바라는 만남','서로 낼 시간과 비용','둘 다 가능한 일정','한쪽으로 기우는 관계의 부담'),
  Frame('함께 정한 약속','바라는 관계','서로 동의한 역할','약속을 지킬 시간','합의 없이 커지는 기대'),
  Frame('최근 대화','상대가 실제로 한 말','내가 추측해 덧붙인 뜻','뜻을 확인할 기회','추측 때문에 커지는 오해')),
 'people': (
  Frame('받은 부탁','요청받은 일','받아들일 범위','거절과 조정을 말할 시간','내 일정까지 무너뜨리는 부탁'),
  Frame('최근 대화','문제가 된 행동','상대에게 바라는 변화','서로 말할 기회','사람 전체를 탓하는 다툼'),
  Frame('서로 도운 내역','내가 내준 시간','각자 부담할 시간과 비용','부담을 나눌 여건','한쪽에 쌓이는 뒷정리'),
  Frame('함께 맡은 일','합의한 역할','각자 맡을 일과 마감','분담을 확인할 사람','누구 몫인지 모르는 일'),
  Frame('도움을 나눈 대화','받고 싶은 도움','실제로 요청한 내용','도움을 청할 상대','말하지 않은 기대의 누적')),
 'dir': (
  Frame('선택지 비교표','바꾸고 싶은 것','남겨 두고 싶은 조건','선택을 검토할 시간','남의 기준에 밀리는 내 우선순위'),
  Frame('작은 시험 작업','해보고 싶은 일','직접 만들어 볼 결과','작게 시도할 시간','확인 없이 커지는 계획'),
  Frame('생활비 비교표','현재 필요한 생활비','변경 뒤 감당할 비용','결정 전에 확인할 자료','계획 밖에서 생기는 생활 부담'),
  Frame('모집 안내문','요구하는 자격','실제로 맡을 일과 책임','조건을 확인할 담당자','기대와 다른 실제 업무'),
  Frame('준비 목록','이미 아는 내용','선택을 가를 미확인 정보','직접 확인할 자료','새 정보 없이 길어지는 준비')),
 'health': (
  Frame('하루 일정','내가 조정할 일정','도움을 받아야 바꿀 일정','일정을 나눌 사람','혼자 떠안은 일정'),
  Frame('활동 기록','시작한 활동','활동을 마칠 기준','중간에 멈출 여유','쉬는 시간을 밀어내는 활동'),
  Frame('생활 일정','필요한 일','비워 둘 시간','생활을 나눌 여건','쉴 틈 없이 채운 일정'),
  Frame('하루 일정','끝내야 할 일','쉬는 동안 남길 일','대신 맡길 사람','휴식 중에도 이어지는 의무'),
  Frame('생활 기록','쉬려고 정한 시간','실제로 쉴 수 있던 시간','방해받지 않을 여건','휴식 시간을 잠식하는 일정')),
 'real_estate': (
  Frame('공동 결정 메모','각자 바라는 조건','동의한 비용과 결정 범위','함께 검토할 사람','합의되지 않은 공동 부담'),
  Frame('공간 비교표','필요한 공간','실제로 사용할 조건','현장을 확인할 시간','사용하지 못하는 공간의 비용'),
  Frame('주거 비용표','처음 들어갈 돈','보유하는 동안 필요한 비용','비용을 확인할 원자료','처음 가격에 가려진 보유 부담'),
  Frame('확인할 문서 목록','설명받은 조건','문서로 확인할 권리와 의무','자격 있는 전문가의 검토','설명과 문서가 다른 문제'),
  Frame('거주 조건표','원하는 집의 조건','일상에서 필요한 거주 조건','현장에서 확인할 시간','집을 고른 뒤에 드러나는 불편')),
}

# User-reported constraints select comparison objects, never a natal diagnosis.
CONSTRAINTS = {
 'money':('choice2',{'people':'다른 사람에게 쓰는 몫과 내 생활에 남기는 몫',
   'spread':'각 일의 비용과 모든 일을 합한 총비용','stay':'큰 지출 한 건과 작은 반복 지출의 합계',
   'dunno':'기억에 남는 지출과 실제 내역에 찍힌 지출'}),
 'work':('choice3',{'boss':'내가 바꿀 수 있는 조건과 조직이 결정하는 조건',
   'people':'작업 조건과 관계에서 생기는 요청','skill':'현재 맡을 수 있는 일과 추가 학습이 필요한 일',
   'money':'보수 조건과 실행에 먼저 드는 비용','energy':'맡기로 한 양과 지금 감당할 수 있는 양'}),
 'love':('choice2',{'talk':'실제로 말한 요청과 상대가 알아주리라 기대한 내용',
   'trust':'확인한 행동과 추측한 뜻','distance':'바라는 연락과 서로 가능한 시간',
   'family_money':'두 사람의 동의와 주변의 요구','intimacy':'내가 바라는 표현과 서로 동의한 표현',
   'repeat':'다시 만난 사실과 달라진 약속'}),
 'people':('choice2',{'boundary':'받아들인 부탁과 동의하지 않은 요구','trust':'확인된 행동과 아직 모르는 사정',
   'conflict':'문제가 된 행동과 사람 전체에 대한 평가','oneway':'서로 낸 노력과 한쪽이 떠안은 일',
   'lonely':'원하는 관계의 모습과 실제 만날 기회'}),
 'dir':('choice3',{'money':'바꾸는 데 드는 비용과 현재 유지에 드는 비용',
   'people':'주변의 반대 이유와 내가 확인한 조건','fear':'두려운 예상과 직접 확인한 결과',
   'info':'더 알아보고 싶은 정보와 결정을 바꿀 정보','energy':'하고 싶은 범위와 지금 가능한 범위'}),
 'health':('choice3',{'sleep':'정해 둔 취침 시간과 실제 쉬는 시간','work':'맡은 일정과 중간에 비울 시간',
   'daily':'생활에서 꼭 할 일과 도움받을 일','emotion':'불편했던 상황과 그때의 생활 여건',
   'care':'생활 기록으로 확인할 내용과 진료에서 확인할 내용'}),
 'real_estate':('choice2',{'price':'처음 필요한 금액과 계속 필요한 비용','timing':'시장에 대한 예상과 확인한 거래 조건',
   'family':'각자의 기대와 함께 동의한 범위','contract':'구두 설명과 확인할 문서',
   'region':'지역의 이미지와 실제 거주 조건','tax':'예상 비용과 확인된 부담 항목'}),
}


def choice(p, slot):
    return p.facts.get('input.'+slot,{}).get('value',{}).get('option_id')


def frame(p, group=None):
    group=group or p.target
    concern=p.packet['concern']
    if concern=='money' and choice(p,'choice')=='estate':concern='real_estate'
    f=FRAMES[concern][r.GROUPS.index(group)]
    from .salary_context import applies as salary
    if salary(p):
        return (
            Frame('업무 분장과 결정권','맡은 업무','내가 조정할 업무 범위','결정권자의 확인','책임만 있고 조정할 수 없는 업무'),
            Frame('성과 기록과 평가 항목','완료한 작업','평가에 남길 결과','검토받을 시간','평가에 드러나지 않는 추가 기여'),
            Frame('급여 내역과 평가 기준','맡은 업무와 성과','급여에 반영되는 기준','평가자와 확인할 시간','성과가 보상에 반영되지 않는 문제'),
            Frame('업무 분장과 평가 일정','추가로 맡은 책임','담당 범위와 평가 시점','일정을 조정할 권한','기존 평가 목표를 밀어내는 새 책임'),
            Frame('피드백과 학습 기록','준비한 내용','현재 역할에 필요한 보완','실제 피드백을 받을 기회','평가와 연결되지 않는 추가 준비'),
        )[r.GROUPS.index(group)]
    if concern=='money' and choice(p,'choice3')=='keep' and choice(p,'choice')!='invest':
        saving=(
            Frame('함께 쓴 돈의 내역','내가 부담하기로 한 돈','다른 사람에게 쓸 한도','분담을 확인할 대화','내 생활비까지 대신 내는 부담'),
            Frame('반복 결제 내역','습관처럼 쓰는 돈','줄여도 생활에 지장이 없는 지출','사용 내역을 확인할 시간','쓰지 않는 서비스에 계속 나가는 돈'),
            Frame('같은 달의 입출금 내역','실제로 들어온 돈','지출 뒤 남길 금액','매달 확인할 자료','수입이 늘어도 남지 않는 돈'),
            Frame('고정 지출표','이미 약속한 납부금','반드시 내야 할 돈과 납부일','납부 일정을 확인할 자료','이미 정한 저축을 밀어내는 납부금'),
            Frame('지난달 지출 기록','기억에 남은 소비','실제 내역에서 확인한 지출','입출금을 맞춰 볼 시간','작다고 넘겨 빠뜨린 반복 지출'))
        return saving[r.GROUPS.index(group)]
    if concern=='money' and group=='재성':
        if choice(p,'choice3')=='keep' and choice(p,'choice')!='invest':
            f=Frame('같은 달의 입출금 내역','실제로 들어온 돈','지출 뒤 남길 금액','매달 확인할 자료','수입이 늘어도 남지 않는 돈')
        elif choice(p,'choice') in ('pay','biz','none','estate','invest'):
            docs={'pay':'급여 내역과 평가 기준','biz':'견적과 정산 내역','none':'일자리·의뢰의 보수 조건',
                  'estate':'주거 관련 수입·비용 내역','invest':'자금의 입출금 내역'}
            f=replace(f,document=docs[choice(p,'choice')])
            if choice(p,'choice')=='pay':f=replace(f,start='맡은 업무와 성과',finish='급여에 반영되는 기준',cost='성과가 보상에 반영되지 않는 문제')
            if choice(p,'choice')=='invest':f=replace(f,start='투입한 자금',finish='확정된 손익과 비용',cost='확정하지 않은 수익을 수입처럼 여기는 문제')
    if concern=='work' and choice(p,'choice')=='exam':
        exam=(
            Frame('학습 계획표','공부할 과목','하루에 집중할 범위','방해받지 않을 시간','과목을 늘리느라 놓치는 복습'),
            Frame('모의 답안','익힌 내용','직접 풀어서 설명할 답','풀이를 점검할 시간','아는 내용과 쓰는 답의 차이'),
            Frame('응시 준비 비용표','수강료와 교재비','응시까지 필요한 총비용','확인할 비용 자료','계획에서 빠진 준비 비용'),
            Frame('시험 안내문','응시 자격','평가 기준과 접수 마감','안내를 확인할 시간','준비와 실제 평가의 차이'),
            Frame('오답 기록','틀린 문제','다음에 다시 풀 항목','복습과 점검 시간','복습 전에 더하는 새 내용'))
        f=exam[r.GROUPS.index(group)]
    if concern=='health':
        doc={'sleep':'잠들기 전후의 일정','belly':'식사 전후의 생활 기록','power':'활동과 휴식 기록','mind':'일을 마친 뒤의 일정'}
        f=replace(f,document=doc.get(choice(p,'choice'),f.document))
    return f


def focus(p):
    """Decision operator applied to the concrete object, never to a biography."""
    f=frame(p)
    return {
      'supply_without_target':f.start+'에서 '+f.finish+'까지의 연결',
      'unobserved':f.finish+'에 관한 실제 기록',
      'period_only':f.finish+'의 실제 변화 여부',
      'visible_unrooted':f.support,
      'hidden_unexpressed':f.finish+'의 명확한 표현',
      'support_shortfall':f.support+'의 확보',
      'constrained':f.finish+'에 붙은 제한',
      'supported':f.finish+'의 실제 활용',
      'withdrawn':'앞선 해석의 보류',
    }[p.decision]


def headline(p):
    if p.decision=='withdrawn':return '앞서 맞지 않는다고 답한 해석은 보류합니다.'
    f=frame(p)
    if p.decision=='hidden_unexpressed':return f'이번 {r.NAMES[p.packet["concern"]]} 고민은 {r.particle(f.finish,("을","를"))} 분명히 정하는 것부터 읽습니다.'
    if p.decision in ('visible_unrooted','support_shortfall'):
        return f'{r.particle(f.finish,("을","를"))} 늘리기 전에, {r.particle(f.support,("을","를"))} 먼저 확보하는 쪽으로 읽습니다.'
    if p.decision=='supply_without_target':return f'{f.start} 다음에 {r.particle(f.finish,("이","가"))} 어떻게 이어지는지부터 봅니다.'
    if p.decision=='constrained':return f'{r.particle(f.finish,("을","를"))} 가로막는 조건부터 조정하는 쪽으로 읽습니다.'
    if p.decision in ('unobserved','period_only'):return f'이번 판단의 출발점은 {f.document}입니다. 사주에서 빠진 근거는 실제 기록으로 확인해야 합니다.'
    return f'{r.particle(f.finish,("을","를"))} 갖출 조건이 사주에 함께 보입니다. 이번에는 그 조건을 실제로 쓰는 방법에 초점을 둡니다.'


def relation(p):
    """A second fact changes the explanation, rather than decorating it."""
    a=p.facts['role.'+p.source]['value'];b=p.role
    source=p.term(p.source);target=p.term(p.target)
    if p.decision=='withdrawn':return '새로운 설명은 실제로 맞지 않았던 조건을 확인한 뒤에 세워야 합니다. 앞선 설명을 다른 말로 반복하지 않습니다.'
    if a['mode']=='absent':
        return f'{r.particle(target,("을","를"))} 앞에서 받치는 {r.particle(source,("은","는"))} 보이지 않습니다. 따라서 결과를 맡을 조건과 그 결과를 준비할 여건을 따로 확인합니다.'
    if b['mode']=='absent':
        return f'{r.particle(source,("을","를"))} 나타내는 글자는 있습니다. 하지만 다음 단계인 {target}의 글자는 없습니다. 시작한 일이 원하는 결과까지 연결되는지 살피는 이유입니다.'
    if bool(a['stems'])!=bool(b['stems']):
        shown=source if a['stems'] else target
        hidden=target if a['stems'] else source
        return f'{r.particle(shown,("은","는"))} 사주의 윗줄에 드러납니다. {r.particle(hidden,("은","는"))} 안쪽 글자에만 있습니다. 두 단계를 똑같이 준비된 것으로 보지 않고, 드러나지 않은 단계를 말과 기록으로 확인하는 데 무게를 둡니다.'
    if a['season']!=b['season']:
        lead=source if a['season'] else target
        return f'두 역할은 모두 있지만 태어난 달의 중심 글자는 {r.particle(lead,("을","를"))} 나타냅니다. 이 조건이 설명의 중심을 잡습니다. {r.particle(frame(p).start,("과","와"))} {r.particle(frame(p).finish,("을","를"))} 같은 단계로 취급하지 않습니다.'
    support=p.facts['chart.strength']['value']
    if support['classification']=='신약':
        return f'{r.particle(source,("과","와"))} {target}의 글자는 모두 있습니다. 다만 자신을 받치는 배치는 약한 쪽으로 계산됐습니다. 두 역할을 갖췄다는 이유만으로 한꺼번에 늘리라고 읽지 않습니다.'
    return f'{r.particle(source,("과","와"))} {target}의 글자는 모두 있습니다. 이제 차이를 만드는 것은 {r.particle(frame(p).finish,("을","를"))} 이어 갈 받침입니다. 중심 역할의 안쪽 글자가 {len(b["roots"])}곳인지까지 확인해 우선순위를 정했습니다.'


def reason(p):
    f=frame(p);role=p.role
    places='·'.join(role['roots']);stems='·'.join(role['stems'])
    if p.decision=='withdrawn':return '계산한 글자와 그 글자를 생활에 적용한 설명은 다릅니다. 앞선 설명이 맞지 않았다면 경험을 설명에 맞춰 바꿀 필요가 없습니다.'
    if p.decision=='hidden_unexpressed':
        return f'{p.term(p.target)}에 해당하는 글자는 {places}의 안쪽에 있습니다. 윗줄에는 드러나지 않습니다. 이 차이를 바탕으로, 알고 있거나 바라는 조건을 밖에서도 확인할 수 있게 만드는 일을 먼저 짚었습니다.'
    if p.decision=='visible_unrooted':
        return f'{p.term(p.target)}의 글자는 {stems}의 윗줄에 있습니다. 하지만 안쪽에서 같은 역할을 받치는 글자는 없습니다. 시작할 조건과 지속할 조건을 구분해 읽은 이유입니다.'
    if p.decision=='support_shortfall':
        support=sum(p.facts['role.'+g]['value']['counted'] for g in ('비겁','인성'))
        load=sum(p.facts['role.'+g]['value']['counted'] for g in ('식상','재성','관성'))
        return f'자신을 받치는 역할은 {support}개, 활동·보상·책임의 역할은 {load}개로 집계됐습니다. 전체 강약도 약한 쪽입니다. {r.particle(f.finish,("을","를"))} 더 늘리기 전에 감당할 여건부터 살피는 근거입니다.'
    if p.decision=='constrained':
        other=p.facts['role.'+p.controller]['value']
        return f'{p.term(p.controller)}의 글자가 태어난 달의 중심을 차지합니다. 중심 역할의 뿌리는 {len(role["main_roots"])}곳, 이를 제한하는 역할은 {len(other["main_roots"])}곳입니다. 원하는 일만 보지 않고 제한 조건부터 비교했습니다.'
    if p.decision=='supported':
        return f'{p.term(p.target)}의 글자는 {stems}의 윗줄과 {places}의 안쪽에서 함께 확인됩니다. 드러난 조건과 그것을 받치는 조건이 함께 있다는 점을 이번 판단의 근거로 삼았습니다.'
    if p.decision=='period_only':
        d=p.facts.get('period.requested',p.facts['period.annual'])['value']
        return f'태어난 사주에는 중심 역할이 없지만 {d["gz"]} 시기의 윗글자에는 나타납니다. 이때 비교할 주제가 생긴 것과 실제 생활에서 결과가 생긴 것은 구분합니다.'
    return f'{p.term(p.target)}의 글자는 계산한 출생 글자에서 확인되지 않습니다. 그 사실만으로 {r.particle(f.finish,("이","가"))} 부족하다고 단정할 수는 없습니다. 그래서 이 부분은 실제 조건을 먼저 살피도록 남겼습니다.'


def scene(p):
    f=frame(p)
    if p.decision in ('unobserved','period_only'):
        return f'{f.document}에 {r.particle(f.finish,("이","가"))} 분명히 적혀 있다면, 그 기록이 사주의 빈칸보다 먼저입니다. 풀이에 맞추려고 이미 확인한 사실을 의심할 필요는 없습니다.'
    if p.decision in ('visible_unrooted','support_shortfall'):
        return f'예를 들어 {f.document}에는 {r.particle(f.finish,("이","가"))} 정해져 있는데, {r.particle(f.support,("은","는"))} 빠져 있다면 어떨까요. 조건 하나를 더 받아들이는 일이 {r.particle(f.cost,("을","를"))} 키울 수 있습니다.'
    if p.decision=='constrained':
        return f'{f.document}에서 {r.particle(f.finish,("을","를"))} 정했더라도, 다른 약속 때문에 실제로 지킬 수 없다면 충돌이 남습니다. 이 경우에는 의욕보다 두 조건을 함께 지킬 수 있는지가 문제입니다.'
    if p.decision=='supported':
        return f'{f.document}에서 {r.particle(f.start,("과","와"))} {r.particle(f.finish,("이","가"))} 모두 정해졌다면, 이미 갖춘 조건을 작게 써 볼 수 있습니다. 이 경우에는 조건을 더하는 것보다, 정한 조건이 실제로 지켜지는지 보는 일이 다음 단계입니다.'
    return f'예를 들어 {f.document}에서 {r.particle(f.start,("은","는"))} 정했는데, {r.particle(f.finish,("은","는"))} 말로만 남아 있다면 어떨까요. 앞 단계에 공을 들여도 뒤의 조건이 비면 {r.particle(f.cost,("이","가"))} 남을 수 있습니다.'


def action(p):
    boundary=r.boundary_action(p)
    if boundary:return boundary
    f=frame(p)
    if p.decision in ('visible_unrooted','support_shortfall'):
        return f'{f.document}에서 한 항목만 골라 보십시오. 그 옆에 {r.particle(f.support,("을","를"))} 누가, 언제 마련할지 적으십시오. 여건이 마련되지 않은 항목은 이번 실행 범위에서 빼 두는 방식입니다.'
    if p.decision=='constrained':
        return f'{f.document}의 한 항목 옆에 {r.particle(f.finish,("을","를"))} 막는 다른 약속을 적으십시오. 어느 조건을 먼저 바꿔야 두 약속을 함께 지킬 수 있는지 확인하는 것으로 시작합니다.'
    if p.decision in ('unobserved','period_only'):
        return f'{f.document}에서 확인된 사실 하나와 아직 모르는 조건 하나를 구분해 보십시오. 모르는 조건은 {r.particle(f.finish,("을","를"))} 실제로 확인할 수 있는 자료나 사람에게 묻는 것으로 남깁니다.'
    if p.decision=='supported':
        return f'{f.document}에서 조건이 정해진 항목 하나를 골라 작게 적용해 보십시오. 적용 전후에 {r.particle(f.finish,("이","가"))} 실제로 지켜졌는지만 비교하면 됩니다.'
    return f'{f.document}의 한 항목에 {r.particle(f.finish,("을","를"))} 한 줄로 적어 보십시오. 생각이나 기대만 쓰지 말고, 무엇을 확인하면 완료로 볼지까지 정하는 방식입니다.'


def counter(p):
    f=frame(p)
    if p.decision in ('visible_unrooted','support_shortfall'):
        condition=f.support+'까지 이미 마련돼 있는데도 같은 문제가 생긴다면'
    elif p.decision=='constrained':condition='서로 부딪히는 약속이 실제로 없다면'
    elif p.decision=='supported':condition=f.finish+'의 조건을 갖췄는데도 실행할 수 없다면'
    else:condition=f.finish+'까지 기록하고 실제로 지키고 있는데도 문제가 남는다면'
    return f'{condition}, 이 설명을 문제의 원인으로 삼지 마십시오. 그때는 {r.particle(f.document,("과","와"))} 실제 결과 사이에서 달라진 조건을 먼저 찾아야 합니다.'


def disclosure(p):
    values=[p.facts[i]['value']['answer'] for i in p.packet['user_disclosure_ids']]
    if not values:return ''
    first='직접 고른 고민은 '+ ' · '.join('“'+v+'”' for v in values[:3])+'입니다.'
    if len(values)>3:first+=' 추가로 고른 답은 '+' · '.join('“'+v+'”' for v in values[3:])+'입니다.'
    return first


def constraint(p):
    slot,objects=CONSTRAINTS[p.packet['concern']]
    obj=objects.get(choice(p,slot))
    if not obj:return ''
    if p.packet['concern']=='money' and choice(p,'choice3')=='earn':
        return f'수입을 늘리고 싶다는 목표와 돈이 남지 않는 이유는 나누어 읽습니다. 지출에서는 {r.particle(obj,("을","를"))} 비교합니다. 수입에서는 {r.particle(frame(p).finish,("을","를"))} 별도로 살펴야 어느 쪽을 바꿀지 분명해집니다.'
    return f'직접 알려 준 상황을 반영해, 이번 확인에서는 {r.particle(obj,("을","를"))} 구분합니다. 둘을 합쳐 보면 {r.particle(frame(p).finish,("을","를"))} 바꿀 수 있는 조건이 가려지기 때문입니다.'


def nodes(p):
    ids=list(dict.fromkeys(p.evidence_ids+['role.'+p.source,'role.'+p.target]))
    def node(kind,text,evidence_ids=ids,status='traditional_interpretation'):
        return dict(kind=kind,text=text,evidence_ids=evidence_ids,status=status)
    rows=[node('verdict',headline(p)),node('reason',reason(p)),node('interaction',relation(p))]
    if p.packet['user_disclosure_ids']:rows.append(node('disclosure',disclosure(p),p.packet['user_disclosure_ids'],'user_disclosure'))
    if constraint(p):rows.append(node('constraint',constraint(p),p.packet['user_disclosure_ids'],'user_disclosure'))
    boundary=r.boundary_action(p)
    if boundary:
        rows.append(node('boundary',boundary,[], 'user_boundary'))
    else:
        rows.extend((node('scene',scene(p),status='conditional_example'),node('action',action(p),status='suggestion'),node('counter',counter(p),status='falsification')))
    return rows


def core(p):
    from .free_reading_brief import render as brief
    if p.packet['character']['id']=='pungun' and p.decision!='withdrawn':
        from .free_portrait_reading import render as free_portrait
        return free_portrait(p)
    rows={x['kind']:x for x in nodes(p)}
    body='<div class="first-reading-payoff" data-teaser-payoff="free">'
    body+=brief(p)
    if p.decision!='withdrawn':
        from .teaser_story import story
        # The opening already gives this answer; keep the derivation optional.
        body+='<details class="reading-evidence"><summary>첫풀이의 답을 사주 배치와 함께 읽기</summary>'
    body+=r.section('두 역할을 함께 읽으면',rows['interaction']['text'])
    if p.decision!='withdrawn':body+='</details>'
    if 'disclosure' in rows:
        body+=r.section('그대가 고른 상황에 대입하면',rows['disclosure']['text'],rows.get('constraint',{}).get('text',''))
    if 'boundary' in rows:
        body+=r.section('지금은 이 선택을 먼저 지킵니다',rows['boundary']['text'],
            '이 해석을 지금 실행할 과제로 두지 않습니다.' if 'user_requests_rest' in p.packet['boundaries'] else '')
    else:
        from .rule_free_depth import render as free_analysis
        body+='<details class="reading-evidence"><summary>이 판단을 가른 배치와 적용 사례 · 무료</summary>'
        body+=free_analysis(p)+'</details>'
        from .free_reading_cases import render as casebook
        body+='<details class="reading-additional-cases"><summary>비슷한 상황의 대화 사례 · 무료</summary>'
        body+=casebook(p, scene_shown=True)+'</details>'
        from .free_decision_depth import render as decision_depth
        body+='<details class="reading-additional-cases"><summary>두 선택의 장단점과 그다음 대화 · 무료</summary>'
        body+=decision_depth(p)+'</details>'
    body+='<details class="reading-evidence"><summary>판단에 사용한 사주 글자와 계산</summary>'
    body+=r.section('계산한 근거',focus(p),r.proof(p),r.proof(p,p.source))+ '</details></div>'
    return body


def period_step(p,ident):
    d=p.facts[ident]['value'];g=d['group'];f=frame(p,g)
    delta=(r.GROUPS.index(g)-r.GROUPS.index(p.target))%5
    if delta==0:
        text=f'이번 고민과 같은 역할이 들어옵니다. 새 고민을 더하기보다 {r.particle(f.finish,("을","를"))} 실제로 정하고 지키는지를 살필 구간입니다.'
    elif delta==4:
        text=f'이번 고민의 앞 단계를 받치는 역할이 들어옵니다. {r.particle(f.finish,("을","를"))} 마련하는 일이 중심 과제를 준비하는 데 어떤 도움이 되는지 비교합니다.'
    elif delta==3:
        text=f'이번 고민의 조건을 제한하는 역할이 들어옵니다. {r.particle(f.finish,("과","와"))} 중심 과제가 서로 충돌하지 않는지 함께 살필 구간입니다.'
    elif delta==1:
        text=f'이번 고민의 다음 단계에 해당하는 역할이 들어옵니다. 앞서 준비한 조건을 {r.particle(f.finish,("으로","로"))} 이어 가는지를 봅니다.'
    else:
        text=f'이번 고민의 중심 역할이 다루는 대상이 들어옵니다. {r.particle(f.finish,("을","를"))} 어디까지 맡을지 범위를 살필 구간입니다.'
    roots=p.facts['role.'+g]['value']
    if roots['mode']=='absent':text+=' 태어난 사주에는 없던 역할이므로 실제 변화가 있었는지 따로 확인합니다.'
    elif roots['mode']=='hidden_only':text+=' 태어난 사주 안쪽에만 있던 역할이 시기의 윗글자에 드러난다는 차이가 있습니다.'
    return text


def periods(p):
    body=''
    if p.decision!='withdrawn':
        from .teaser_story import story
        body+=r.section('첫 풀이에서 멈췄던 시기의 답',story(p,'0').sentence)
    current=p.facts.get('period.current_decade',{}).get('value')
    nxt=p.facts.get('period.next_decade',{}).get('value')
    if current and nxt:
        a,b=current['group'],nxt['group']
        af,bf=frame(p,a),frame(p,b)
        comparison=(f'현재와 다음 대운은 모두 {p.term(a)}에 해당합니다. 관심 주제가 통째로 바뀐다고 읽지 않습니다. 같은 조건이 실제로 유지되는지를 비교합니다.' if a==b else
          f'현재 대운에서는 {r.particle(af.finish,("을","를"))}, 다음 대운에서는 {r.particle(bf.finish,("을","를"))} 먼저 비교합니다. {nxt["start_year"]}년을 경계로 살필 조건이 달라진다는 뜻입니다.')
        body+=r.section('현재와 다음의 차이',comparison)
    if 'before_first_decade' in p.packet['boundaries']:body+=r.section('첫 대운 시작 전','현재 대운은 아직 시작되지 않았습니다.')
    seen_groups=set()
    for ident in p.packet['period_ids']:
        d=p.facts[ident]['value']
        label={'period.annual':f'올해 · {d.get("year","")}년','period.current_decade':'현재 대운',
          'period.next_decade':'다음 대운','period.requested':'선택한 시기'}[ident]
        if 'start_year' in d:label+=f' · {d["start_year"]}년부터 {d["end_year"]}년'
        text=period_step(p,ident) if d['group'] not in seen_groups else '살필 생활 조건은 앞 구간과 같습니다. 같은 역할이 이어지므로 새 주제가 생긴 것처럼 해석하지 않습니다.'
        seen_groups.add(d['group'])
        hits=d['contacts']
        changes=[x for x in hits if x['relation']=='clash']
        joins=[x for x in hits if x['relation']=='join']
        repeated=[x for x in hits if x['relation']=='repeat']
        if changes:
            text+=f' 이 구간의 아래 글자는 {"·".join(x["position"] for x in changes)}와 충, 곧 서로 맞부딪히는 조합입니다. 생활에 적용할 때는 기존의 {r.particle(frame(p,d["group"]).finish,("과","와"))} 새 조건이 부딪히는지 비교합니다.'
        elif joins:
            text+=f' 이 구간의 아래 글자는 {"·".join(x["position"] for x in joins)}와 합, 곧 두 글자가 짝을 이루는 조합입니다. 생활에서는 {r.particle(frame(p,d["group"]).finish,("을","를"))} 다른 약속과 함께 정해야 하는지 살펴봅니다.'
        elif repeated:
            text+=f' 이 구간에는 {"·".join(x["position"] for x in repeated)}의 아래 글자가 반복됩니다. 같은 주제를 새로 시작한다고 보기보다 {r.particle(frame(p,d["group"]).finish,("을","를"))} 다시 점검하는 관점입니다.'
        else:text+=' 이 구간의 아래 글자에서는 원래 글자와 직접 부딪히거나 짝을 이루는 조합이 없습니다. 그런 변화를 새로 가정하지 않았습니다.'
        body+=r.section(label,text)
    body+=r.section('달력이 알려 주는 범위','대운은 10년 단위로 비교하는 사주 글자입니다. 날짜가 왔다고 결과가 저절로 생기는 것은 아닙니다. 실제 선택은 그때 확인한 생활 조건과 함께 판단합니다.')
    body+='<details class="reading-evidence"><summary>시기별 글자와 원국의 관계</summary>'
    for ident in p.packet['period_ids']:
        d=p.facts[ident]['value'];body+=r.section(d['gz']+' · '+d['ten_god'],r.period_interpretation(p,ident))
    return body+'</details>'


def acknowledgment(p):
    candidates=[g for g in r.GROUPS if p.facts['role.'+g]['value']['mode']!='absent']
    g=max(candidates,key=lambda g:(p.facts['role.'+g]['value']['season'],len(p.facts['role.'+g]['value']['roots'])))
    row=p.facts['role.'+g]['value'];places='·'.join(dict.fromkeys(row['stems']+row['roots']))
    f=frame(p,g)
    if r.boundary_action(p):
        return r.boundary_action(p)+' '+f'{places}에 있는 {p.term(g)}의 근거가, 지금 무언가를 증명해야 한다는 요구는 아닙니다.'
    target=frame(p)
    intro=f'{places}에는 {p.term(g)}의 글자가 있습니다.'
    if p.decision in ('visible_unrooted','support_shortfall'):
        meaning=f'{r.particle(target.support,("을","를"))} 혼자 마련하기 어려운 상황이라면, 맡을 양을 줄이거나 도움을 나누는 선택도 이 풀이에 맞습니다. 버텨 낸 양으로 자신을 평가할 필요는 없습니다.'
    elif p.decision in ('hidden_unexpressed','supply_without_target'):
        meaning=f'이미 {r.particle(f.finish,("을","를"))} 위해 애쓴 경험이 있다면 그 노력은 남겨 두십시오. 이번에 살필 것은 {target.finish}까지 연결되는 조건입니다. 앞에서 한 일을 전부 부족한 것으로 돌릴 이유는 없습니다.'
    elif p.decision=='constrained':
        meaning=f'{r.particle(target.finish,("을","를"))} 가로막는 약속이 그대 혼자 바꿀 수 없는 것이라면, 조정할 몫도 나누어야 합니다. 모든 제한을 혼자 이겨 내야 한다는 뜻으로 읽지 마십시오.'
    elif p.decision=='supported':
        meaning=f'이미 {r.particle(target.finish,("을","를"))} 지킨 경험이 있다면, 그것을 출발점으로 삼아도 됩니다. 새 결핍을 계속 찾아야 다음으로 갈 수 있는 것은 아닙니다.'
    else:
        meaning=f'사주에서 확인하지 못한 {target.finish}의 조건이 실제 생활에는 있을 수 있습니다. 그대가 직접 확인한 경험을 이 글의 빈칸보다 작게 취급하지 마십시오.'
    return intro+' '+meaning


def perspective(p):
    from .rule_perspective import render
    return render(p)
