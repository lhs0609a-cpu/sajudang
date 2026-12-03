"""Paid synthesis: exact natal placement, concern, and dated timing stay distinct.

Editorial interpretations are conditional. No identity salt, invented biography,
or user answer is used to create chart evidence.
"""
from . import rule_reading as r
from .rule_consultation import choice, frame
from .paid_reading_offer import topic
from .constants import TEN_GOD_GROUP

MODES=('absent','hidden_only','expressed_only','expressed_rooted')
# A concern changes the question, never the calculated placement.
DOMAINS={
 'salary': (
  ('성과와 보상 사이에 빠진 연결을 읽습니다','성과를 알아주는 것과 급여에 반영하는 것은 다릅니다','한 번 받은 평가보다 다음에도 적용될 기준을 봅니다','보상만큼 함께 늘어나는 책임을 읽습니다'),
  '잘한 일을 알아주는 말, 평가에 남은 항목, 실제 지급 조건은 서로 다른 단계입니다. 추가 업무를 맡는 것으로 세 단계를 한꺼번에 해결하려는 장면이 있는지 비교합니다.',
  '성과를 더 만들기 전에 이미 만든 성과가 어떤 평가 항목으로 옮겨졌는지 살펴보세요. 기준이 명확하다면 협상 문장을 늘리기보다 그 기준에 해당하는 결과를 보여주는 편이 맞습니다.'),
 'money': (
  ('많이 한 일과 실제 남은 몫을 분리해 읽습니다','돈이 될 결과와 돈을 받는 통로는 다릅니다','한 번의 수입보다 반복할 조건을 읽습니다','수입을 늘리는 힘과 남기는 힘을 함께 봅니다'),
  '일이 늘어나는 것, 청구할 금액이 늘어나는 것, 내 생활에 남는 금액이 늘어나는 것은 같은 변화가 아닙니다. 가장 익숙한 단계만 늘리고 다른 단계의 답을 기다리는지 살핍니다.',
  '같은 일을 한 건 더 받기 전에 최근 한 건에서 들인 시간과 실제 받은 대가를 짝지어 보세요. 이미 연결돼 있다면 정산을 다시 의심하기보다 그 방식이 유지되는 범위를 확인합니다.'),
 'saving': (
  ('절약 의지로 설명하기 전에 빠진 비용을 봅니다','남길 마음과 실제 남기는 구조는 다릅니다','이번 달의 절약을 다음 달에도 유지할 수 있나요','저축을 지키는 기준과 바꿔도 되는 지출을 나눕니다'),
  '쓰지 않으려는 마음과 꺼내 쓰지 않아도 되는 돈은 다릅니다. 비정기 비용을 빼고 만든 목표라면 목표를 지키지 못한 이유를 의지 하나로 설명할 수 없습니다.',
  '실제 입금과 같은 기간의 지출을 맞춰 보세요. 이미 비용을 모두 반영했다면 목표를 낮추는 설명을 반복하기보다 다시 꺼낸 돈이 어떤 필요에 쓰였는지 봅니다.'),
 'invest': (
  ('기대하는 결과와 확인한 자금을 분리합니다','평가액에 보이는 기회와 사용할 자금은 다릅니다','한 번의 결과를 반복 가능한 조건으로 읽지 않습니다','결과가 있어도 자금의 쓰임과 제약을 함께 봅니다'),
  '평가액의 변화와 확정 손익, 생활에 쓸 자금은 다른 항목입니다. 기대가 커졌다는 이유로 이미 예정된 지출의 조건까지 달라진 것으로 읽지 않습니다.',
  '가격의 방향을 정하는 풀이가 아닙니다. 확정된 입출금과 아직 변할 수 있는 평가액을 구분했는지로 이 해석의 쓸모를 판단하세요.'),
 'work': (
  ('일을 끝내는 힘과 완료로 인정받는 조건을 나눕니다','해낸 일과 합의된 완료 기준은 다릅니다','이번에 가능했던 방식을 다음에도 쓸 수 있나요','일을 잘하는 방식과 맡을 범위를 함께 읽습니다'),
  '완성도를 높이려는 노력과 승인 기준의 변경은 별개입니다. 수정이 길어질 때 부족한 기술을 보완할 문제인지, 서로 다른 요구를 한 사람이 모두 맞추려는 문제인지 나누어 봅니다.',
  '최근 요청 하나를 원래 기준에 필요한 보완과 나중에 추가된 요구로 나눠 보세요. 전자라면 결과를 고치고, 후자라면 범위와 일정을 함께 바꾸는 논의가 필요합니다.'),
 'exam': (
  ('오래 공부한 것과 혼자 풀 수 있는 것을 나눕니다','이해한 내용이 답안으로 나오는 통로를 봅니다','한 번 푼 문제와 다시 풀 수 있는 실력을 나눕니다','잘하는 공부를 유지하며 점수가 막힌 단계를 봅니다'),
  '해설을 읽고 납득하는 것과 자료 없이 풀이를 시작하는 것은 다른 단계입니다. 이미 아는 내용을 다시 읽으면 익숙함은 늘어도 막히는 단계는 남을 수 있습니다.',
  '공식 출제 범위 안에서 자료 없이 푼 답의 첫 막힘을 보세요. 개념을 몰랐는지, 개념은 알지만 적용하지 못했는지에 따라 다음 공부가 달라집니다.'),
 'love': (
  ('관계를 위한 노력과 서로 원하는 관계를 나눕니다','알아주길 바란 뜻과 서로 확인한 뜻은 다릅니다','한 번 맞춘 약속을 계속 지킬 수 있나요','잘 맞는 부분이 있어도 각자의 경계는 남습니다'),
  '마음을 설명하는 것, 상대가 그 뜻을 이해하는 것, 같은 행동에 동의하는 것은 다른 단계입니다. 표현을 더 잘하면 상대의 동의까지 얻을 수 있다고 묶어 생각하는지 돌아봅니다.',
  '상대의 숨은 마음 대신 실제로 나눈 말과 동의한 범위를 보세요. 서로 원하는 방향이 다르다는 답을 받았다면 설명의 양으로 해결할 문제로 돌리지 않습니다.'),
 'people': (
  ('좋은 의도와 서로 맡기로 한 역할을 나눕니다','말하지 않은 선과 상대가 아는 선은 다릅니다','한 번 도운 일을 계속 맡아야 하는지 봅니다','잘하는 역할이 자동으로 내 몫이 되지 않게 합니다'),
  '도울 수 있다는 능력과 계속 돕겠다는 동의는 다릅니다. 능숙해서 맡은 역할이 반복될수록 내 의사를 묻는 과정이 생략되는지 살핍니다.',
  '최근 부탁에서 처음 동의한 끝이 있었는지 보세요. 이미 범위를 전했다면 더 친절한 설명을 찾기보다 이후 요청이 그 범위를 지키는지 확인합니다.'),
 'dir': (
  ('잘 준비한 길과 실제 해본 일을 나눕니다','생각 속 가능성과 경험한 가능성은 다릅니다','시작할 의욕과 계속할 생활 조건을 나눕니다','잘하는 것을 모두 다음 진로로 가져갈 필요는 없습니다'),
  '분야에 대한 호감, 반복 작업의 경험, 계속할 생활 조건은 서로 다른 근거입니다. 준비가 길어진 이유를 용기 부족으로만 해석하지 않고 어느 근거가 비어 있는지 봅니다.',
  '직접 해본 작업에서 다시 하고 싶은 부분과 계속하기 어려웠던 조건을 나눠 보세요. 작업이 맞지만 여건이 부족했다면 적성 전체를 부정할 근거로 삼지 않습니다.'),
 'health': (
  ('쉬려는 계획과 실제 비워진 시간을 나눕니다','휴식이 필요하다는 이해와 쉴 여건은 다릅니다','한 번 쉰 날보다 일상의 부담 배치를 봅니다','회복을 위한 여유와 남겨 둔 의무를 함께 봅니다'),
  '휴식 방법을 아는 것과 요청이 들어오지 않는 시간을 갖는 것은 다릅니다. 스스로 채운 일과 다른 사람의 요청을 나눠 보면 생활에서 조정할 대상이 달라집니다.',
  '이 해석은 생활의 시간 배치만 다룹니다. 몸의 상태나 증상의 원인을 판정하지 않으며, 기록 자체가 부담이면 하지 않아도 됩니다.'),
 'real_estate': (
  ('좋아 보이는 집과 확인한 생활 조건을 나눕니다','설명받은 장점과 직접 확인한 조건은 다릅니다','처음 감당할 비용과 계속 감당할 비용을 나눕니다','조건이 갖춰져도 각자 부담할 몫은 따로 봅니다'),
  '후보의 장점, 자료로 확인한 조건, 함께 사는 사람이 감당할 부담은 다릅니다. 후보를 더 찾는 것으로 분담이나 이동의 문제까지 해결하려는지 살핍니다.',
  '확인할 자료가 없는 문제와 조건을 알지만 받아들이기 어려운 문제를 나눠 보세요. 거래나 계약의 결론은 이 해석에서 정하지 않습니다.'),
}

# Main hidden components, not raw element counts, qualify positional readings.
GODS={
 '비견':('스스로 정할 수 있는 범위','방법을 바꿔도 마지막 판단은 내가 맡는 것'),
 '겁재':('함께 움직이는 사람과 나의 몫','함께하는 일에서도 각자 부담을 구분하는 것'),
 '식신':('꾸준히 만들고 마무리하는 과정','빨리 끝내기보다 반복할 수 있는 속도를 지키는 것'),
 '상관':('고칠 수 있는 방법과 표현할 의견','불편한 점을 덮기보다 바꿀 여지를 갖는 것'),
 '정재':('예측 가능한 몫과 유지 비용','새 장점만큼 기존 생활의 질서도 지키는 것'),
 '편재':('활용할 기회와 여러 선택지','한 가지 방법에 묶이지 않고 가능성을 비교하는 것'),
 '정관':('합의한 역할과 지킬 절차','편한 방법이라도 약속한 기준은 유지하는 것'),
 '편관':('대응해야 할 문제와 책임의 경계','급한 상황에서 누가 무엇을 맡을지 분명히 하는 것'),
 '정인':('납득할 근거와 도움받을 여건','이유를 이해하고 필요한 지원을 받은 뒤 움직이는 것'),
 '편인':('기존 설명에서 빠진 맥락','남의 답을 그대로 쓰기보다 내 상황에 맞게 다시 읽는 것'),
}

def domain(p):
 key=topic(p)
 return 'salary' if key=='money' and choice(p,'choice')=='pay' else key

def main(p,position):
 return max(p.facts['natal.'+position+'.hidden']['value'],key=lambda row:row['weight'])

def placement(p,group):
 """Every displayed stem and role is taken from the evidence packet."""
 found=[]
 for pos in ('년주','월주','일주','시주'):
  stem=p.facts.get('natal.'+pos+'.stem_role')
  if stem and TEN_GOD_GROUP[stem['value']['ten_god']]==group:
   v=stem['value'];found.append(f'{pos} 천간 {v["stem"]}({v["ten_god"]})')
  hidden=p.facts.get('natal.'+pos+'.hidden')
  if hidden:
   lead=max(hidden['value'],key=lambda row:row['weight'])
   for v in hidden['value']:
    if TEN_GOD_GROUP[v['ten_god']]==group:
     branch=p.facts['natal.'+pos]['value']['ji']
     found.append(f'{pos} {branch}의 '+('중심 ' if v==lead else '보조 ')+f'지장간 {v["stem"]}({v["ten_god"]})')
 return ' · '.join(found) or '입력된 기둥에서 확인되지 않음'

def build(p):
 if r.boundary_action(p) or p.decision=='withdrawn':return None
 key=domain(p);titles,meaning,check=DOMAINS[key]
 source=p.facts['role.'+p.source]['value'];target=p.role
 a,b=frame(p,p.source),frame(p)
 if source['mode']=='absent':
  link=f'{p.term(p.source)}에 해당하는 글자도 입력된 기둥에는 없습니다. 따라서 출발점의 힘이 충분한데 결과만 막혔다고 해석하지 않습니다. 실제로 갖춘 {a.support}부터 따로 확인해야 합니다.'
 elif target['mode']=='absent':
  link=f'{p.term(p.source)}의 글자는 있지만 {p.term(p.target)}의 글자는 입력된 기둥에서 확인되지 않습니다. 출발점과 결과를 하나의 강점으로 묶지 않는 이유입니다. 이 빈칸은 현실의 능력 부족을 뜻하지 않으며, 실제로 연결해 낸 경험이 있다면 그 경험을 우선합니다.'
 elif source['stems'] and not target['stems']:
  link=f'{r.particle(p.term(p.source),("은","는"))} 천간에 드러나지만 {r.particle(p.term(p.target),("은","는"))} 천간에 드러나지 않습니다. 잘 보이는 앞단계의 노력으로 결과의 조건까지 대신 설명하지 않는 조합입니다.'
 elif not source['stems'] and target['stems']:
  link=f'{r.particle(p.term(p.target),("은","는"))} 천간에 드러나지만 {r.particle(p.term(p.source),("은","는"))} 지장간에서 읽습니다. 원하는 결과를 말하는 것과 그 결과를 만들 과정이 밖으로 확인되는 것은 다른 문제입니다.'
 else:
  link=f'{r.particle(p.term(p.source),("과","와"))} {r.particle(p.term(p.target),("은","는"))} 모두 '+('천간에도 드러납니다.' if source['stems'] else '지장간에서 읽습니다.')+f' 같은 위치 유형에 있다는 이유로 자동으로 이어진다고 보지 않고, {a.finish}에서 {b.finish}까지 실제 연결을 봅니다.'
 month=main(p,'월주');day=main(p,'일주');mg,dg=month['ten_god'],day['ten_god']
 if mg==dg:
  position_title='밖에서 맡는 역할과 가까운 생활의 기준이 겹칩니다'
  position_text=f'월지와 일지의 중심 지장간이 모두 {mg}입니다. 전통 해석에서 사회적 역할과 가까운 생활을 나누어 읽는 두 자리에 같은 기준이 반복됩니다. {r.particle(GODS[mg][0],("을","를"))} 중시하는 방식이 두 장면 모두에 맞는지 비교합니다. 한쪽에서 잘 통했다고 다른 쪽에도 같은 답을 요구하지 않는 것이 관건입니다.'
 else:
  position_title='일에서 통하는 방식과 내 생활에서 필요한 기준이 다릅니다'
  position_text=f'월지 중심은 {mg}, 일지 중심은 {dg}입니다. 월지를 사회적 역할, 일지를 가까운 생활의 관점에서 읽으면 앞에서는 {r.particle(GODS[mg][0],("을","를"))}, 가까운 생활에서는 {r.particle(GODS[dg][0],("을","를"))} 따로 살피게 됩니다. 밖에서 잘 해낸 날에도 만족이 남지 않는 장면이 있다면, {GODS[dg][1]}까지 충족됐는지 비교해 보세요. 그런 경험이 없다면 이 대비를 내 성격으로 받아들일 필요는 없습니다.'
 annual=p.facts['period.annual']['value'];ag=annual['group'];av=p.facts['role.'+ag]['value']
 when=f'{annual["year"]}년 {annual["gz"]}'
 if av['mode']=='absent':
  timing=f'{when}의 천간은 {annual["ten_god"]}({ag})이며, 원국에는 같은 역할이 확인되지 않습니다. 올해 들어오는 상징과 타고난 배치를 구분해 읽습니다. {p.term(ag)}을 살피는 질문이 추가되지만, 없던 능력이나 실제 기회가 저절로 생긴다는 뜻은 아닙니다.'
 else:
  timing=f'{when}의 천간은 {annual["ten_god"]}({ag})이며, 원국에도 같은 역할이 있습니다. 새로운 성격이 생긴다고 읽기보다 기존의 {p.term(ag)}을 지금 어떻게 쓰는지 비교합니다. 원국에 있다는 사실과 올해 실제 결과가 난다는 주장은 구분합니다.'
 decade=p.facts.get('period.current_decade')
 if decade:
  d=decade['value']
  timing+=f' 현재 대운 {d["gz"]}({d["start_year"]}~{d["end_year"]}년 표기)의 천간은 {d["ten_god"]}입니다. '+('대운과 세운에 같은 십신 계열이 겹쳐도 결과의 확률을 더하는 계산은 하지 않습니다.' if d['group']==ag else f'대운의 {p.term(d["group"])}과 올해의 {p.term(ag)}을 함께 살피되, 한쪽으로 다른 쪽의 조건을 생략하지 않습니다.')
 ids=['role.'+g for g in (p.source,p.target,p.controller)]+['natal.월주.hidden','natal.일주.hidden','period.annual','role.'+ag,'chart.scope']
 if decade:ids.append('period.current_decade')
 return dict(domain=key,title=titles[MODES.index(target['mode'])],meaning=meaning,link=link,check=check,
  sections=[dict(id='connection',title='이 결론을 고른 사주의 연결',text=link,evidence_ids=['role.'+p.source,'role.'+p.target]),
   dict(id='positions',title=position_title,text=position_text,evidence_ids=['natal.월주.hidden','natal.일주.hidden']),
   dict(id='timing',title=f'타고난 구조와 {annual["year"]}년 운을 나누어 읽기',text=timing,evidence_ids=['period.annual','role.'+ag]+(['period.current_decade'] if decade else [])),
   dict(id='reality',title='내 경험과 맞는지 가르는 기준',text=check,evidence_ids=[])],
  placements=[dict(label=label,group=g,text=placement(p,g),evidence_id='role.'+g) for label,g in [('출발점',p.source),('원하는 결과',p.target),('함께 지킬 조건',p.controller)]],
  evidence_ids=list(dict.fromkeys(ids)))
