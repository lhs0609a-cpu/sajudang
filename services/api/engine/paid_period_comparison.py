"""Explain what changes between actual decade periods and what does not."""
from . import rule_reading as r
from .rule_consultation import frame


def select(p):
    if p.decision=='withdrawn' or r.boundary_action(p):return None
    current=p.facts.get('period.current_decade',{}).get('value')
    upcoming=p.facts.get('period.next_decade',{}).get('value')
    if not current or not upcoming:return None
    return dict(current=current,upcoming=upcoming,
                evidence_ids=['period.current_decade','period.next_decade',
                              'role.'+current['group'],'role.'+upcoming['group']])


def render(p):
    item=select(p)
    if not item:return ''
    from . import exam_context
    if exam_context.active(p):return exam_context.period_comparison(p,item)
    current,upcoming=item['current'],item['upcoming']
    a,b=frame(p,current['group']),frame(p,upcoming['group'])
    same=current['group']==upcoming['group']
    body='<section class="paid-period-comparison" data-paid-period-comparison="v1">'
    body+=r.section('지금 유지할 조건과 다음 구간 전에 다시 확인할 조건',
        f'현재 {current["start_year"]}~{current["end_year"]}년과 다음 {upcoming["start_year"]}~{upcoming["end_year"]}년을 나란히 비교합니다. '+
        ('두 구간의 중심 역할이 같습니다. 시작 연도가 달라진다는 이유만으로 기존 방식을 전부 버리는 해석은 하지 않습니다.' if same else
         f'현재의 중심은 {p.term(current["group"])}이고, 다음은 {p.term(upcoming["group"])}입니다. 이것은 비교할 질문의 변화이며 사건이 발생할 날짜를 뜻하지 않습니다.'))
    body+='<div class="paid-choice-grid">'
    for label,period,context in (('현재 구간',current,a),('다음 구간',upcoming,b)):
        role=p.facts['role.'+period['group']]['value']
        mode={'absent':'원국에서는 같은 역할이 확인되지 않습니다. 이미 익숙한 능력이라고 단정하지 않고 실제 경험으로 확인할 부분입니다.',
              'hidden_only':'원국 안쪽에는 있지만 겉에는 드러나지 않습니다. 알고 있는 기준과 상대에게 실제로 전한 기준을 구분합니다.',
              'expressed_only':'원국 겉에는 있지만 안쪽 받침은 없습니다. 말한 조건을 계속 지킬 시간과 자원이 있는지 비교합니다.',
              'expressed_rooted':'원국 겉과 안쪽에서 함께 확인됩니다. 이미 써 온 기준을 출발점으로 삼되 새 조건에서도 그대로 통하는지는 다시 확인합니다.'}[role['mode']]
        if label=='다음 구간' and same:
            mode='현재 구간에서 설명한 원국 배치가 다음 구간에도 비교 근거입니다. 역할이 같아도 실제로 맺은 약속과 여건이 달라졌는지는 별도로 확인합니다.'
        body+='<section>'+r.section(f'{label} · {period["start_year"]}~{period["end_year"]}년',
            f'확인할 자료는 {context.document}입니다. 그 안에서 “{context.finish}”까지 실제로 정해졌는지 봅니다.',mode)+'</section>'
    body+='</div>'
    old={(x['position'],x['relation']) for x in current['contacts']}
    new={(x['position'],x['relation']) for x in upcoming['contacts']}
    changed=sorted(new-old);ended=sorted(old-new)
    labels={'clash':'충','join':'합','repeat':'같은 글자 반복'}
    if changed or ended:
        body+=r.section('같은 역할이어도 자리와 만나는 방식은 다를 수 있습니다',
            ('다음 구간에서 새로 계산된 연결: '+' · '.join(pos+'의 '+labels[relation] for pos,relation in changed)+'.' if changed else '다음 구간에 새로 추가되는 연결은 없습니다.'),
            ('현재에만 있는 연결: '+' · '.join(pos+'의 '+labels[relation] for pos,relation in ended)+'.' if ended else '현재의 연결 중 비교 범위에서 빠지는 것은 없습니다.'),
            '이 차이는 해석할 관계의 변화입니다. 실제로 맡은 일이나 관계가 바뀌었다면 그 변화와 함께 읽고, 바뀐 사실이 없다면 사건을 예상해 먼저 행동할 근거로 삼지 않습니다.')
    body+=r.section('지금의 장점이 다음 구간에서도 통하는지 가르는 질문',
        (f'두 구간 모두 “{a.finish}”이라는 조건을 비교하지만, 상대·역할·반복 비용이 바뀌었다면 예전 조건의 유효 범위를 다시 확인합니다. 달력이 바뀌었다는 사실만으로 조정할 이유를 만들지 않습니다.' if same else
         f'“{a.finish}”이라는 조건을 갖췄다는 사실이 “{b.finish}”까지 해결됐다는 뜻은 아닙니다. 앞의 조건은 유지하면서 뒤의 조건에 별도로 동의하거나 준비할 것이 있는지 나눠 봅니다.'))
    body+=r.section('변경할 때와 그대로 둘 때',
        f'실제 약속이나 여건이 바뀌었고 {b.document}에서 그 차이를 확인할 수 있다면 바뀐 항목만 조정합니다. 조건이 그대로라면 새 대운이라는 이유로 일을 그만두거나 관계·거래를 바꿀 근거는 없습니다.',
        '변화를 아직 확인하지 못했다면 시기만으로 결정하지 않습니다. 확인된 조건과 아직 모르는 조건을 나누고, 실제 자료가 생겼을 때 이 비교를 다시 읽습니다.')
    return body+'</section>'


def deliverable(p):
    item=select(p)
    if not item:return ''
    a,b=item['current'],item['upcoming']
    return (f'현재 {a["start_year"]}~{a["end_year"]}년과 다음 {b["start_year"]}~{b["end_year"]}년을 비교해, '
            '지금 유지할 조건·다음 구간 전에 다시 확인할 조건·상황이 그대로일 때 바꾸지 않아도 되는 것을 구분합니다. '
            '각 구간의 역할이 내 원국에서 어떻게 드러나고 받쳐지는지 근거와 함께 읽습니다.')
