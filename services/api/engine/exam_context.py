"""Study-specific applications; an exam is not a negotiation with an employer."""
def active(p):
 from .rule_consultation import choice
 return p.packet['concern']=='work' and choice(p,'choice')=='exam'

def takeaway(p):
 return {
 'hidden_unexpressed':'다음에 다시 풀 문제를 정하는 데서 끝내지 말고, 자료 없이 풀었을 때 무엇이 달라져야 하는지 정하세요.',
 'supply_without_target':'공부한 분량과 실제로 맞힌 답을 구분하세요. 다음 연습은 가장 자주 틀린 단계에서 고릅니다.',
 'visible_unrooted':'한 번 맞힌 문제보다 며칠 뒤에도 혼자 풀 수 있는 범위가 중요합니다.',
 'support_shortfall':'공부량을 늘리기 전에 막힌 단계의 설명과 피드백을 확보하세요.',
 'constrained':'한 과목에 더 쓸 시간과 다른 과목에서 줄어들 시간을 함께 계산하세요.',
 'supported':'이미 혼자 풀 수 있는 범위는 유지하고, 아직 확인하지 않은 조건에서 적용해 보세요.',
 'unobserved':'실력이 부족한지는 사주의 빈칸으로 알 수 없습니다. 실제 답안부터 확인하세요.',
 'period_only':'시기가 바뀌었다고 시험 결과가 정해지지는 않습니다. 응시 일정과 현재 답안을 기준으로 준비하세요.',
 }[p.decision]

def comparison(p):
 if p.decision in ('support_shortfall','visible_unrooted'):
  return [('도움 없이도 다시 풀 수 있다면','이미 해결한 범위는 유지하고 처음 막히는 단계만 다음 연습에 남깁니다.'),('설명을 본 직후에만 풀린다면','이해한 내용을 그대로 따라 쓴 것인지, 혼자 풀이를 선택한 것인지 확인합니다. 문제 수부터 늘리지 않습니다.')]
 if p.decision=='constrained':
  return [('다른 준비를 줄이지 않아도 된다면','확보한 시간 안에서 연습의 효과를 확인합니다.'),('다른 과목의 시간을 줄여야 한다면','평가 비중과 현재 약점을 함께 보고 줄일 범위를 먼저 정합니다. 한 과목의 개선을 전체 준비의 개선으로 계산하지 않습니다.')]
 return [('답안에서 달라진 부분이 확인된다면','이미 해결한 단계는 다시 공부할 목록에서 빼고 남은 오류를 다음 연습으로 정합니다.'),('읽을 때만 익숙하다면','풀이를 가린 뒤 첫 단계의 근거를 직접 써 봅니다. 막힌 위치를 남기면 전 범위를 다시 읽지 않고 보충할 곳을 찾을 수 있습니다.')]

PERIODS=(
 ('남의 공부 속도와 내 준비 상태를 어떻게 구분할까요?','자기 기준을 세우는 역할을 읽습니다. 다른 사람의 진도보다 내가 자료 없이 풀 수 있는 범위를 기준으로 다음 분량을 정합니다.'),
 ('아는 내용을 실제 점수로 남기려면 무엇이 필요할까요?','표현하는 역할을 읽습니다. 채점 기준에 필요한 근거가 답안에 남았는지 확인하고, 머릿속에서 생략한 단계를 찾아봅니다.'),
 ('남은 준비 시간을 어디에 먼저 써야 할까요?','시간과 자원을 배분하는 역할을 읽습니다. 평가 비중, 남은 범위, 현재 오류를 함께 비교합니다. 이미 안정된 영역을 계속 늘리느라 미확인 범위를 놓치지 않습니다.'),
 ('평가 기준과 접수 조건 중 먼저 확인할 것은 무엇일까요?','규칙과 평가의 역할을 읽습니다. 응시 자격·접수 마감은 공식 안내에서 확인하고, 학습은 공개된 평가 범위와 채점 기준에 맞춥니다. 준비의 양과 응시 가능 여부는 다른 문제입니다.'),
 ('자료를 더 볼까요, 배운 내용을 다시 꺼내 볼까요?','배움과 준비의 역할을 읽습니다. 설명을 본 직후의 익숙함과 시간이 지난 뒤 혼자 적용하는 능력을 구분합니다. 다시 틀린 단계에 필요한 자료만 찾습니다.'),
)

def support(p):
 mode=p.facts['role.'+p.source]['value']['mode']
 return {
 'absent':'해설이나 피드백을 구할 수 있는지 실제 자료로 확인합니다. 사주에서 준비 역할이 보이지 않아도 이미 가진 교재와 도움을 다시 마련할 필요는 없습니다.',
 'hidden_only':'읽어 둔 설명 중 실제 답안에 사용한 원리를 표시합니다. 읽은 양을 늘리기 전에 어느 단계에서 적용이 끊겼는지 확인합니다.',
 'expressed_only':'해설을 본 직후의 풀이와 도움 없이 다시 푼 답을 구분합니다. 한 번 맞힌 결과로 반복 학습을 모두 끝내지는 않습니다.',
 'expressed_rooted':'이미 도움 없이 풀린 범위는 유지합니다. 새 연습에서는 간격·문제 조건·시간 제한 중 하나만 바꿔 어디까지 유지되는지 확인합니다.',
 }[mode]

def limit(p):
 c=p.facts['role.'+p.controller]['value']
 if c['season']:return '연습 시간을 늘릴 때 다른 과목과 수면에서 빠지는 시간을 함께 남깁니다. 점수가 조금 올라도 유지하기 어려운 배분이면 연습 범위를 조정합니다.'
 if c['mode']=='absent':return '비용이나 일정이 실제로 공부를 막는지 확인되지 않았다면 새 장애물을 가정하지 않습니다. 답안에서 확인한 차이만 다음 연습에 반영합니다.'
 if c['mode']=='hidden_only':return '응시료·교재비처럼 실제 필요한 비용과 더 준비해야 안심될 것 같아 추가한 비용을 나눕니다. 새로운 자료가 현재 오류를 해결하는 데 쓰이는지 확인한 뒤 추가합니다.'
 return '확인된 마감과 실제 공부 가능 시간을 기준으로 연습 범위를 정합니다. 계획한 분량을 채우는 것보다 채점에서 남은 오류를 줄이는지 확인합니다.'

def period_comparison(p,item):
 from . import rule_reading as r
 from .rule_consultation import frame
 a,b=item['current'],item['upcoming']
 body='<section class="paid-period-comparison" data-paid-period-comparison="v1">'
 body+=r.section('현재 준비와 다음 구간의 확인 기준',f'현재 {a["start_year"]}~{a["end_year"]}년과 다음 {b["start_year"]}~{b["end_year"]}년을 비교합니다. 이 구간은 합격이나 불합격의 시점을 뜻하지 않습니다. 응시 여부는 실제 시험 일정과 준비 상태로 정합니다.')
 for label,d in (('현재',a),('다음',b)):
  f=frame(p,d['group']);mode=p.facts['role.'+d['group']]['value']['mode']
  explanation={
   'absent':'원국에서 같은 역할을 확인하지 못했어도 실제로 준비한 자료와 풀어 본 답안이 있다면 그 사실을 우선합니다.',
   'hidden_only':'원국의 안쪽 글자에서 확인되는 역할입니다. 알고 있는 조건과 실제 준비에 반영한 조건을 나눠 봅니다.',
   'expressed_only':'겉에 드러난 역할입니다. 한 번 확인한 결과를 다음에도 유지할 시간과 연습 여건이 있는지 비교합니다.',
   'expressed_rooted':'겉과 안쪽에서 함께 확인되는 역할입니다. 이미 활용한 준비는 유지하고 새 평가 조건에서 바뀐 부분을 찾습니다.',
  }[mode]
  if label=='다음' and a['group']==b['group']:explanation='현재와 같은 역할을 비교합니다. 같은 준비를 처음부터 다시 할 이유로 삼지 않고 실제 응시 조건이 바뀌었을 때만 갱신합니다.'
  body+=r.section(f'{label} 구간 · {d["start_year"]}~{d["end_year"]}년',f'확인할 자료: {f.document}. 비교할 조건: {f.finish}.',explanation)
 if a['group']!=b['group']:
  body+=r.section('다음 준비에서 더해 볼 질문',PERIODS[r.GROUPS.index(b['group'])][1])
 body+=r.section('바꿀 것과 유지할 것을 가르는 기준','공식 평가 범위·응시 자격·접수 일정이 달라졌다면 해당 항목을 갱신합니다. 조건이 같고 답안에서 효과가 확인된 공부법이라면 새 대운이라는 이유로 바꾸지 않습니다. 준비 결과가 달라졌을 때는 문제 난도와 연습 조건부터 비교합니다.')
 return body+'</section>'
