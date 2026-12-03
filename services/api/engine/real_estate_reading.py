"""Housing-specific presentation of existing chart facts and selected answers.

No affordability, market price, contract validity or transaction date is
inferred from a birth chart. Examples are explicitly hypothetical.
"""
from .chart_synthesis import section, LABEL
from .reading_scenarios import OBJECTS, SCENES, GROUPS, particle

VERSION = 'housing-reading-v1'
TITLES = {
    'portrait': '부동산에서 먼저 볼 조건',
    'spine': '집의 조건과 비용을 함께 보면',
    'spine_depth': '이번 부동산 고민에서 먼저 확인할 것',
    'spine_scene': '부동산 결정 일정과 올해의 사주',
}

# An independently selected housing answer changes the evidence examined,
# even when the first question was skipped.
def focus(topic):
    topic = topic or {}
    return {'price': '재성', 'tax': '재성', 'contract': '관성',
            'family': '비겁', 'region': '식상', 'timing': '인성'}.get(topic.get('choice2'))


def subject(ctx):
    return OBJECTS['real_estate'][GROUPS.index(ctx.primary)]


def question(ctx):
    obj = subject(ctx)
    mode = ctx.roles[ctx.primary].mode
    return {
        'expressed_rooted': particle(obj, '을', '를') + ' 챙기면서 다른 집의 조건도 비교했소?',
        'expressed_only': particle(obj, '을', '를') + ' 정했는데, 실제로 확인한 자료도 있소?',
        'hidden_only': particle(obj, '을', '를') + ' 생각만 했소, 구체적으로 적어 보았소?',
        'absent': particle(obj, '은', '는') + ' 사주로 정할 수 없소. 실제 조건은 확인했소?',
    }[mode]


def action(ctx):
    return {
        '비겁': ('같이 결정할 부동산이라면 각자 낼 비용과 원하는 집의 조건을 따로 적어 비교하시오.',
                 '혼자 정할 집이라면 가족 갈등을 찾을 필요는 없소. 다른 사람의 의견보다 본인의 조건을 확인하시오.'),
        '식상': ('비교 중인 집 하나에 꼭 필요한 조건 세 가지와 실제로 확인한 내용을 나란히 적으시오.',
                 '집의 조건을 이미 확인했다면 더 알아보는 일보다 아직 결정하지 못한 비용이나 일정이 무엇인지 보시오.'),
        '재성': ('비교 중인 부동산 하나의 처음 드는 비용과 매달 드는 비용을 따로 적으시오. 주거 비용을 낸 뒤 남길 생활비도 함께 적으시오.',
                 '비용을 이미 확인했고 감당할 여유도 있다면 돈 때문에 망설인다고 정하지 않소. 집의 조건이나 계약 일정 중 남은 문제를 보시오.'),
        '관성': ('설명받은 부동산 계약 조건과 문서에 적힌 내용을 나란히 놓고, 서로 다른 부분 하나를 담당자에게 확인하시오.',
                 '계약 조건을 이미 확인했다면 서류 부족으로 몰지 않소. 비용과 이사 일정 중 아직 정하지 못한 것을 확인하시오.'),
        '인성': ('부동산 결정을 바꿀 만큼 모르는 조건 하나를 적고, 확인할 자료와 담당자를 정하시오.',
                 '같은 자료를 더 보아도 집의 선택이 달라지지 않는다면 정보 부족으로 정하지 않소. 필요한 비용과 결정 일정을 함께 보시오.'),
    }[ctx.primary]


def selected(ctx, slots=None):
    rows = [a for a in ctx.answers if slots is None or a['slot'] in slots]
    return ' · '.join('“' + a['label'] + '”' for a in rows)


def insight(ctx):
    row = ctx.roles[ctx.primary]
    obj = subject(ctx)
    cost, unsupported, unspoken, check = SCENES['real_estate'][GROUPS.index(ctx.primary)]
    example = {'expressed_rooted': cost, 'expressed_only': unsupported,
               'hidden_only': unspoken,
               'absent': '집의 비용이나 계약 조건을 사주 글자 수만 보고 결정하려는 경우요.'}[row.mode]
    placement = {'expressed_rooted': '윗글자와 아래 글자 속에 함께 보이오.',
                 'expressed_only': '윗글자에는 있지만 아래 글자 속에는 없소.',
                 'hidden_only': '윗글자에는 없고 아래 글자 속에만 있소.',
                 'absent': '확인한 윗글자와 아래 글자 속에는 없소.'}[row.mode]
    mechanism = (f'이 부동산 질문은 사주의 “{LABEL[ctx.primary]}”에 해당하는 글자를 보고 골랐소. '
                 + placement + f' 그래서 {particle(obj,"을","를")} 실제 자료와 대어 보자는 질문이오. '
                 '이 배치가 현재 자금이나 계약 상태를 알려 주는 것은 아니오.')
    scene = '예를 들어 ' + example + ' ' + check
    picked = selected(ctx)
    if picked:
        scene += ' 직접 고른 답은 ' + picked + '이오. 위 예시는 그 답만으로 겪었다고 단정한 일이 아니오.'
    headline = question(ctx)
    if ctx.revised:
        headline = '앞선 부동산 설명은 보류하오. 실제로 걸리는 집의 조건부터 다시 보겠소.'
        scene = '처음 든 부동산 예시를 그대의 경험으로 밀어붙이지 않겠소. 실제 비용·계약·이사 일정 중 무엇이 다른지 먼저 듣겠소.'
    return {'headline': headline, 'scene': scene, 'mechanism': mechanism,
            'proof': row.proof(), 'counter': ctx.review, 'action': ctx.action,
            'scene_source': 'feedback' if ctx.revised else 'answers' if picked else 'example'}


def timing(ctx):
    f = ctx.f
    annual = LABEL[ctx.synthesis['year_group']]
    body = section('부동산을 결정할 실제 일정',
                   '집을 옮기거나 거래할 날짜를 고민한다면, 현재 계약의 종료일과 필요한 돈이 준비되는 날짜를 먼저 나란히 보시오.')
    body += section(f'{f.year_num}년 사주에서 확인한 것',
                    f'올해 글자는 “{annual}”의 주제로 읽소. 집값이 오르거나 계약이 성사된다는 뜻은 아니오.')
    if f.daeun_started:
        d = f.daeun[f.daeun_now]
        body += section('현재 10년 구간',
                        f'{f.birth_year + int(d["start_age"])}년에 시작한 {d["gz"]} 구간이오. 이 시작 연도는 부동산 매수·매도 날짜가 아니오.')
    else:
        body += section('아직 시작되지 않은 구간', '첫 10년 운 이전이므로 현재 대운을 지어내어 집의 거래 시점으로 제시하지 않소.')
    return body


def introduction(ctx):
    picked = selected(ctx, (1, 2, 3))
    body = section('이번에는 부동산 고민을 보겠소',
                   picked + '을 고르셨소. 이 조건부터 확인하겠소.' if picked else
                   '집을 사거나 옮길 때는 원하는 조건과 계속 감당할 비용을 함께 보아야 하오. 아직 매수·매도·이사 중 어느 상황인지는 듣지 못했소.')
    body += section('사주에서 골라 본 질문', insight(ctx)['headline'])
    body += section('계산한 범위', '출생 시간을 포함한 네 기둥으로 읽었소.' if ctx.f.hour_known else
                    '출생 시간은 제외하고 확인한 세 기둥만 읽었소.')
    return body


def hook_segment(ctx, stage):
    r = insight(ctx)
    titles = {'portrait': TITLES['portrait'], 'topic': '직접 고른 부동산 상황',
              'specialist': '부동산을 결정할 때 걸리는 조건', '0': '집의 조건과 비용에서 걸리는 것',
              '1': '이 부동산 질문을 고른 이유', '2': '지금 확인할 부동산 조건 하나',
              '2.5': '부동산 일정과 사주의 시기', '3': '무료 부동산 풀이에서 이어 볼 것'}
    bodies = {'portrait': introduction(ctx),
              'topic': section('직접 알려 준 부동산 상황', selected(ctx, (1, 2, 3)) or '아직 거래 종류와 목적을 고르지 않았소.'),
              'specialist': section('직접 알려 준 판단의 어려움', selected(ctx, (4, 5))) + section('부동산 조건에 대어 보면', r['headline']),
              '0': section('먼저 확인할 질문', r['headline']) + section('부동산에서 비교할 예시', r['scene']),
              '1': section('집의 조건과 연결한 이유', r['mechanism']) + section('실제 상황과 다르다면', ctx.review),
              '2': section('부동산 결정 전에 한 가지', ctx.action) + section('확인한 뒤 다시 볼 것', ctx.review),
              '2.5': timing(ctx),
              '3': section('부동산 무료 핵심 풀이로 이어집니다', '집의 조건·비용·계약 중 지금 알려 준 고민과 연결해 더 살펴보겠소. 경험 확인에 답하지 않아도 이어 볼 수 있소.')}
    return {'label': titles[stage], 'html': bodies[stage], 'source': r['proof'],
            'question': '지금 부동산을 고민하는 상황과 가까운 설명이오?',
            'yes': '말씀하신 부동산 조건을 놓고 이어서 보겠소.',
            'no': '이 부동산 예시는 내려놓겠소. 실제 고민과 다른 조건을 억지로 맞추지 않겠소.'}
