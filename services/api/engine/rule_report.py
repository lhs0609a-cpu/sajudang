"""Public report assembly. All interpretation comes from the rule engine.

The old report functions are retained for migration tools, never used to build
this payload. Prices, entitlement floors and input validation retain their
existing contracts; a locked row never includes its body or decision trace.
"""
from hashlib import sha256
from html import escape,unescape
import re
from . import rule_reading as r, rule_chapters as chapters, lens, topic as topics
from .reading_context import validated_topic,answers
from .guard import enforce_deep

# Product chapter metadata only: no interpretation is stored here.
CATALOG=(
 ('chart','계산한 사주',0),('spine_depth','고민에 대한 핵심 해석',0),
 ('spine_scene','현재와 다음 대운',0),('lens_bridge','상담자의 추가 관점',0),
 ('concern_scale','내 고민을 다섯 방향에서 분석하면',0),('concern_pattern','첫 답변 이후의 선택과 대응',1),
 ('concern_turn','올해의 기회와 조정할 조건',0),('lack','오행 분포의 차이',1),
 ('place','원국의 자리 사이 관계',1),
 ('daeun_now','현재 대운과 원국의 관계',1),('yongsin','보완 오행의 계산 근거',1),
 ('daeun_map','나이와 생활 단계별 대운 비교',2),('sinsal','계산된 신살과 위치',1),
 ('ancestor','년주의 배치',1),('axis','내가 편한 방식과 실제 선택 비교',2),
 ('hindsight','지나온 경험에서 가져올 것과 바꿀 것',2),('counter','해봤는데 해결되지 않을 때의 재판단',2),
)

# Reuse existing dedicated chapters instead of selling their axes twice.
COVERED_AXES={
 'concern_scale':('concern',), 'lack':('weak_el',),
 'yongsin':('yongsin','strong_el','gap_band','flow'),
 'place':('ilji_state',), 'ancestor':('year_ji',),
 'daeun_now':('daeun_ten_god','next_daeun_tg'), 'sinsal':('sinsal_mark',),
}


def preview_text(body,chapter):
    """Quote the actual reading, including character-specific and extra chapters."""
    first=None
    if chapter=='concern_pattern':
        first=re.search(r'<p data-(?:counselor|self)-paid-preview>(.*?)</p>',body,re.S)
        if first is None:
            first=re.search(r'<h3>살려야 할 강점</h3>\s*<p>(.*?)</p>',body,re.S)
    if first is None:
        first=re.search(r'<p\b[^>]*>(.*?)</p>',body,re.S)
    text=unescape(re.sub('<[^>]*>','',first.group(1) if first else body)).strip()
    if chapter=='concern_pattern' and len(text)<=220:
        return text
    sentence=re.split(r'(?<=[.!?。])\s+',text,maxsplit=1)[0]
    if len(sentence)<=220:
        return sentence
    return sentence[:220].rsplit(' ',1)[0]


def build(f,chart_id,lens_id,tier,concern,axis4=None,extras=None,name=''):
    from .report import TIER_LEVEL,rungs_at,report_id,fold_of,_BAD_TAIL
    from .lens_cuts import _table
    from .character_speech import VERSION as SPEECH_VERSION
    from .rule_speech import render as speech
    from . import rule_consultation as consultation
    from . import extras as extra,pattern,probe,character_consultation
    if tier not in TIER_LEVEL:raise ValueError('모르는 tier: '+tier)
    effective=lens.concern_for(lens_id,concern)
    extras=extras or {}
    if effective!=concern:extras={k:v for k,v in extras.items() if k not in ('topic','probe')}
    concern=effective
    topic=validated_topic(concern,lens_id,extras.get('topic'))
    revised=bool(probe.turn_key(f,extras.get('probe')))
    p=r.analyze(f,lens_id,concern,topic,revised=revised)
    from .mbti_reading import valid as valid_mbti
    p.packet['self_mbti']=valid_mbti(axis4)
    p.packet['self_response']=extras.get('self_knowledge')
    whole_self=lens_id=='pungun' and not revised and not r.boundary_action(p)
    from .concern_reading import ANGLES,EXPERIENCE_CHECK,subject
    from .reading_context import ReadingContext
    reading_subject=subject(ReadingContext(f,lens_id,concern,topic))
    self_item=None
    if whole_self:
        from .self_knowledge import build as self_reading
        self_item=self_reading(p)
    price=int(lens.public(lens_id).get('price') or 0)
    sells=price>0
    single_chapters=rungs_at(price)
    opened=single_chapters if tier=='one' else set()
    level=TIER_LEVEL[tier]
    catalogue=[(*row,None) for row in CATALOG]
    for spec in _table()['cuts'].get(lens_id,[]):
        catalogue.append((spec['id'],spec['title'],int(spec.get('min_level',1)),spec))
    catalogue.extend((('solace','놓치지 말아야 할 근거',0,None),('closing_cut','풀이를 덮으며',0,None)))
    cuts=[];locked=[]
    shown_axes={}
    shown_bodies=set()
    for cid,title,floor,spec in catalogue:
        if whole_self and floor==0 and cid not in ('chart','spine_depth'):continue
        if whole_self and cid=='spine_depth':title='내 마음과 반복되는 반응을 이해하는 풀이'
        if cid=='axis' and not axis4:continue
        from .rule_depth import axis_identity
        for key in COVERED_AXES.get(cid,()):
            identity=axis_identity(key)
            shown_axes[identity]=min(floor,shown_axes.get(identity,99))
        if spec:
            from .rule_depth import AXIS_LABELS,axis_identity
            keys=list(dict.fromkeys(spec[k]['axis'] for k in ('a','b','c') if spec.get(k)))
            keys=[key for key in keys if shown_axes.get(axis_identity(key),99)>floor]
            if not keys:continue
            spec={**spec,'reading_axes':keys}
            for key in keys:shown_axes[axis_identity(key)]=min(floor,shown_axes.get(axis_identity(key),99))
            title=' · '.join(dict.fromkeys(AXIS_LABELS[key] for key in keys))+' 비교'
        replacement=None
        if self_item:
            from .self_knowledge_paid import chapter as confirmed_chapter
            replacement=confirmed_chapter(p,self_item,cid)
        body=replacement if replacement is not None else speech(chapters.render(cid,f,p,axis4,spec),lens_id,concern,f.sex,name)
        if replacement is not None and cid=='concern_pattern':
            from .paid_natal_depth import build as natal_depth
            depth = natal_depth(p)
            title='내 답에서 이어지는 더 깊은 자기이해'
            if depth:
                # Keep the answer promised in the preview first. Readers can inspect
                # the placements separately from their self-reported experience.
                placements = ''.join(
                    '<dt>'+escape(row['label'])+'</dt><dd>'+escape(row['text'])+'</dd>'
                    for row in depth['placements']
                )
                body += ('<details class="reading-evidence"><summary>이 선택을 내 사주와 대조하기</summary>'
                         + r.section(depth['title'], depth['link'], depth['check'])
                         + '<dl>'+placements+'</dl>'+r.section('출생 정보로 확인한 범위',r.scope(p))+'</details>')
        if not revised and not r.boundary_action(p) and cid in ('lack','daeun_now','closing_cut'):
            from .counselor_focus import SESSIONS
            voice=SESSIONS.get(lens_id,{}).get(concern)
            if voice:
                if cid=='lack':
                    body=r.section(voice['challenge'])+body
                elif cid=='daeun_now':
                    body=body+r.section('달력에서 확인해 볼 일',voice['review'])
                else:
                    body=('<details><summary>풀이의 범위</summary>'+body+'</details>'
                          +r.section(voice['reflect']))
        if cid=='chart':
            body+=r.section('이번에 고른 고민을 읽는 관점',reading_subject+' · '+ANGLES[lens_id])
            if not revised and not r.boundary_action(p):
                body+=r.section('내 경험에 비춰 볼 질문',EXPERIENCE_CHECK[concern])
        signature=re.sub(r'<h[23]>.*?</h[23]>','',body)
        if floor and signature in shown_bodies:continue
        shown_bodies.add(signature)
        source=(r.proof(p,p.target) if cid=='spine_depth' else
                f'{f.day_gan} 일간 · '+', '.join(x['gz'] for x in f.pillars)+' · '+str(f.year_num)+'년 기준')
        source=speech(source,lens_id,concern,f.sex,name)
        if floor<=level or cid in opened:
            if cid=='concern_pattern':
                from .counselor_focus import worked_session
                body+=worked_session(p)
            cuts.append(dict(id=cid,title=title,reader_title=title,source=escape(source),html=body,reader_html=body,
                statement_id=r.VERSION+':'+cid+':'+sha256((p.packet['fingerprint']+body).encode()).hexdigest()[:20],fold=fold_of(cid)))
        elif sells:
            from .rule_journey import paid_pitch
            pitch=paid_pitch(p,cid)
            if self_item and cid=='concern_pattern':
                from .self_knowledge_paid import offer as self_offer
                question,deliverable,_=self_offer(p,self_item)
                pitch=(question,deliverable)
            sample=preview_text(body,cid)
            locked.append(dict(id=cid,title=title,reader_title=title,source=escape(source),teaser=escape(sample),
                reader_teaser='<p>'+escape(sample)+'</p>',chars=len(unescape(re.sub('<[^>]*>','',body))),
                included_in_subscription=floor<=TIER_LEVEL['sub'],
                need_tier='one' if floor==1 or cid in single_chapters else 'all',reader_question=pitch[0] if pitch else title+'에서는 무엇이 달라질까?',
                reader_deliverable=pitch[1] if pitch else title))
    need=lens.required_input(lens_id) or pattern.asks_for(f,concern)
    extra_error=None
    from .rule_extras import build as extra_reading
    for kind in dict.fromkeys([need,'scene']):
        try:
            row=extra_reading(f,p,kind,extras.get(kind),lens_id)
            if not row:continue
            body=speech(row['html'],lens_id,concern,f.sex,name)
            if row['min_level']<=level:
                cuts.append(dict(id=row['id'],title=row['title'],reader_title=row['title'],source=escape(r.scope(p)),
                    html=body,reader_html=body,statement_id=r.VERSION+':extra:'+p.packet['fingerprint'][:20],fold='lens'))
            elif sells:
                sample=escape(preview_text(body,row['id']))
                locked.append(dict(id=row['id'],title=row['title'],reader_title=row['title'],source='',teaser=sample,
                    reader_teaser='<p>'+sample+'</p>',chars=len(unescape(re.sub('<[^>]*>','',body))),
                    included_in_subscription=row['min_level']<=TIER_LEVEL['sub'],need_tier='one'))
        except (extra.ExtraInputError,extra.visual.VisualInputError) as exc:extra_error=str(exc)
    input_answers=answers(concern,lens_id,topic)
    if input_answers:
        selected=r.section('직접 고른 세부 고민',*(x['label'] for x in input_answers))
        cuts.insert(1,dict(id='topic_ask',title='이번에 선택한 상황',reader_title='이번에 선택한 상황',
            source='직접 선택한 정보 · 사주에서 추측한 경험이 아닙니다.',html=selected,reader_html=selected,
            statement_id=r.VERSION+':topic:'+p.packet['fingerprint'][:20],fold='ledger'))
    resting='user_requests_rest' in p.packet['boundaries']
    practice=dict(id=r.VERSION+':'+p.packet['fingerprint'][:16],title='이 결론을 실제 상황에 적용할 때',
        scene=r.conclusion(p),decision=r.conclusion(p),focus=consultation.focus(p),action=consultation.action(p),example='',
        review=consultation.counter(p),trap='',steps=[consultation.action(p)],source_kind='traditional_interpretation',
        source='사주 근거에서 선택한 해석을 실제 상황과 비교하는 질문입니다.',suggestion_available=not resting and not revised)
    if resting:practice.update(action='쉬겠다는 선택을 우선합니다. 지금 실행할 과제는 없습니다.',example='',steps=[])
    if r.boundary_action(p):practice.update(action=r.boundary_action(p),source_kind='selected_answers',steps=[])
    for key in ('scene','decision','focus','action','example','review','trap'):
        practice[key]=speech(practice[key],lens_id,concern,f.sex,name)
    practice['steps']=[speech(step,lens_id,concern,f.sex,name) for step in practice['steps']]
    basis=dict(version=r.VERSION,title='이번 풀이에 반영한 정보',birth='태어난 연·월·일'+('·시간 · 여덟 글자' if f.hour_known else ' · 여섯 글자 · 시간 제외'),
        timing=f'{f.year_num}년 · '+('현재·다음 대운' if f.daeun_started else '첫 대운 이전'),
        answers=[x['label'] for x in input_answers],input_answers=input_answers,perspective=p.term(p.lens_group),
        evidence=r.proof(p),role_evidence=[r.proof(p,g) for g in dict.fromkeys((p.target,p.source,p.lens_group))],
        limitations=[r.scope(p)],action_source='계산 근거와 직접 고른 상황',scope=r.scope(p),
        interpretation=r.audit(p))
    if lens_id=='pungun' and not revised:
        from . import personal_portrait as portrait
        q=portrait.select(p);a=portrait.application(p,q)
        basis['interpretation']['personal_portrait']=portrait.audit(p,q)
        practice.update(scene=speech(portrait.interpretation(p,q).scene,lens_id),decision=speech(portrait.heading(p,q),lens_id),
            focus=speech(a.handle,lens_id),review=speech(portrait.contrast(p,q),lens_id))
        if not r.boundary_action(p):
            practice.update(action=speech(a.action,lens_id),steps=[speech(a.action,lens_id)])
    result=dict(report_id=report_id(chart_id,lens_id,tier,concern),chart_id=chart_id,lens=lens.public(lens_id),
        tier=tier,concern=concern,cuts=cuts,locked=locked,sells=sells,extra_error=extra_error,
        needs_input=need if need in extra.BUILDERS and not extras.get(need) else None,
        asks=None if topic else character_consultation.enrich_spec(topics.ask_spec(concern),lens_id,concern),
        probes=None if probe.clean((extras.get('probe') or {}).get('answers'),f) else probe.spec(f),
        reading_basis=basis,editorial=None,practice=practice,opening=None,closing=None,
        speech_version=SPEECH_VERSION,self_response_applied=bool(extras.get('self_knowledge')))
    if not whole_self and not revised and not r.boundary_action(p):
        from .counselor_focus import select as counselor
        focus=counselor(p)
        if focus:
            result['editorial']=dict(id=report_id(chart_id,lens_id,tier,concern)+':guide',version=1,
                title=reading_subject,perspective=ANGLES[lens_id],observation=focus['basis'],
                question=focus['question'],scene=focus['scene'],action=practice['action'],
                boundary=r.scope(p),source_kind='traditional_interpretation_and_reflection')
    from .rule_journey import build as journey
    result['free_journey']=journey(f,p,topic,locked,sells,revised)
    if whole_self and result['free_journey'].get('paid') and result['free_journey']['paid']['chapter_id']=='concern_pattern':
        from .self_knowledge_narrative import answer as self_answer
        from .self_knowledge_paid import offer as self_offer
        item=self_item;selected=self_answer(p,item)
        offer=result['free_journey']['paid']
        question,deliverable,answer_points=self_offer(p,item)
        offer.update(question=question,next_reason=deliverable,answer_points=answer_points)
        if selected:
            option=item['depth']['options'][0 if selected['choice']=='a' else 1]
            offer['free_answer']='직접 고른 이유 · '+option['label']
            from .self_recognition import selected as recognized
            observed=recognized(item,selected)
            if observed:offer['free_answer']=observed['summary']
        from .self_current_problem import clean as problem_clean,free as problem_free
        if problem_clean(p,item):
            current_problem=problem_free(p,item)
            if current_problem:offer['free_answer']=current_problem['insight']
            else:offer['free_answer']='상황과 이유를 확정하지 않고 비교해 읽었습니다.'
        elif not selected:
            raw=p.packet.get('self_response') or {}
            if raw.get('id')==item['id'] and (raw.get('answer')=='no' or raw.get('choice')=='neither'):
                result['free_journey']['paid']=None
            else:offer['free_answer']='아직 내 상황과 이유를 정하지 않았습니다. 아래는 상황별 비교 풀이입니다.'
    from .decision_workbench import build as workbench
    result['decision_workbench']=workbench(p) if not whole_self and tier!='free' and any(c['id']=='concern_pattern' for c in cuts) else None
    result['free_workbench']=workbench(p) if tier=='free' and lens_id=='pungun' and not whole_self else None
    if whole_self:
        result['practice']=None
        # Every free interpretation belongs to the coherent self-reading; retain factual inputs separately.
        if tier=='free':result['cuts']=cuts=[c for c in cuts if c['id'] in ('chart','spine_depth','topic_ask')]
    # Extra-input chapters belong before the closing, in every tier.
    cuts.sort(key=lambda x:1 if x['id']=='closing_cut' else 0)
    if whole_self and cuts and not revised and not r.boundary_action(p) and cuts[-1]['id']!='closing_cut':
        from .counselor_focus import SESSIONS
        final_question=SESSIONS[lens_id][concern]['reflect']
        end=cuts[-1]
        for field in ('html','reader_html'):
            end[field]+=r.section(final_question)
        end['statement_id']=r.VERSION+':'+end['id']+':'+sha256((p.packet['fingerprint']+end['html']).encode()).hexdigest()[:20]
    # Preserve text fidelity: speech transforms must never alter evidence IDs,
    # technical values, decision predicates, or user-provided input.
    return enforce_deep(result)
