"""Evidence-selected, falsifiable after-action reviews with disclosed overrides."""
from dataclasses import replace
from html import escape
from . import rule_reading as r
from .rule_consultation import frame,choice
from .resolution_cases import CASES,Case

ROUTES=('trace','record','cost','transfer')

def select(p):
 if r.boundary_action(p) or p.decision=='withdrawn':return None
 from .paid_resolution import key_for
 key=key_for(p)
 target=p.role;source=p.facts['role.'+p.source]['value'];control=p.facts['role.'+p.controller]['value']
 ids=['role.'+p.target,'role.'+p.source,'role.'+p.controller]
 if choice(p,'choice4')=='shared':
  index=2;reason='함께 결정할 사람과 생각이 다르다고 직접 답했습니다. 결과의 변화가 누구에게 어떤 부담으로 돌아가는지 먼저 비교합니다.'
  ids.append('input.choice4')
 elif target['mode']=='absent' or source['mode']=='absent':
  index=0;reason='출발 또는 결과 역할이 원국에서 확인되지 않습니다. 실제 능력이나 결과가 없다는 뜻은 아니므로, 해석으로 빈칸을 채우기 전에 비교 가능한 자료가 있는지부터 봅니다.'
 elif p.decision in ('support_shortfall','constrained','visible_unrooted') or control['season']:
  index=2;reason='결과를 유지할 받침이나 함께 감당할 조건이 이번 배치의 비교 근거에 포함됩니다. 결과 하나의 개선과 다른 곳에서 치른 비용을 먼저 나눕니다.'
 elif target['mode']=='hidden_only':
  index=1;reason='결과 역할은 안쪽 글자에서 확인되지만 윗줄에는 드러나지 않습니다. 기대하거나 이해한 결과와 밖에서도 확인할 수 있는 기록을 먼저 대조합니다.'
 else:
  index=3;reason='결과 역할의 표현과 받침이 함께 확인됩니다. 부족한 것을 다시 채우는 질문보다, 확인된 방식이 다른 조건에도 이어지는지를 비교합니다.'
 case=CASES[key][index]
 from .resolution_variants import choose
 case,variant=choose(p,key,ROUTES[index],case)
 if key=='love' and choice(p,'choice') in ('broke','reunion'):
  # A reported separation overrides a hypothetical continuing relationship.
  case=replace(case,
   question='지난 대화 뒤, 현재 확인된 의사와 내 기대는 어떻게 달라졌을까요?',
   evidence='상대가 현재 직접 표현한 의사, 내가 기억하는 지난 약속, 내가 바라는 결과를 나눕니다. 과거의 약속이나 답장의 말투로 현재 동의를 추정하지 않습니다.',
   action='지금 확인된 의사를 기준으로 판단하고, 답이 없는 부분은 미확정으로 남깁니다. 불확실성을 없애기 위해 연락을 반복하는 과제로 만들지 않습니다.',
   cost='원하는 답 없이 아쉬움이 남을 수 있습니다. 그 감정이 상대의 동의를 대신하지는 않습니다.',
   switch='서로 대화할 의사가 명확히 확인된 경우에만 예전 조건과 지금 달라진 조건을 비교합니다.',
   next_action='대화가 가능하다는 사실과 관계를 다시 시작한다는 동의를 구분합니다. 연락이나 재회를 원하지 않는다는 의사가 확인되면 그 경계를 우선합니다.')
  ids.append('input.choice')
 return dict(key=key,route=ROUTES[index],variant=variant,case=case,reason=reason,evidence_ids=list(dict.fromkeys(ids)))

def supporting_action(p):
 """Change the next check with the source placement, not only the rationale."""
 from . import exam_context
 if exam_context.active(p):return exam_context.support(p)
 source=p.facts['role.'+p.source]['value'];s=frame(p,p.source)
 if source['mode']=='absent':
  return f'{s.document}에서 실제로 갖고 있던 도움이나 준비를 확인합니다. 사주에서 보이지 않는다는 이유로 이미 확보한 것까지 처음부터 다시 마련하지 않습니다. 비교할 자료가 있다면 그 자료로 위 질문에 답합니다.'
 if source['mode']=='hidden_only':
  return f'{s.document}에서 혼자 알고 있던 조건과 실제 확인에 사용한 조건을 구분합니다. 전달하거나 적용한 흔적이 없다면 준비를 더 늘리기 전에 그 한 단계를 확인하고, 이미 사용했다면 다시 준비로 돌리지 않습니다.'
 if source['mode']=='expressed_only':
  return f'{r.particle(s.support,("을","를"))} 한 번 확보한 것과 다음에도 유지할 수 있는 것을 나눕니다. 반복할 여건이 확인되기 전에는 적용 범위를 늘리지 않고, 같은 결과를 내려면 무엇이 다시 필요한지 확인합니다.'
 return f'{s.document}에서 이미 사용해 효과를 본 부분은 유지합니다. 그 준비를 더 늘리기보다 위에서 확인한 결과의 차이에 영향을 준 새 조건만 바꿉니다. 한 번에 여러 조건을 바꾸면 무엇이 효과가 있었는지 알기 어렵습니다.'

def limit_action(p):
 from . import exam_context
 if exam_context.active(p):return exam_context.limit(p)
 c=p.facts['role.'+p.controller]['value'];context=frame(p,p.controller)
 if c['season']:
  return f'{r.particle(context.finish,("을","를"))} 뒤늦은 부수 조건으로 두지 않습니다. 결과가 좋아졌어도 이 조건에 들어간 추가 부담이 확인되면, 범위를 넓히기 전에 유지 가능한지 함께 판단합니다.'
 if c['mode']=='absent':
  return '다른 부담이 반드시 막고 있다고 읽을 근거는 없습니다. 실제 방해가 확인되지 않았다면 상대나 환경의 문제를 새로 만들지 않고, 위 비교에서 확인된 차이만 다음 판단에 씁니다.'
 if c['mode']=='hidden_only':
  return f'{context.document}에서 실제로 합의한 의무와 내가 혼자 지켜야 한다고 생각한 기준을 구분합니다. 후자만으로 부담이 늘었다면 상대의 조건을 고치기 전에 내 적용 범위를 조정합니다.'
 return f'{r.particle(context.finish,("이","가"))} 결과를 실제로 막은 장면이 있을 때만 조정합니다. 눈에 띄는 부담이라는 이유만으로 원인을 확정하지 않고, 그 조건을 바꿨을 때 같은 문제가 남는지도 봅니다.'

def disclosure(p):
 stage=choice(p,'choice4')
 if stage=='shared':return '이번 결과를 각자 얻은 것과 각자 추가로 부담한 것으로 나눠 비교합니다. 내 평가가 좋아도 상대가 동의한 범위는 별도이므로 공동의 선택을 혼자 확정하지 않습니다.'
 if stage=='ready':return '조건은 알지만 결정하기 어렵다고 답했습니다. 위 자료가 이미 있다면 확인을 반복하지 말고, 확인된 이익과 감수하기 어려운 비용 중 무엇이 결정을 막는지 정합니다.'
 if stage=='unclear':return '아직 모르는 조건이 있다고 답했습니다. 위 비교에서 어떤 답이 나오면 선택이 달라지는지 먼저 정합니다. 답이 무엇이든 선택이 같을 정보만 계속 모으지는 않습니다.'
 return ''

def render(p):
 item=select(p)
 if not item:return r.section('지금 선택한 범위를 유지합니다',r.boundary_action(p) or '처음 해석을 적용하지 않고 실제 경험을 우선합니다.')
 c=item['case']
 body='<section class="paid-resolution" data-resolution="'+item['key']+'" data-resolution-route="'+item['route']+'" data-resolution-variant="'+item['variant']+'">'
 body+=r.section(c.question,c.evidence)
 body+=r.section('실행 뒤 결과를 확인하는 순서','앞 챕터가 실행 전의 선택을 다뤘다면, 여기서는 실행 뒤 결과를 어떻게 판단할지 봅니다. 아직 해보지 않았다면 예시의 결과가 생겼다고 가정하지 않습니다.')
 body+=r.section('자료가 이 경우를 가리킬 때의 대응',c.action,'이 선택의 부담: '+c.cost)
 body+=r.section('이 설명을 버리고 판단을 바꿀 조건',c.switch,c.next_action)
 body+='<section data-resolution-source="'+p.facts['role.'+p.source]['value']['mode']+'">'+r.section('내 배치에서 다음 확인이 달라지는 부분',supporting_action(p))+'</section>'
 body+=r.section('같이 지킬 조건과 조정할 범위',limit_action(p))
 if disclosure(p):body+=r.section('직접 알려 준 상황을 반영하면',disclosure(p))
 body+='<details class="reading-evidence" data-evidence-ids="'+escape(' '.join(item['evidence_ids']))+'"><summary>왜 이 재판단을 먼저 읽었나요?</summary>'
 body+=r.section('계산 근거와 실제 판단의 구분',item['reason'],
  '사주 배치는 질문을 고르는 전통적 해석 근거입니다. 실제 결과의 원인을 증명하지는 않습니다. 자료가 다른 쪽을 가리키면 위의 변경 조건을 우선합니다.',
  *(r.proof(p,g) for g in dict.fromkeys((p.target,p.source,p.controller))))
 return body+'</details></section>'
