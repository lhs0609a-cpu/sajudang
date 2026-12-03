"""Report chapters calculated from evidence, without a prose lookup table."""
from html import escape
from . import rule_reading as r
from . import rule_depth as depth
from .constants import HIDDEN, TEN_GOD_GROUP, ten_god, ELEMENT_OF_GAN


def chart(f):
    head='<tr><th>자리</th><th>글자</th><th>천간 십신</th><th>지장간</th></tr>'
    rows=[]
    for p in f.pillars:
        god='일간 · 비교 기준' if p['label']=='일주' else ten_god(p['gan'],f.day_gan)
        hidden=' · '.join(s+' '+ten_god(s,f.day_gan) for s,_ in HIDDEN[p['ji']])
        rows.append('<tr>'+''.join('<td>'+escape(v)+'</td>' for v in (p['label'],p['gz'],god,hidden))+'</tr>')
    return '<table class="reading-facts"><thead>'+head+'</thead><tbody>'+''.join(rows)+'</tbody></table>'


def role_pair(p,a,b):
    ar=p.facts['role.'+a]['value'];br=p.facts['role.'+b]['value']
    if a==b:
        return r.section(p.term(a)+' · 같은 역할의 비교',
            f'비교한 두 기준이 모두 {r.particle(a,("을","를"))} 가리킵니다. 서로 다른 두 역할로 합산하지 않습니다.',
            f'원국의 {a}: {r.MODE_WORD[ar["mode"]]} 배치 · 윗줄 {len(ar["stems"])}곳 · 안쪽 글자 {len(ar["roots"])}곳.')
    delta=(r.GROUPS.index(b)-r.GROUPS.index(a))%5
    relation=('같은 역할','앞 역할이 뒤 역할을 생함','앞 역할이 뒤 역할을 극함',
              '뒤 역할이 앞 역할을 극함','뒤 역할이 앞 역할을 생함')[delta]
    observed=[g for g,v in ((a,ar),(b,br)) if v['mode']!='absent']
    intro=f'{a}({p.term(a)}) → {b}({p.term(b)}): {relation}.'
    placement=f'{r.NAMES[p.packet["concern"]]}에서 {r.particle(p.term(a),("을","를"))} 뜻하는 {r.particle(a,("은","는"))} {r.MODE_WORD[ar["mode"]]} 배치, {r.particle(p.term(b),("을","를"))} 뜻하는 {r.particle(b,("은","는"))} {r.MODE_WORD[br["mode"]]} 배치입니다.'
    if len(observed)==2:
        criterion=f'두 역할이 모두 있어 {r.particle(p.term(a),("과","와"))} {p.term(b)} 사이의 연결을 해석할 근거가 있습니다.'
        if ar['season']!=br['season']:
            leading=a if ar['season'] else b
            criterion+=f' 그중 월지 본기를 차지하는 쪽은 {leading}이므로 계절의 우선권은 이쪽에 둡니다.'
        elif len(ar['main_roots'])!=len(br['main_roots']):
            leading=a if len(ar['main_roots'])>len(br['main_roots']) else b
            criterion+=f' 월지 여부는 같지만 본기의 뿌리는 {leading} 쪽이 더 많습니다.'
        else:criterion+=' 월지 여부와 본기 뿌리 수만으로는 어느 한쪽의 우세를 정하지 않습니다.'
    elif observed:
        missing=b if observed[0]==a else a
        criterion=f'{observed[0]}만 확인되어 {missing}까지 원활히 이어진다는 해석은 채택하지 않습니다.'
    else:criterion='두 역할 모두 확인되지 않아 이 연결을 중심 결론으로 채택하지 않습니다.'
    return r.section(intro,placement,criterion)


def contacts(p):
    rows=[x['value'] for k,x in p.facts.items() if k.startswith('contact.')]
    if not rows:return r.section('지지 사이의 연결','입력된 원국 안에서 직접적인 육합·충·같은 지지의 반복은 발견되지 않았습니다.')
    return ''.join(r.section(' · '.join(x['positions']),
        ' ↔ '.join(x['branches'])+' · '+{'join':'육합','clash':'충','repeat':'같은 지지 반복'}[x['relation']],
        '이 연결에 포함된 역할: '+', '.join(dict.fromkeys(TEN_GOD_GROUP[ten_god(s,p.facts['natal.일주']['value']['gan'])] for j in x['branches'] for s,_ in HIDDEN[j]))+'.') for x in rows)


def axis(f,p,key):
    """Each axis emits measured facts and the comparison they actually support."""
    if key in ('concern','gwan_jae'):
        return role_pair(p,p.source,p.target) if key=='concern' else role_pair(p,'재성','관성')
    if key in ('strength','score_band','deuk'):
        v=p.facts['chart.strength']['value']
        support=sum(p.facts['role.'+g]['value']['counted'] for g in ('비겁','인성'))
        load=sum(p.facts['role.'+g]['value']['counted'] for g in ('식상','재성','관성'))
        return r.section('받치는 역할과 밖으로 쓰는 역할',
            f'강약 판정 {f.strength} · 내부 점수 {f.strength_score:g}. 월령 도움 {"있음" if f.deuk_ryeong else "없음"}, 일지 도움 {"있음" if f.deuk_ji else "없음"}.',
            f'본기 집계에서 비겁·인성 {support}개, 식상·재성·관성 {load}개입니다. '+
            (f'{p.term(p.target)}의 확대를 읽기 전에 받치는 역할의 부족을 함께 반영합니다.' if f.strength=='신약' and load>support else
             '이 비교에서는 신약과 외부 역할의 초과가 함께 성립하지 않아, 그 조건만으로 부담이 과하다는 결론을 내리지 않습니다.'))
    if key in ('strong_el','weak_el','yongsin','gap_band','zero_band','johu','seupjo','flow'):
        values=f.elements
        ordered=sorted(values,key=lambda k:(-values[k],k))
        high=[k for k in values if values[k]==values[ordered[0]]]
        low=[k for k in values if values[k]==values[ordered[-1]]]
        if key in ('weak_el','zero_band'):
            minimum=values[ordered[-1]]
            missing=[k for k in values if not values[k]]
            return r.section('가장 작은 값과 실제로 없는 값',
                f'최저 가중치 {minimum:g}: {", ".join(low)}. 0으로 집계된 오행: {", ".join(missing) or "없음"}.',
                f'{", ".join(low)}의 값이 작다는 이유로 없는 오행으로 바꾸어 읽지 않습니다.' if minimum else
                f'현재 입력한 {len(f.pillars)}개 기둥의 계산 범위에서는 {", ".join(missing)} 가중치가 0입니다.')
        if key in ('johu','seupjo'):
            left,right=('화','수') if key=='johu' else ('수','토')
            diff=values[left]-values[right]
            return r.section('오행 가중치 비교',f'{left} {values[left]:g} · {right} {values[right]:g} · 차이 {diff:g}.',
                f'이 비교에서는 {left if diff>0 else right if diff<0 else "두 오행"}'+(' 쪽의 가중치가 큽니다.' if diff else '의 가중치가 같습니다.')+
                ' 계절·숨은 글자의 가중치를 비교한 값이며 몸의 상태를 측정한 값은 아닙니다.')
        return r.section('오행 분포와 보완 방향', ' · '.join(f'{k} {values[k]:g}' for k in values),
            f'가장 큰 가중치: {", ".join(high)}. 가장 작은 가중치: {", ".join(low)}. '+
            (f'강약과 분포를 함께 반영한 보완 오행은 {f.yongsin}입니다.' if f.yongsin else '별도의 보완 오행은 확정되지 않았습니다.'))
    if key in ('day_gan','day_ji','month_ji','year_ji','palace','ilji_state','season'):
        label='월주' if key in ('month_ji','season') else '년주' if key=='year_ji' else '일주'
        v=p.facts['natal.'+label]['value']
        h=p.facts['natal.'+label+'.hidden']['value']
        main=h[0]
        # HIDDEN ordering is explicit in the calculation policy.
        main=max(h,key=lambda x:x['weight'])
        g=TEN_GOD_GROUP[main['ten_god']]
        return r.section(label+'의 글자를 비교하면',
            f'{v["gz"]} · 본기 {main["stem"]}({main["ten_god"]}) · '+p.term(g)+'.',
            '지장간 가중치: '+', '.join(f'{x["stem"]} {x["weight"]:g}({x["ten_god"]})' for x in h)+'.')+(
                contacts(p) if key in ('day_ji','ilji_state','palace') else role_pair(p,g,p.target))
    if key in ('daeun_ten_god','next_daeun_tg','daeun_phase','age_band'):
        ident='period.next_decade' if key=='next_daeun_tg' else 'period.current_decade'
        if ident not in p.facts:return r.section('대운의 범위','아직 해당 구간이 시작되지 않았거나 계산 범위에 다음 구간이 없습니다.')
        d=p.facts[ident]['value']
        inner=[(s,w,ten_god(s,f.day_gan)) for s,w in HIDDEN[d['gz'][1]]]
        inner_group=TEN_GOD_GROUP[inner[0][2]]
        return r.section(f'{d["start_year"]}~{d["end_year"]}년 · {d["gz"]}',
            f'윗글자는 {d["ten_god"]}({d["group"]}), 아래 글자의 본기는 {inner[0][2]}({inner_group})입니다.',
            '아래 글자 속 성분: '+', '.join(f'{s} · {god} · 가중치 {w:g}' for s,w,god in inner)+'.')+role_pair(p,d['group'],inner_group)
    if key=='hour_known':return r.section('계산 범위',r.scope(p))
    if key=='sinsal_mark':return sinsal(f,p)
    if key=='top_ten_god':
        highest=max(f.ten_gods.values())
        leaders=[g for g,n in f.ten_gods.items() if n==highest]
        return r.section('가장 많이 집계된 십신',f'{", ".join(leaders)} · 각각 {highest}개.',
            '한 가지 십신으로 좁히지 않고 동률을 함께 반영합니다.' if len(leaders)>1 else f'{r.particle(leaders[0],("을","를"))} 먼저 비교하되 천간과 지장간의 위치를 함께 봅니다.')
    raise ValueError('Unimplemented interpretation axis: '+key)


def sinsal(f,p):
    if not f.sinsal:return r.section('신살 계산 결과','현재 계산 범위에서 표시할 신살 조건이 없습니다.')
    return ''.join(r.section(row['name']+' · '+row['hanja'],row['reading'],row['basis']) for row in sinsal_rows(f,p))


def sinsal_rows(f,p):
    rows=[]
    for s in f.sinsal:
        positions=[x for x in f.pillars if x['label'] in s['at']]
        roles=list(dict.fromkeys(TEN_GOD_GROUP[ten_god(HIDDEN[x['ji']][0][0],f.day_gan)] for x in positions))
        observed=' · '.join(x['label']+' '+x['gz'] for x in positions)
        meaning=' / '.join(g+'('+p.term(g)+'): '+r.MODE_WORD[p.facts['role.'+g]['value']['mode']]+' 배치' for g in roles)
        basis=f'일간 {f.day_gan}'
        if s['key'] in ('dohwa','yeokma','hwagae'):
            basis=f'년지·일지의 삼합표 ({f.pillars[0]["ji"]} · {f.day_ji})'
        elif s['key'] in ('gwaegang','baekho','gongmang'):basis=f'일주 {f.day_gan+f.day_ji}'
        elif s['key']=='wonjin':basis=f'일지 {f.day_ji}'
        rows.append(dict(name=s['name'],hanja=s['hanja'],reading=observed+'에서 '+s['name']+' 조건이 성립합니다. '+meaning+'.',
            basis=f'기준: {basis} · 계산표의 대상 {s["target"]} · 원국에서 실제 확인한 위치 {observed}.',
            action='신살의 이름만으로 결론을 내리지 않고, 이 위치의 역할과 뿌리를 함께 해석합니다.'))
    return rows


def decade_map(f,p,past=False):
    from .paid_life_review import timeline,retrospective
    return retrospective(f,p) if past else timeline(f,p)


def render(cid,f,p,axis4=None,spec=None):
    if cid=='chart':return chart(f)
    if cid=='spine_depth':return r.core(p)
    if cid=='spine_scene':return r.periods(p)
    if cid=='lens_bridge':return r.detail(p,'character')
    if cid=='solace':return r.section('이번 고민이 사주 전체의 평가는 아닙니다',r.acknowledgment(p))
    if cid=='closing_cut':return r.section('풀이의 범위',r.scope(p))
    if cid=='concern_scale':return depth.role_map(p)
    if cid in ('concern_pattern','why'):return depth.bridge(p)
    if cid=='concern_turn':
        return depth.timing(f,p,'period.annual')
    if cid in ('daeun_map','hindsight'):return decade_map(f,p,cid=='hindsight')
    if cid=='counter':
        from .paid_resolution import render as resolution
        return resolution(p)+depth.disclosure('이번 판단을 고른 규칙과 다른 해석의 조건',depth.counter(p))
    if cid in ('sinsal','helper'):return sinsal(f,p)
    if cid=='ancestor':return depth.position(p,'년주')+depth.disclosure('년주의 계산 근거',axis(f,p,'year_ji'))
    if cid=='axis':
        from .paid_life_review import self_report
        return self_report(p,axis4)
    if cid=='place':
        from .paid_chart_context import relationships
        return contacts(p)+relationships(p)
    if cid=='daeun_now':
        from .period_questions import render as period_answer
        from .paid_period_comparison import render as period_comparison
        return (period_answer(p) if p.packet['character']['id']=='pungun' else '')+period_comparison(p)+depth.timing(f,p,'period.current_decade')+depth.disclosure('대운의 윗글자와 안쪽 글자',axis(f,p,'daeun_ten_god'))
    if cid in ('lack','yongsin'):
        from .paid_chart_context import weak, support
        return axis(f,p,'weak_el' if cid=='lack' else 'yongsin')+(weak(f,p) if cid=='lack' else support(f,p))
    if cid=='rarity':
        from .summary import rarity_bit
        data=rarity_bit(f,'full')
        return r.section('같은 계산 특징의 비교',str(data))
    if spec:
        keys=spec.get('reading_axes') or list(dict.fromkeys(spec[k]['axis'] for k in ('a','b','c') if spec.get(k)))
        return ''.join(depth.axis_application(p,k)+depth.disclosure('이 비교의 상세 계산',axis(f,p,k)) for k in keys)
    raise ValueError('Unimplemented report chapter: '+cid)
