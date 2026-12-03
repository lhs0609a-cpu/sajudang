"""Summary and share surfaces use exactly the report's decision plan."""
from . import rule_reading as r,rule_chapters,lens
from .constants import ELEMENT_OF_GAN
from .guard import enforce_deep

def build(chart,f,concern='love',axis4=None,lens_id='pungun',display_name='',topic=None):
    from .summary import rarity_bit
    from .rule_speech import render
    from .character_speech import VERSION as SPEECH_VERSION
    p=r.analyze(f,lens_id,concern,topic)
    from .counselor_focus import select as counselor_focus
    focus=counselor_focus(p)
    headline=focus['answer'] if focus else r.conclusion(p)
    next_check=focus['route']['first_check'] if focus else r.question(p)
    sections=[dict(id='pillars',title='계산에 사용한 출생 글자',source=r.scope(p),html=rule_chapters.chart(f)),
        dict(id='decision',title=r.NAMES[concern]+'에서 먼저 볼 것',source=r.proof(p),html=r.core(p)),
        dict(id='timing',title='현재와 다음 대운',source=str(f.year_num)+'년 기준',html=r.periods(p)),
        dict(id='action',title='상담자의 추가 관점',source=p.term(p.lens_group),html=r.detail(p,'character'))]
    for row in sections:
        for key in ('html','source'):row[key]=render(row[key],lens_id,concern,f.sex,display_name)
    return enforce_deep(dict(speech_version=SPEECH_VERSION,name=display_name or None,lens=lens.public(lens_id),concern=concern,
        day_gan=f.day_gan,ilgan_name='태어난 날의 윗글자',element=ELEMENT_OF_GAN[f.day_gan],
        headline=render(headline,lens_id),name_word=r.NAMES[concern]+'에서 먼저 볼 조건',rarity=rarity_bit(f,'full'),
        three_lines=[render(text,lens_id) for text in (headline,'이번 해석에서 선택한 기준: '+p.operation+'.',next_check)],strength=f.strength,flow=f.flow,weak_el=f.weak_el,
        yongsin=f.yongsin,pillars=f.pillars,hour_known=f.hour_known,sections=sections,
        sinsal=[{k:s[k] for k in ('key','name','hanja','kind','at')} for s in f.sinsal],caveats=[r.scope(p)],
        interpretation=r.audit(p)))
