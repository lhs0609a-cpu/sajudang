"""Additional products use the same exact calendar and natal evidence as reports."""
from datetime import date, timezone
from zoneinfo import ZoneInfo
from .calendar import day_ganji, year_ganji
from .constants import GAN, JI, OHO, HAP, CHUNG, TEN_GOD_GROUP, ten_god
from .solar_terms import jie_terms, current_jie, saju_year_of, term_name
from .rule_reading import RuleContext as ReadingContext
from .chart_synthesis import contact_text, POSITION
from .reading_insight import ROLE_LIFE
from .guard import enforce_deep
from .plain_reading import text as plain

KST=ZoneInfo('Asia/Seoul')


def local(instant):
    return instant.replace(tzinfo=timezone.utc).astimezone(KST)


def period_row(ctx,gz):
    from . import rule_reading as r
    p=r.analyze(ctx.f,ctx.lens_id,ctx.concern,ctx.topic,incoming=gz)
    period=p.facts['period.requested']['value']
    return dict(gz=gz,ten_god=period['ten_god'],reading=r.period_interpretation(p,'period.requested'),
        explanation=r.proof(p,period['group']),basis=f'{ctx.f.day_gan} 일간 ↔ {gz} · '+r.scope(p),
        contacts=' · '.join(x['position']+' '+x['branch']+' '+x['relation'] for x in period['contacts']),
        question=r.question(p),action=r.application(p),interpretation=r.audit(p))


def compatibility_rows(f,partner,full=False):
    from . import rule_reading as r
    plans=[r.analyze(person,'wolha','love') for person in (f,partner)]
    gods=[ten_god(partner.day_gan,f.day_gan),ten_god(f.day_gan,partner.day_gan)]
    rows=[dict(axis='양방향 일간 관계',
        reading=f'내 일간 {f.day_gan}에서 상대의 {partner.day_gan}은 {gods[0]}, 상대의 일간에서 나는 {gods[1]}입니다.',
        basis='각 사람의 일간을 기준으로 각각 계산한 결과입니다.',
        action='이 관계는 상대의 마음이나 동의를 알려 주는 값이 아닙니다.')]
    groups=r.GROUPS if full else ('식상','관성','인성')
    for group in groups:
        a,b=[p.facts['role.'+group]['value'] for p in plans]
        difference=[]
        for label,key in (('천간 위치','stems'),('지장간 위치','roots'),('본기 뿌리','main_roots')):
            difference.append(f'{label}: 나 {len(a[key])}곳 · 상대 {len(b[key])}곳')
        rows.append(dict(axis=plans[0].term(group)+' · '+group,
            reading=f'나는 {r.MODE_WORD[a["mode"]]} 배치이고, 상대는 {r.MODE_WORD[b["mode"]]} 배치입니다. '+
                ('두 사람의 배치 방식이 같아 이 항목으로 차이를 주장하지 않습니다.' if a['mode']==b['mode'] else
                 '두 사람의 배치 방식이 달라 같은 역할을 어떻게 드러내는지 비교할 항목으로 선택했습니다.'),
            basis=' / '.join(difference),
            action=f'{plans[0].term(group)}에 관한 실제 기대가 같은지는 두 사람이 직접 밝힌 답으로 확인합니다.'))
    contacts=[]
    for a in f.pillars:
        for b in partner.pillars:
            kind='충' if CHUNG[a['ji']]==b['ji'] else '육합' if HAP[a['ji']]==b['ji'] else '반복' if a['ji']==b['ji'] else None
            if kind:contacts.append(f'나 {a["label"]} {a["ji"]} ↔ 상대 {b["label"]} {b["ji"]}: {kind}')
    rows.append(dict(axis='두 명식의 지지 비교',reading=' / '.join(contacts) or '직접적인 육합·충·동일 지지의 반복은 없습니다.',
        basis=f'입력된 {len(f.pillars)}개 × {len(partner.pillars)}개 지지를 모두 비교했습니다.',
        action='성립한 조합을 표시한 결과이며 궁합의 성공률로 합산하지 않습니다.'))
    return rows


def calculate(f,pid,year,month=None,partner=None,dates=()):
    ctx=ReadingContext(f,'sigye','dir')
    note='계산한 글자를 생활의 질문으로 읽습니다. 사건 발생이나 선택의 성공을 보장하는 결과는 아닙니다.'
    if pid=='daeun_deep':
        rows=[dict(period_row(ctx,d['gz']),age=d['start_age'],
                   state='현재' if f.daeun_started and d['start_age']<=f.age<d['start_age']+10 else '지나온 시기' if f.age>=d['start_age']+10 else '앞으로의 시기') for d in f.daeun]
        title='10년 단위 자세한 해석'
    elif pid=='annual_flow':
        rows=[dict(period_row(ctx,''.join(year_ganji(y))),year=y) for y in range(year,min(year+5,2101))]
        title='해마다 달라지는 사주 해석'
        note+=' 각 해는 양력 1월 1일이 아닌 입춘부터 읽는 사주 연도입니다.'
        if year>2096:
            note+=' 지원 범위인 2100년까지 표시했습니다.'
    elif pid=='monthly_calendar':
        rows=[]
        boundaries=sorted(jie_terms(year-1)+jie_terms(year),key=lambda x:x[1])
        for index,(idx,instant) in enumerate(boundaries):
            start=local(instant)
            if start.year!=year:
                continue
            sy=saju_year_of(instant)
            yg=year_ganji(sy)[0]
            ji=current_jie(instant)[2]
            gan=GAN[(GAN.index(OHO[yg])+(JI.index(ji)-JI.index('寅'))%12)%10]
            finish=local(boundaries[index+1][1]) if index+1<len(boundaries) else None
            rows.append(dict(period_row(ctx,gan+ji),month=start.month,
                             start=start.isoformat(),end=finish.isoformat() if finish else None,
                             term=term_name(idx)))
        title='절기 기준 월별 풀이'
        note+=' 각 행은 발표되는 천문 절입 시각을 한국 시각으로 표시한 구간입니다. 출생지 경도를 보정하는 출생 명식의 경계와는 구분합니다. 양력 월 전체를 좋고 나쁜 달로 나누지 않습니다.'
    elif pid in ('compatibility','couple_compatibility'):
        if partner is None:
            raise ValueError('상대방 명식이 필요합니다.')
        p=partner
        rows=compatibility_rows(f,partner,pid=='couple_compatibility')
        title='두 사람의 조건을 비교하는 궁합'
        if not f.hour_known or not p.hour_known:
            note+=' 출생 시간을 모르는 사람의 시간 글자는 계산에서 제외했습니다.'
    elif pid=='taekil':
        rows=[]
        for value in dates:
            try:
                day=date.fromisoformat(value)
            except ValueError:
                raise ValueError('날짜 후보는 YYYY-MM-DD 형식의 실제 날짜로 입력하세요.')
            if not 1900<=day.year<=2100:
                raise ValueError('날짜 후보는 1900년부터 2100년까지 지원합니다.')
            rows.append(dict(period_row(ctx,''.join(day_ganji(day))),date=value))
        if not rows:
            raise ValueError('비교할 날짜 후보를 하나 이상 입력하세요.')
        title='날짜 후보의 글자 관계 비교'
        note+=' 후보는 입력한 순서입니다. 요일이나 월만으로 점수와 순위를 만들지 않습니다. 실제 참석 가능 시간·준비·비용을 함께 확인하세요.'
    else:
        raise ValueError('이 분석 종류는 지원하지 않습니다.')
    from .character_speech import VERSION as SPEECH_VERSION
    return enforce_deep({'product_id':pid,'title':title,'rows':rows,'note':note,
        'version':'rule-fortune-v1','speech_version':SPEECH_VERSION})
