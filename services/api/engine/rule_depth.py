"""Reading comparisons; the role map and annual analysis are fully free."""
from html import escape
from . import rule_reading as r, rule_consultation as c
from .constants import TEN_GOD_GROUP

AXIS_LABELS={
 'strength':'감당할 여건','score_band':'감당할 여건','deuk':'감당할 여건',
 'strong_el':'큰 비중','weak_el':'작은 비중','yongsin':'보완할 조건',
 'gap_band':'분포 차이','zero_band':'없는 글자','johu':'화·수 비교','seupjo':'수·토 비교','flow':'오행 분포',
 'day_gan':'태어난 날의 기준','day_ji':'일상의 조건','month_ji':'계절의 중심','year_ji':'년주의 배치',
 'palace':'일상의 조건','ilji_state':'글자 사이의 관계','season':'계절의 중심',
 'daeun_ten_god':'현재 대운','next_daeun_tg':'다음 대운','daeun_phase':'현재 대운','age_band':'현재 대운',
 'top_ten_god':'많이 쓰는 역할','concern':'고민의 연결','gwan_jae':'자원과 책임','sinsal_mark':'신살의 위치','hour_known':'시간 미상의 범위'}

def axis_identity(key):
    return {'score_band':'strength','deuk':'strength','daeun_phase':'daeun_ten_god',
            'age_band':'daeun_ten_god','palace':'day_ji','zero_band':'weak_el','season':'month_ji'}.get(key,key)


def disclosure(title,body):
    return '<details class="reading-evidence"><summary>'+escape(title)+'</summary>'+body+'</details>'


def role_rows(p):
    rows=[]
    for group in r.GROUPS:
        v=p.facts['role.'+group]['value'];f=c.frame(p,group)
        if v['mode']=='expressed_rooted':
            test=f'{f.finish} — 정한 조건을 실제로 쓰는가'
        elif v['mode']=='expressed_only':test=f'{f.support} — 처음 정한 조건을 반복할 수 있는가'
        elif v['mode']=='hidden_only':test=f'{f.finish} — 마음속 기준을 상대도 확인할 수 있는가'
        else:test=f'{f.document} — 계산 밖에서 확인한 사실이 있는가'
        rows.append((p.term(group),f'윗줄 {len(v["stems"])}곳 · 안쪽 {len(v["roots"])}곳',test))
    return rows


def role_map(p):
    from .rule_free_depth import facets, situation
    if r.boundary_action(p):
        return r.section('다섯 역할을 읽는 범위',
            '이번에는 비교표를 채우거나 조건을 바꾸는 과제를 추가하지 않습니다.')
    rows=role_rows(p)
    html='<div class="reading-comparison-table" tabindex="0" role="region" aria-label="다섯 역할 비교표"><table class="reading-facts"><thead><tr><th scope="col">비교할 역할</th><th scope="col">내 사주의 배치</th><th scope="col">실제 조건에서 확인할 것</th></tr></thead><tbody>'
    for row in rows:
        html+='<tr>'+''.join('<td data-label="'+label+'">'+escape(x)+'</td>' for label,x in zip(('역할','사주 배치','살펴볼 조건'),row))+'</tr>'
    html+='</tbody></table></div>'
    main=c.frame(p);other=[g for g in r.GROUPS if g!=p.target and p.facts['role.'+g]['value']['season']]
    comparison=(f'태어난 달의 중심은 {p.term(other[0])}에 해당합니다. 이번에 바라는 {r.particle(main.finish,("과","와"))} 많이 쓰는 역할을 구분해서 읽어야 합니다.' if other else
                f'이번에 먼저 고른 역할과 계절의 근거를 함께 읽었습니다. {r.particle(main.finish,("을","를"))} 이미 갖췄다면 표에서 그다음 연결 조건을 비교합니다.')
    body=r.section('다섯 역할 중 어디에서 막히는지 나눠 봅니다',comparison)+html
    for group in dict.fromkeys((p.target,p.source)):
        s=situation(p,group)
        body+=r.section(p.term(group)+'에서 더 구체적으로 볼 것',
            f'이 역할의 실제 쓰임은 {s.useful}입니다. 놓치기 쉬운 비교는 {s.blind_spot}입니다.')
        body+=facets(p,group)
    return body+r.section('분석을 내 상황에 적용하는 순서',
        f'첫 번째는 {main.finish}, 두 번째는 {c.frame(p,p.source).finish}입니다. 이미 충족한 조건은 그대로 두고, 아직 비어 있는 단계부터 살피면 됩니다.')


def bridge(p):
    if r.boundary_action(p):
        return r.section('지금 정한 선택을 먼저 지킵니다',r.boundary_action(p))
    from .paid_decision_comparison import render as decision_comparison
    from .paid_pair_decisions import select as pair_decision
    personal=pair_decision(p)
    evidence_groups=list(dict.fromkeys([p.source,p.target,p.controller,*list(personal['pair'] if personal else [])]))
    a,b,ctrl=c.frame(p,p.source),c.frame(p),c.frame(p,p.controller)
    ar=p.facts['role.'+p.source]['value'];br=p.role;cr=p.facts['role.'+p.controller]['value']
    present=ar['mode']!='absent' and br['mode']!='absent'
    direct=f'{a.finish} → {b.finish} → {ctrl.finish}'
    insight=(f'{r.particle(a.finish,("과","와"))} {b.finish}에 해당하는 글자는 둘 다 있습니다. 그래도 두 조건 사이의 실제 약속까지 사주가 대신해 주지는 않습니다.' if present else
             f'출발 역할과 결과 역할 중 하나는 원래 사주에서 확인되지 않습니다. {r.particle(a.finish,("이","가"))} 있다고 {r.particle(b.finish,("이","가"))} 자동으로 따라온다고 읽지 않는 이유입니다.')
    limit=(f'{p.term(p.controller)}의 역할이 태어난 달의 중심에 있습니다. 원하는 결과를 살필 때 {r.particle(ctrl.finish,("을","를"))} 함께 충족할 수 있는지가 중요한 비교 조건입니다.' if cr['season'] else
           f'{p.term(p.controller)}의 역할은 태어난 달의 중심을 차지하지 않습니다. 제약이 모든 문제의 원인이라고 확대하지 않고, 실제로 {r.particle(ctrl.finish,("이","가"))} 결과를 막는지 확인합니다.')
    return (decision_comparison(p,include_evidence=False)+
        '<details class="paid-role-explanation"><summary>출발·결과·제약을 연결한 해석 과정 더 읽기</summary>'+
        r.section('좋은 출발이 결과까지 이어지는 조건',direct,insight)+
        r.section('결과 앞에 붙는 제약',limit)+
        r.section('두 가지 경우를 구분합니다',
          f'{r.particle(b.finish,("이","가"))} 아직 정해지지 않았다면, 앞 단계의 노력만 늘려도 이 빈칸은 남습니다.',
          f'반대로 {r.particle(b.finish,("이","가"))} 정해졌는데 다른 약속 때문에 지킬 수 없다면, 필요한 것은 {r.particle(ctrl.finish,("과","와"))}의 조정입니다.')+
        r.section('이번 고민에 남길 문장',f'“{a.finish}까지는 확인했다. 다음에는 {r.particle(b.finish,("을","를"))} 무엇으로 확인할지 정한다.”')+
        '</details>'+disclosure('이 판단에 사용한 역할의 실제 위치',r.section('성향·출발·결과·제약',*(r.proof(p,g) for g in evidence_groups))))


def counter(p):
    selected=next(x for x in p.alternatives if x['selected'])
    matched=[x for x in p.alternatives if x['matched'] and not x['selected']]
    facts=r.section('이번에 택한 판단',c.focus(p),
        f'사주에서 여러 조건이 함께 보이더라도, 이번에는 {r.particle(p.operation,("을","를"))} 먼저 선택했습니다.')
    for row in matched:
        facts+=r.section('함께 성립하지만 뒤로 둔 조건',r.OPERATIONS[row['rule']],
            '이 조건이 거짓이라서 버린 것은 아닙니다. 앞의 조건을 충족한 뒤에도 문제가 남을 때 비교할 순서로 남겼습니다.')
    if not matched:facts+=r.section('같이 성립한 다른 우선 조건','계산한 규칙 중 뒤로 미룬 우선 조건은 없습니다. 실제 경험이 다르다면 새로운 사정을 들어야 하며, 근거 없는 다른 결론으로 바꿔 말하지 않습니다.')
    facts+=r.section('풀이를 버려야 할 조건',c.counter(p))
    facts+=disclosure('채택하지 않은 규칙과 그 근거',r.alternatives_html(p))
    return facts


def position(p,label):
    natal=p.facts['natal.'+label]['value'];hidden=p.facts['natal.'+label+'.hidden']['value']
    main=max(hidden,key=lambda x:x['weight']);g=TEN_GOD_GROUP[main['ten_god']];f=c.frame(p,g)
    central=g==p.target
    return r.section(label+'에서 더 확인한 조건',
        f'{natal["gz"]}의 안쪽 중심 글자는 {p.term(g)}에 해당합니다.',
        (f'이번 고민의 중심 역할과 같으므로 {r.particle(f.finish,("을","를"))} 설명하는 근거가 한 곳 더 확인됩니다.' if central else
         f'이번 고민의 중심 역할과 다릅니다. {r.particle(c.frame(p).finish,("을","를"))} 정할 때 {r.particle(f.finish,("을","를"))} 빠뜨리지 않았는지 비교합니다.'),
        '이 위치만으로 가족이 어떤 사람이었는지, 과거에 무슨 일을 겪었는지를 정하지 않습니다.')


def timing(f,p,ident):
    if ident not in p.facts:return r.section('시기 비교 범위','이 구간은 계산 범위에 없습니다.')
    d=p.facts[ident]['value'];g=d['group'];obj=c.frame(p,g)
    if r.boundary_action(p):
        return r.section('선택한 시기의 계산',f'{d["gz"]} 시기의 윗글자는 {p.term(g)}에 해당합니다.',
            '시기가 달라져도 지금 정한 경계를 바꿀 필요는 없습니다. 별도의 실행 과제는 덧붙이지 않습니다.')
    body=r.section('시기의 주제와 준비를 연결하면',c.period_step(p,ident),
        f'{r.particle(obj.document,("을","를"))} 볼 때, 시작 조건인 {r.particle(obj.start,("과","와"))} 결과 조건인 {r.particle(obj.finish,("을","를"))} 나눠 비교합니다.')
    grouped={}
    for hit in d['contacts']:
        role_rows=p.facts['natal.'+hit['position']+'.hidden']['value']
        main=max(role_rows,key=lambda x:x['weight']);other=TEN_GOD_GROUP[main['ten_god']]
        grouped.setdefault((hit['branch'],hit['relation'],other),[]).append(hit['position'])
    explained=set()
    for (branch,kind,other),positions in grouped.items():
        other_obj=c.frame(p,other)
        same=other==g
        relation={'clash':'서로 맞부딪히는','join':'짝을 이루는','repeat':'같은 글자가 반복되는'}[kind]
        text=(f'두 위치는 같은 역할입니다. {r.particle(obj.finish,("을","를"))} 서로 다른 약속에서 다르게 정하지 않았는지 비교합니다.' if same else
              f'생활에서는 {r.particle(obj.finish,("과","와"))} {r.particle(other_obj.finish,("을","를"))} 함께 지킬 수 있는지 비교합니다.')
        body+=r.section('·'.join(positions)+'와 만나는 조건',
            f'이 시기와 {"·".join(positions)}의 글자: {d["gz"][1]} ↔ {branch}. {relation} 조합입니다.',
            text if other not in explained else '')
        explained.add(other)
    if not d['contacts']:
        body+=r.section('추가로 생기지 않은 근거','원래 사주의 아래 글자와 직접 부딪힘·짝·반복은 없습니다. 그런 사건이 생길 것이라고 덧붙이지 않았습니다.')
    return body


def axis_application(p,key):
    """Translate paid analytical axes into a concern-specific comparison."""
    from .rule_perspective import observation
    mapping={'strength':'strength','score_band':'strength','deuk':'strength','strong_el':'balance',
       'weak_el':'balance','yongsin':'balance','gap_band':'balance','zero_band':'balance',
       'johu':'balance','seupjo':'balance','flow':'balance','day_gan':'agency','day_ji':'day_branch',
       'month_ji':'season','year_ji':'positions','palace':'day_branch','ilji_state':'contacts',
       'season':'season','daeun_ten_god':'period','next_daeun_tg':'period','daeun_phase':'period',
       'age_band':'period','top_ten_god':'roles','concern':'relations','gwan_jae':'controls',
       'sinsal_mark':'positions','hour_known':'hidden'}
    title,finding,meaning=observation(p,mapping[key])
    return r.section(title,finding,meaning)
