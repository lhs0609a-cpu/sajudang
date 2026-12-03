"""Distinct chapter responsibilities over a single, auditable reading context."""
from .chart_synthesis import section, position_text, contact_text, support_text, LABEL, POSITION, AREA
from .reading_context import ROLE_QUESTION
from .constants import TEN_GOD_GROUP
from .guard import enforce
from html import escape

TITLES = {
    'chart':'계산한 출생 글자와 입력 확인',
    'portrait':'일할 때의 나와 가까운 사람 앞의 나',
    'spine':'이번 고민에서 먼저 나누어 볼 것',
    'place':'가까워질수록 기대가 달라지는 이유',
    'concern':'지금 고른 고민과 사주를 연결하면',
    'concern_scale':'내가 맡은 일과 필요한 도움을 나누면',
    'concern_pattern':'더 설명할 일과 약속을 바꿀 일',
    'concern_turn':'지금 이어갈 일과 다음에 준비할 일',
    'daeun_map':'지난 시기와 앞으로의 시기를 비교하면',
    'helper':'누구에게 어떤 도움을 받을까',
    'ancestor':'가족과 주변 사람이 바라는 것',
    'hope':'지금 할 수 있는 일',
    'solace':'풀이가 맞지 않으면 어떻게 할까',
    'week':'풀이를 읽은 뒤 참고할 방법',
    'closing_cut':'이번 풀이에서 가져갈 것',
}


def _wrap(body):
    return '<div class="personal-reading chart-synthesis reading-chapter">'+enforce(body,{'cut':'reading-chapter'})+'</div>'


def role_section(ctx,group,title=None):
    return section(title or LABEL[group]+'의 위치',ctx.roles[group].proof(),*ctx.role_interpretation(group))


def _period(ctx,d):
    f=ctx.f
    start=f.birth_year+int(d['start_age'])
    status='현재' if ctx.f.daeun_started and d['start_age']<=f.age<d['start_age']+10 else '지나온 구간' if f.age>=d['start_age']+10 else '앞으로의 구간'
    meaning,hits=ctx.timing(d)
    from .pungun_timing import EASY
    body=section(f'{start}년부터 · {status}',f'시작 연 나이 {d["start_age"]}살, {d["gz"]}. 이 기간의 글자에는 “{EASY[d["ten_god"]][0]}”이라는 뜻을 붙였소.',*meaning)
    examples={
        '비겁':'함께할 사람이 늘어난다면, 내 결정과 공동 결정을 어디까지 나눌지 먼저 정하시오.',
        '식상':'아이디어를 보여 줄 기회가 생긴다면, 완벽하게 다듬기 전에 누구에게 어떤 답을 받을지 정하시오.',
        '재성':'돈이나 일을 주고받는 제안이 생긴다면, 금액과 함께 시간·비용·추가 요청의 범위도 확인하시오.',
        '관성':'새 책임을 맡는다면, 마감뿐 아니라 우선순위를 바꿀 권한과 도움도 확인하시오.',
        '인성':'배우거나 도움받을 기회가 생긴다면, 배운 것을 언제 어디에 써볼지 함께 정하시오.',
    }
    from .concern_reading import action
    from .reading_intent import suggestion
    body+=suggestion(ctx)
    if hits:
        body+=section('태어난 구성과 만나는 생활 영역',*contact_text(hits,'이 구간'))
    else:
        body+=section('글자의 직접 짝', '이 기간의 글자와 태어난 글자를 비교했소. 서로 부딪히는 짝, 서로 이어지는 짝, 똑같이 반복되는 글자는 없소. 실제 생활에 변화가 없다는 뜻은 아니오.')
    return body


def build(cut_id,ctx):
    if cut_id not in TITLES:
        return None
    f,s=ctx.f,ctx.synthesis
    a,b=ctx.primary,ctx.secondary
    if cut_id=='chart':
        body=section('풀이에 사용한 범위','태어난 시간을 포함해 네 기둥을 계산했소.' if f.hour_known else
                     '태어난 시간을 몰라 세 기둥만 계산했소. 시간의 글자를 임의로 넣지 않았소.')
        body+='<table class="reading-chart"><caption>입력한 출생 정보로 계산한 글자</caption><thead><tr>'
        body+=''.join('<th scope="col">'+escape(POSITION[p['label']])+'</th>' for p in f.pillars)
        body+='</tr></thead><tbody><tr>'+''.join('<td>'+escape(p['gan'])+'</td>' for p in f.pillars)
        body+='</tr><tr>'+''.join('<td>'+escape(p['ji'])+'</td>' for p in f.pillars)+'</tr></tbody></table>'
        correction=f.correction
        if f.hour_known:
            body+=section('계산에 사용한 시간',
                f'{correction["city"]}에서 태어났다고 입력했소. 입력한 시간은 {correction["before"]}, 계산에 쓴 시간은 {correction["after"]}요.',
                '시계를 한 시간 앞당겨 쓰던 제도를 계산에 반영했소.' if correction['dst'] else '시계를 한 시간 앞당겨 쓰던 제도의 적용 날짜는 아니오.')
        else:
            body+=section('시간을 모를 때','태어난 시간을 알려 주지 않았으므로 시간의 두 글자는 계산하지 않았소.')
        if ctx.scope()[1:]:
            body+=section('다르게 읽힐 수 있는 조건',*ctx.scope()[1:])
        # This chapter contains only calculated input facts. Personality prose
        # in the archived chart must not silently become the first diagnosis.
    elif cut_id=='spine':
        body=section('이번 고민을 읽는 출발점',ctx.specialist['verdict'],ctx.role_interpretation(a)[0])
        body+=section('확인한 근거',ctx.roles[a].proof())
    elif cut_id=='portrait':
        body=section('사회에서 맡는 역할과 가까운 생활',*position_text(s))
        outside=TEN_GOD_GROUP[s['month_role']]
        inside=TEN_GOD_GROUP[s['private_role']]
        body+=section('위치까지 확인하면',ctx.roles[outside].proof(),ctx.role_interpretation(outside)[0])
        if inside!=outside:
            body+=section('가까운 생활에서는',ctx.role_interpretation(inside)[0])
        body+=section('한 가지 성격으로 정하지 않는 이유','같은 글자도 환경에 따라 쓰임이 달라질 수 있소. 밖에서 맡는 역할을 그대로 내 모든 모습이라고 정하지 않소.')
    elif cut_id=='place':
        pairs=[p for p in s['natal_contacts'] if '일주' in (p['left'],p['right'])]
        if pairs:
            body=''
            for p in pairs:
                other=p['right'] if p['left']=='일주' else p['left']
                body+=section('가까운 관계와 '+AREA[other],
                    f'{POSITION[p["left"]]}와 {POSITION[p["right"]]}의 아래 글자가 '+('서로 맞서는 짝이오.' if p['kind']=='clash' else '서로 묶이는 짝이오.'),
                    ('두 영역의 요구가 다를 때 무엇을 우선하고 무엇을 조정할지 살피오.' if p['kind']=='clash' else '같이 움직일 수 있는 조건을 살피되, 각자 동의한 범위를 먼저 확인하오.'))
        else:
            body=section('가까운 자리에서 확인한 관계','태어난 날의 아래 글자를 다른 글자와 비교했소. 서로 부딪히거나 이어지는 것으로 정해진 짝은 없소. 실제로 다툼이 없거나 가까운 사람이 없다는 뜻은 아니오.')
        body+=section('가까운 생활의 기본 역할',*position_text(s)[1:])
    elif cut_id=='concern':
        from .personal_reading import EXAMPLES
        picked=[x['label'] for x in ctx.answers if x['slot']<=3]
        body=section('지금 알려 준 고민',(' · '.join(picked)+'라고 답했소. 이 부분은 직접 알려 준 상황이오.' if picked else '아직 구체적인 상황을 듣기 전이오. 아래 질문이 실제 고민과 가까운지 비교하시오.'))
        body+=section('이 고민에서 먼저 비교할 상황',EXAMPLES[ctx.concern][a])
        from .concern_reading import question
        body+=section('실제로 확인할 질문',question(ctx,a))
    elif cut_id=='concern_scale':
        from .interpretation_plan import depth
        body=depth(ctx)+role_section(ctx,b,'함께 살필 다른 특징')
        from .reading_scenarios import SCENES, GROUPS
        body+=section('실제로 답을 가르는 두 질문',
                      SCENES[ctx.concern][GROUPS.index(a)][3],
                      SCENES[ctx.concern][GROUPS.index(b)][3])
        body+=section('같은 개수라도 다른 이유','책상 위와 서랍 속처럼 드러난 위치를 나누어 보오. 기본 집계가 같아도 바로 표현한 일인지 혼자 품었던 일인지 확인할 질문이 달라지오.')
    elif cut_id=='concern_pattern':
        from .reading_insight import decision_chapter
        body=decision_chapter(ctx)
    elif cut_id=='concern_turn':
        current=f.daeun[f.daeun_now] if f.daeun_started else None
        following=next((d for d in f.daeun if d['start_age']>f.age),None)
        if current:
            body=_period(ctx,current)
        else:
            body=section('지금의 범위','첫 10년 운에 들어가기 전이므로 태어난 구성과 올해를 먼저 보오.')
        if following:
            body+=_period(ctx,following)
            body+=section('지금부터 준비할 조건','달력의 다음 장처럼 아직 오지 않은 구간이오. 불안하더라도 현재의 결과로 앞당겨 읽지 마시오. 새로 필요한 경험이나 정보는 실제 여건 안에서 확인하오.')
    elif cut_id=='daeun_map':
        body=section('이 표를 읽는 기준','표시한 해는 시작 연 나이를 출생 연도에 더한 구간 기준이오. 정확한 사건 날짜나 결과를 뜻하지 않소.')
        # Existing Features includes the real current and next rows for older
        # readers; no fixed last-decade fallback or fabricated extension.
        body+=''.join(_period(ctx,d) for d in f.daeun)
    elif cut_id=='helper':
        if f.helpers:
            body=section('명식에서 확인한 도움의 상징',*[
                f'{h["pillar"]}에 {h["sinsal"]} 표시가 있소. {h["who"]}을 통해 도움을 생각해 보는 전통 해석이오.' for h in f.helpers])
        else:
            body=section('이번 계산에서 확인한 범위','이 계산에서 도움의 별칭은 잡히지 않았소. 도와줄 사람이 없다는 뜻은 아니오.')
        body+=role_section(ctx,'인성','배움과 도움의 실제 배치')
        body+=section('사람 대신 조건을 확인하오','상징이 특정 인물의 도움을 보장하지는 않소. 필요한 정보·시간·권한 중 실제로 받을 수 있는 것을 구분하오.')
    elif cut_id=='ancestor':
        from .pungun_timing import EASY
        p=next(p for p in f.pillars if p['label']=='년주')
        from .constants import ten_god,HIDDEN
        stem=ten_god(p['gan'],f.day_gan); root=ten_god(HIDDEN[p['ji']][0][0],f.day_gan)
        body=section('주변 기대를 살피는 태어난 해의 글자',f'{p["gz"]}의 윗글자는 “{EASY[stem][0]}”, 아래 글자의 중심 성분은 “{EASY[root][0]}”의 뜻으로 읽소.')
        body+=section('두 역할의 관계',('두 역할이 같아 익숙한 기대가 여러 방식으로 나타나는지 살피오.' if stem==root else
                     '두 역할이 달라 주변에서 요구받는 것과 생활을 받치는 조건을 따로 살피오.'))
        body+=section('여기서 알 수 없는 것','이 배치로 집안 형편이나 부모의 행동, 상속을 확인할 수는 없소. 실제로 받은 도움과 스스로 선택할 몫을 나눠 보는 데 쓰시오.')
    elif cut_id=='hope':
        available=[r for r in ctx.roles.values() if r.stems and r.roots]
        row=next((r for r in available if r.group in (a,b)), available[0] if available else max(ctx.roles.values(),key=lambda r:r.counted))
        body=section('이미 확인한 조건',row.proof(),ctx.role_interpretation(row.group)[0])
        from .concern_reading import question
        body+=section('이번 고민에서 확인할 질문',question(ctx,row.group))
    elif cut_id=='solace':
        body=section('나를 탓하기 전에 구분할 것',*support_text(f,s))
        body+=section('계산이 대신 말할 수 없는 것','글자의 비중은 저울처럼 계산한 몫을 보여 줄 뿐, 잘못을 매기는 점수는 아니오. 조건이 맞지 않아 지쳤던 일을 모두 그대의 성격 탓으로 돌리지 않아도 되오.')
    elif cut_id=='week':
        from .reading_intent import closing,suggestion
        body=section('읽는 데서 마쳐도 되오',closing(ctx))+suggestion(ctx)
        body+=section('제안이 나온 곳',{'answers':'직접 고른 상황을 우선한 제안이오.',
            'feedback':'앞선 해석과 다르다고 알려 준 답을 반영했소. 처음 결론을 다시 확인하는 숙제는 내지 않소.',
            'chart':'사주에서 읽은 조건을 실제 생활에 대어 보는 제안이오. 겪지 않은 일을 있다고 가정하지 않소.'}[ctx.action_source])
    else: # closing_cut
        from .reading_scenarios import particle
        body=section('이번 풀이에서 남길 기준',particle(ctx.specialist['focus'],'을','를')+' '+LABEL[a]+'의 배치와 함께 살폈소.')
        body+=section('맞지 않을 때의 기준',ctx.review)
        body+=section('다음에 달라질 수 있는 정보',*ctx.scope())
    return _wrap(body)
