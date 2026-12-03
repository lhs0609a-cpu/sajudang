"""Complete readable edition for chapters that previously used legacy biographies.

Only calculated symbols and explicitly supplied choices are facts. The same
edition supplies paid prose and its preview, so they cannot make different claims.
"""
from .chart_synthesis import section,LABEL,POSITION
from .constants import TEN_GOD_GROUP
from .concern_reading import NAMES,ANGLES,LIMITS,subject,question,action,selected

AXIS_TITLES={
 'deuk':'결정을 받쳐 줄 조건','top_ten_god':'많이 나온 글자를 읽는 방법',
 'flow':'먼저 확인할 조건','season':'태어난 계절과 실제 생활',
 'score_band':'글자의 비중과 실제 부담','strength':'글자의 균형을 읽는 방법',
 'yongsin':'균형을 살필 기준','ilji_state':'가까운 관계에서 확인할 약속',
 'next_daeun_tg':'다음 10년 구간을 읽는 기준','year_ji':'주변의 기대와 내 선택',
 'zero_band':'겉에 보이지 않는 글자','daeun_phase':'현재 구간과 다음 구간',
 'month_ji':'태어난 달의 글자','age_band':'나이와 실제 결정할 일정',
 'strong_el':'비중이 큰 글자','weak_el':'비중이 작은 글자',
 'gap_band':'글자 수의 차이','hour_known':'시간을 모를 때의 계산 범위',
 'gwan_jae':'책임과 비용을 나누어 보기','johu':'불과 물의 계산 비중',
 'seupjo':'글자 구성과 생활 조건','daeun_ten_god':'현재 10년 구간의 글자',
 'sinsal_mark':'글자 조합에 붙은 별칭','palace':'글자가 놓인 위치',
 'day_gan':'풀이의 기준이 되는 글자','day_ji':'태어난 날의 아래 글자',
 'concern':'이번 고민에서 선택할 기준',
}
ELEMENT={'목':'나무','화':'불','토':'흙','금':'금속','수':'물'}

def title(cut_id,ctx):
    if cut_id.startswith('lc_'):
        from .lens_cuts import spec_of
        spec=spec_of(cut_id)
        if spec:
            axis=spec['a']['axis']
            return NAMES[ctx.concern]+' · '+(AXIS_TITLES[spec['b']['axis']] if axis=='concern' else AXIS_TITLES[axis])
    return {'lens_bridge':'이 상담자가 함께 살펴볼 것','sinsal':'사주 글자 조합의 별칭',
            'concern_face':'직접 고른 성격 유형과 비교하기','axis':'직접 고른 성격 유형을 참고하는 방법','hindsight':'실제 경험과 비교하기',
            'counter':'풀이가 맞지 않을 때','topic':'직접 고른 상황','topic_ask':'직접 고른 상황',
            'character_consultation':'직접 알려 준 어려움','probe':'직접 답한 내용',
            'partner':'두 사람의 글자와 실제 약속','blood':'혈액형으로 알 수 없는 것',
            'image':'고른 그림에서 생각해 볼 질문','cards':'고른 카드에서 생각해 볼 질문',
            'context':'직접 알려 준 생활 상황','meet':'직접 알려 준 만남',
            'face':'직접 고른 얼굴 특징','body':'직접 고른 몸의 특징','scene':'직접 고른 장면'}.get(cut_id)

def axis_group(axis,ctx):
    f=ctx.f
    if axis in ('top_ten_god','daeun_ten_god'):
        god=f.top_ten_god if axis=='top_ten_god' else f.daeun_ten_god
        return TEN_GOD_GROUP.get(god,ctx.primary)
    if axis in ('year_ji','month_ji','day_ji','day_gan','palace','hour_known'):
        return ctx.secondary
    if axis=='gwan_jae':return '관성'
    if axis=='next_daeun_tg':
        d=next((d for d in f.daeun if d['start_age']>f.age),None)
        return TEN_GOD_GROUP[d['ten_god']] if d else ctx.secondary
    return ctx.primary

def fact(axis,ctx):
    f=ctx.f
    if axis=='concern':return '지금 고른 고민은 '+NAMES[ctx.concern]+'이에요. '+(selected(ctx,(1,2,3)) or '세부 상황에는 아직 답하지 않았어요.')
    if axis=='hour_known':return '태어난 시간을 포함해 네 기둥, 여덟 글자를 계산했어요.' if f.hour_known else '태어난 시간을 몰라 시간의 두 글자는 빼고, 세 기둥의 여섯 글자만 계산했어요.'
    if axis in ('year_ji','month_ji','day_ji','day_gan'):
        label={'year_ji':'년주','month_ji':'월주','day_ji':'일주','day_gan':'일주'}[axis]
        p=next(p for p in f.pillars if p['label']==label)
        return f'{POSITION[label]}의 '+('윗글자는 '+p['gan'] if axis=='day_gan' else '아래 글자는 '+p['ji'])+'예요. 출생 날짜를 계산해 얻은 글자이며, 가족사나 성격을 확인한 기록은 아니에요.'
    if axis=='season':
        from .bank import born_season
        month_ji=next(p['ji'] for p in f.pillars if p['label']=='월주')
        return '태어난 달의 글자는 '+month_ji+'이고, 사주에서 나누는 계절은 '+born_season(f)+'이에요. 당시 생활 환경이나 현재 몸 상태를 뜻하지 않아요.'
    if axis in ('strong_el','weak_el','yongsin','zero_band','gap_band','johu','seupjo'):
        from .reading_facts import visible_elements
        visible=visible_elements(f)
        counts=' · '.join(f'{ELEMENT[k]} {v}개' for k,v in visible.items())
        if axis=='yongsin':return f'균형을 살필 기준으로 {ELEMENT[f.yongsin]} 글자를 골랐어요. '+counts+'. 이 선택이 실제 부족한 능력이나 필요한 치료를 뜻하지는 않아요.'
        return '겉으로 보이는 글자 수는 '+counts+'. 아래 글자 속 성분까지 반영한 비중과는 다른 수예요. 어느 성분이 적다고 그에 해당하는 능력이 없다는 뜻은 아니에요.'
    if axis in ('strength','score_band'):
        label={'신강':'나를 돕는 글자의 비중이 큰 편','중화':'글자의 비중이 비교적 균형을 이루는 편','신약':'나를 돕는 글자의 비중이 작은 편'}[f.strength]
        return '사주 글자 사이의 관계를 계산하면 '+label+'이에요. 실제 체력·의지·업무 능력을 측정한 결과는 아니에요.'
    if axis in ('daeun_phase','daeun_ten_god','next_daeun_tg','age_band'):
        current=f.daeun[f.daeun_now] if f.daeun_started else None
        following=next((d for d in f.daeun if d['start_age']>f.age),None)
        rows=['구간을 계산하는 방향은 '+('앞으로 세는 순행' if f.forward else '거꾸로 세는 역행')+'이에요.']
        if current:rows.append(f'현재 구간은 {current["gz"]}, 시작 연도는 {f.birth_year+int(current["start_age"])}년이에요.')
        else:rows.append('아직 첫 10년 구간이 시작되기 전이에요.')
        if following:rows.append(f'다음 구간은 {following["gz"]}, 시작 연도는 {f.birth_year+int(following["start_age"])}년이에요.')
        return ' '.join(rows)+' 시작 연 나이로 나눈 구간이며, 실제 사건의 날짜나 결정하기 좋은 날을 확정한 것은 아니에요.'
    if axis=='gwan_jae':return ctx.roles['관성'].proof()+' '+ctx.roles['재성'].proof()
    if axis=='ilji_state':
        pairs=[p for p in ctx.synthesis['natal_contacts'] if '일주' in (p['left'],p['right'])]
        return ('태어난 날의 아래 글자와 다른 출생 글자에서 '+str(len(pairs))+'개의 합·충 관계를 확인했어요. 합은 묶이는 조합, 충은 맞서는 조합을 부르는 이름이에요. 실제 관계가 좋거나 나쁘다는 판정은 아니에요.' if pairs else '태어난 날의 아래 글자와 다른 출생 글자 사이에 직접 묶이거나 맞서는 조합은 없어요. 실제 관계나 갈등의 유무를 뜻하지는 않아요.')
    if axis=='sinsal_mark':return '글자 조합에 붙은 별칭: '+(' · '.join(s['name'] for s in f.sinsal) or '이 계산에서 확인한 별칭 없음')+'. 특정 사건이나 누군가의 도움을 보장하지 않아요.'
    if axis=='palace':return ' · '.join(POSITION[p['label']]+' '+p['gz'] for p in f.pillars)+'. 위치마다 전통적으로 연결하는 주제가 다르지만 실제 살아온 일을 알 수는 없어요.'
    return ctx.roles[axis_group(axis,ctx)].proof()

def build(cut_id,ctx):
    from .reading_intent import suggestion,meaning,closing
    from .lens_cuts import spec_of
    spec=spec_of(cut_id) if cut_id.startswith('lc_') else None
    if spec:
        a,b=spec['a']['axis'],spec['b']['axis'];group=axis_group(a if a!='concern' else b,ctx)
        from .reading_scenarios import SCENES,GROUPS
        from .interpretation_plan import role_reading,depth
        reading=role_reading(ctx,group)
        example=SCENES[ctx.concern][GROUPS.index(group)][0]
        return ('<div class="personal-reading specialist-chapter">'
                +section('이 상담자가 살펴보는 조건',NAMES[ctx.concern]+' 고민에서 '+ANGLES[ctx.lens_id]+'을 함께 살펴봐요.')
                +section(AXIS_TITLES[a],fact(a,ctx))+section(AXIS_TITLES[b],fact(b,ctx))
                +(section('이 배치를 어떻게 읽는가',reading['meaning'],reading['benefit'],reading['cost'],reading['condition']) if not ctx.revised else section('앞선 성향 판단은 보류해요',ctx.review))
                +section('실제 상황과 비교할 질문',question(ctx,group),'예를 들어 '+example)
                +suggestion(ctx)+'</div>')
    if cut_id=='lens_bridge':
        from .reading_intent import supporting_details
        return section('이 상담자가 살펴보는 조건',ANGLES[ctx.lens_id])+section('고른 고민과 함께 읽으면',meaning(ctx))+supporting_details(ctx)
    if cut_id=='sinsal':
        from html import escape
        from .plain_reading import text
        cards=[]
        for s in ctx.f.sinsal:
            from .character_speech import DATA
            meaning=DATA['symbols'].get(s['name'],text(s['name']))
            cards.append('<div class="ss '+escape(s['kind'])+'"><span data-sinsal="'+escape(s['key'],quote=True)+'"></span><h3>'+escape(meaning)+'</h3><p>계산에서 확인한 위치: '+escape(' · '.join(POSITION.get(p, p) for p in s['at']))+'. 이 조합만으로 성격이나 사건을 판단하지 않아요.</p></div>')
        return section('같이 나온 글자는 어떤 뜻일까','아래는 출생 글자를 짝지어 읽은 뜻이에요. 실제로 겪은 일을 확인한 기록은 아니에요.')+''.join(cards)+section('이번 고민에서 읽는 범위',LIMITS[ctx.concern])
    if cut_id in ('concern_face','axis'):
        from .mbti_reading import build as mbti
        row=mbti(ctx.f,getattr(ctx,'axis4',None),ctx.concern)
        if not row:return section('성격 유형은 선택 입력이에요','성격 유형을 입력하지 않아 이 비교는 하지 않았어요. 사주로 MBTI를 대신 정하지 않아요.')
        boundary_selected=ctx.action_source=='answers'
        if cut_id=='axis':
            return '<div class="mbti-reading">'+section('성격 유형과 사주를 구분해서 보기',row['code'],row['boundary'])+section('설명이 맞는지 확인할 질문',row['question'],ctx.review if boundary_selected else row['evidence'])+'</div>'
        return '<div class="mbti-reading">'+section(NAMES[ctx.concern]+'에서 설명을 전하는 방법',row['code'],row['boundary'])+section('대화 전에 생각해 볼 것',ctx.review if boundary_selected else row['dialogue'],ctx.action if boundary_selected else row['process'])+'</div>'
    if cut_id=='hindsight':return section('실제로 겪은 일과 비교하기',question(ctx))+section('확인할 방법','이 질문과 비슷한 경험이 있었는지 떠올려 보세요. 없었다면 맞지 않는 설명으로 남겨 두어도 돼요. 있었다면 당시 확인한 조건과 지금 달라진 조건을 비교해 보세요.')
    if cut_id=='counter':return section('설명이 맞지 않는다면',ctx.review)+section('실제 상황을 먼저 보세요','예시와 다른 경험을 했다고 해서 사주에 숨은 다른 이유가 있다고 단정하지 않아요. 맞지 않는 문장은 받아들이지 않아도 돼요.')
    if cut_id=='probe':
        from .probe import clean,spec
        answers=clean((getattr(ctx,'extra_input',{}).get('probe') or {}).get('answers'),ctx.f)
        rows=[]
        for item in spec(ctx.f)['items']:
            picked=next((o for o in item['options'] if o['id']==answers.get(item['id'])),None)
            if picked:rows.append(picked['label'])
        return section('직접 답한 내용',' · '.join(rows) or '아직 답하지 않았어요.')+section('답변을 읽는 기준','고른 답을 실제 경험으로 받아들여요. 사주 설명과 다르면 실제 답변을 우선해요.')+section('이번 고민과 함께 읽으면',meaning(ctx))+suggestion(ctx)
    if cut_id in ('topic','topic_ask','character_consultation'):
        return section('직접 알려 준 고민',selected(ctx) or '이 질문에는 아직 답하지 않았어요.')+section('이 답을 풀이에 반영하면',meaning(ctx),closing(ctx))+suggestion(ctx)
    if cut_id=='blood':return section('혈액형은 성격을 확인하는 근거가 아니에요','혈액형으로 성격이나 궁합, 건강을 판단하지 않아요. 실제로 말하거나 행동한 내용을 기준으로 살펴봐요.')+section('이번 고민에서 확인할 질문',question(ctx))
    if cut_id=='partner':
        from .extras import _partner_features
        p=_partner_features((getattr(ctx,'extra_input',{}) or {})['partner'])
        from .fortune_reading import calculate
        rows=calculate(ctx.f,'compatibility',ctx.f.year_num,partner=p)['rows']
        return ''.join(section(r['axis'],r['reading'],r.get('basis',''),r['action']) for r in rows)
    if cut_id=='body':
        from .visual import body_cut
        return body_cut(ctx.f,getattr(ctx,'extra_input',{}).get('body'))['html']
    if cut_id in ('image','cards','context','meet','face','scene'):
        from .extras import BUILDERS
        from .visual import scene_cut
        payload=getattr(ctx,'extra_input',{}).get(cut_id)
        if not payload:return None
        row=scene_cut(ctx.lens_id,payload) if cut_id=='scene' else BUILDERS[cut_id](ctx.f,payload)
        return section('직접 고른 내용',row['source'])+section('추가 선택의 사용 범위','이 선택은 대화를 시작하는 참고 내용이에요. 그림·외모만으로 성격이나 앞으로 생길 일을 판단하지 않아요.')+section('이번 고민과 함께 읽으면',meaning(ctx))+suggestion(ctx)
    return None


def source(cut_id,ctx):
    """Only evidence used by this edition; never a discarded portrait's claims."""
    from .lens_cuts import spec_of
    spec=spec_of(cut_id) if cut_id.startswith('lc_') else None
    if spec:return fact(spec['a']['axis'],ctx)+' '+fact(spec['b']['axis'],ctx)
    if cut_id in ('axis','concern_face'):
        return ('직접 입력한 성격 유형: '+ctx.axis4+'. 사주로 성격 유형을 계산하지 않았어요.' if getattr(ctx,'axis4',None) else '성격 유형을 입력하지 않아 비교하지 않았어요.')
    if cut_id=='chart':return fact('hour_known',ctx)
    if cut_id in ('portrait','spine','spine_depth','why','concern','concern_scale','lens_bridge','closing_cut','week','hope','counter'):
        return ctx.roles[ctx.primary].proof()
    if cut_id in ('spine_scene','daeun_now','daeun_map','concern_turn','hindsight'):return fact('daeun_phase',ctx)
    if cut_id in ('lack','yongsin'):return fact('yongsin' if cut_id=='yongsin' else 'weak_el',ctx)
    if cut_id=='solace':return fact('strength',ctx)
    if cut_id=='place':return fact('ilji_state',ctx)
    if cut_id in ('sinsal','helper'):return fact('sinsal_mark',ctx)
    if cut_id=='ancestor':return fact('year_ji',ctx)
    if cut_id in ('topic','topic_ask','character_consultation','probe','blood','image','cards','context','meet','face','body','scene'):
        return '직접 고른 추가 답변을 참고했어요. 생년월일에서 확인한 사실과 구분해 읽어 주세요.'
    return None
