"""A visible synthesis of natal evidence, its alternative and a practical test."""
from html import escape
from . import rule_reading as r
from .rule_consultation import frame

def select(p):
 if r.boundary_action(p) or p.decision=='withdrawn':return None
 source=p.facts['role.'+p.source]['value'];target=p.role
 control=p.facts['role.'+p.controller]['value']
 a,b,c=frame(p,p.source),frame(p),frame(p,p.controller)
 if target['mode']=='absent':
  key='missing_link';title='잘하는 일과 원하는 결과 사이를 따로 읽습니다'
  insight=f'{p.term(p.source)}의 배치와 달리 {p.term(p.target)}의 글자는 확인되지 않습니다. 앞단계의 노력이 곧 원하는 결과로 이어진다고 묶어 해석하지 않는 이유입니다.'
  alternative=f'결과 역할까지 겉과 안쪽에 있었다면 연결의 빈칸보다 이미 쓰는 방식의 유지 조건을 먼저 읽었을 것입니다.'
  test=f'{a.document}에서 이미 해낸 부분을 남기고, {b.document}에서 아직 확인하지 못한 {r.particle(b.finish,("을","를"))} 따로 살핍니다. 실제로 연결돼 있다면 사주의 빈칸을 현실의 결핍으로 보지 않습니다.'
 elif target['mode']=='hidden_only':
  key='inner_result';title='힘을 쓰는 자리와 결과를 확인하는 자리가 다릅니다'
  insight=f'{p.term(p.target)}의 글자는 안쪽에 있고 윗줄에는 없습니다. '+(f'반면 {p.term(p.source)}의 글자는 윗줄에도 있어, 앞단계가 드러나는 방식과 결과 조건을 확인하는 방식을 구분해 읽습니다.' if source['stems'] else f'{p.term(p.source)}도 겉으로 드러난 역할로 읽지 않습니다. 두 단계를 모두 표현 부족 하나로 묶기보다 준비한 것과 실제 적용한 것을 구분합니다.')
  alternative='결과 역할이 윗줄에도 있었다면 더 표현하라는 질문보다 이미 드러낸 조건이 유지되는지, 다른 조건과 부딪히는지를 먼저 비교했을 것입니다.'
  test=f'{r.particle(a.finish,("을","를"))} 해낸 사실과 {r.particle(b.finish,("을","를"))} 확인한 사실을 별도로 남깁니다. 둘 다 확인했다면 설명을 반복하지 않고 그 이후의 결과를 봅니다.'
 elif target['mode']=='expressed_only':
  key='continuity';title='시작하는 힘과 계속 받쳐 주는 힘을 구분합니다'
  insight=f'{p.term(p.target)}의 글자는 윗줄에 있지만 안쪽 받침은 확인되지 않습니다. 전통 해석에서는 밖으로 나타나는 역할과 반복해서 유지할 조건을 구분합니다. 한 번 가능했던 일이 다음에도 같은 조건인지가 질문입니다.'
  alternative='안쪽 받침도 확인됐다면 시작을 더 준비하기보다 이미 있는 구조를 어느 범위까지 활용할지 먼저 읽었을 것입니다.'
  test=f'{r.particle(b.support,("을","를"))} 다음에도 확보할 수 있는지 봅니다. 실제로 반복할 여건이 있다면 사주에 받침이 없다는 이유로 시도를 막지 않습니다.'
 else:
  key='supported_result';title='부족한 것을 더하기보다 이미 있는 힘의 쓰임을 봅니다'
  insight=f'{p.term(p.target)}의 글자가 겉과 안쪽에 함께 있습니다. 결과 역할의 유무보다 {p.term(p.source)}에서 이어지는 방식과 {p.term(p.controller)}의 조건을 함께 읽는 쪽이 중요합니다.'
  alternative='결과 역할이 안쪽에만 있었다면 실제로 드러낸 기준을, 겉에만 있었다면 계속 받칠 여건을 먼저 물었을 것입니다. 이 배치는 그 두 경우와 구분합니다.'
  test=f'{b.document}에서 이미 효과가 확인된 방식은 유지하고, {c.document}에서 실제로 달라진 조건만 다음 선택에 반영합니다. 구조가 있다는 사실을 결과 보장으로 읽지는 않습니다.'
 if control['season']:
  priority=f'태어난 달의 중심에는 {p.term(p.controller)}에 해당하는 역할이 있습니다. 따라서 {r.particle(c.finish,("을","를"))} 나중에 처리할 조건으로 밀어두지 않고, 원하는 결과와 함께 가능한지 먼저 비교합니다.'
 elif source['season']:
  priority=f'태어난 달의 중심에는 {p.term(p.source)}에 해당하는 역할이 있습니다. 이미 힘을 쓰기 쉬운 출발점으로 읽되, {r.particle(a.finish,("을","를"))} 더 늘리는 것이 {r.particle(b.finish,("을","를"))} 대신 해결한다고 보지는 않습니다.'
 elif target['season']:
  priority=f'태어난 달의 중심에도 {p.term(p.target)}의 역할이 있습니다. 같은 결과를 얼마나 강하게 원하느냐보다 그 결과를 유지할 조건을 함께 살피는 질문으로 읽습니다.'
 else:
  priority='이 세 역할 중 태어난 달의 중심을 차지한 역할은 없습니다. 이번 고민의 조건을 사주 전체를 대표하는 유일한 성향으로 확대하지 않습니다.'
 ids=['role.'+g for g in (p.source,p.target,p.controller)]+['natal.월주','chart.scope']
 from .paid_natal_depth import build as depth
 detail=depth(p)
 return dict(key=key,title=detail['title'],insight=detail['meaning']+' '+insight,
  alternative=alternative,test=test,priority=priority,
  evidence_ids=list(dict.fromkeys(ids+detail['evidence_ids'])),depth=detail)

def render(p):
 item=select(p)
 if not item:return ''
 body='<section class="paid-chart-thesis" data-thesis="'+item['key']+'" data-evidence-ids="'+escape(' '.join(item['evidence_ids']))+'">'
 body+=r.section(item['title'],item['insight'])
 body+=r.section('내 경험에서 이 해석을 확인하는 기준',item['test'])
 for section in item['depth']['sections']:
  body+='<section data-depth="'+section['id']+'" data-evidence-ids="'+escape(' '.join(section['evidence_ids']))+'">'+r.section(section['title'],section['text'])+'</section>'
 body+='<dl class="chart-thesis-map">'
 for label,g in (('출발점',p.source),('원하는 결과',p.target),('함께 지킬 조건',p.controller)):
  v=p.facts['role.'+g]['value']
  places=next(row['text'] for row in item['depth']['placements'] if row['group']==g)
  body+='<dt>'+escape(label+' · '+p.term(g))+'</dt><dd>'+escape(places)+'</dd>'
 body+='</dl>'+r.section('이 조합에서 먼저 무게를 둔 부분',item['priority'])
 body+=r.section('다른 배치였다면 달라졌을 해석',item['alternative'])
 scope='시주를 포함해 입력된 네 기둥을 비교했습니다.' if 'natal.시주' in p.facts else '출생 시간을 알 수 없어 시주는 비교에서 제외했습니다. 시간을 알게 되면 위 역할의 드러남과 받침을 다시 확인해야 합니다.'
 body+='<details class="reading-evidence"><summary>이 비교의 해석 범위</summary>'+r.section('확인 범위',scope,'전통적 사주 해석을 비교한 내용입니다. 실제 성격이나 결과의 원인을 증명하지 않습니다. 각 글자와 십신의 상세 계산은 이 챕터의 계산 근거에서 확인할 수 있습니다.')+'</details>'
 return body+'</section>'
