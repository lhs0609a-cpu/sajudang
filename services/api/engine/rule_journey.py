"""Next readings selected by calculated evidence, never a fixed perspective paragraph."""
from . import rule_reading as r,lens
from .evidence_packet import LENS_AXES


def paid_pitch(p,chapter):
    from .rule_consultation import frame
    f=frame(p)
    if chapter=='daeun_now':
        from .paid_period_comparison import deliverable
        comparison=deliverable(p)
        if p.packet['character']['id']=='pungun':
            from .period_questions import offer
            item=offer(p)
            if item:
                d=item['period']
                return (item['question'],comparison or
                    f'{d["start_year"]}~{d["end_year"]}년의 역할을 원래 사주의 각 자리와 비교합니다.')
        return ('지금의 운이 내 사주와 만날 때, 어느 자리에서 부딪히고 이어질까?',
                comparison or '현재 대운과 태어난 사주의 각 자리를 대조합니다. 실제로 성립한 충·합·반복과 그 자리에 놓인 역할을 읽고, 내 고민에서 함께 지킬 일과 조정할 일을 구분합니다.')
    if chapter=='concern_pattern':
        from .paid_reading_offer import offer
        return offer(p)
    if chapter=='counter':
        from .paid_resolution import select
        item=select(p)
        if not item:return None
        return item['case'].question,'실행 뒤의 결과를 검증할 자료와 대응을 내 배치에 맞춰 살핍니다. 어떤 사실이 확인되면 처음 설명을 버리고 판단을 바꿀지도 확인합니다.'
    if chapter=='hindsight':
        return '예전에 통했던 방법을 지금도 써도 될까요?','지나온 구간의 나이와 실제 선택권을 고려해, 다시 쓸 방식과 지금 바꿀 조건을 구분합니다. 과거 사건을 맞혔다고 단정하지 않습니다.'
    if chapter=='daeun_map':
        return '어린 시절부터 앞으로의 구간까지, 같은 역할도 어떻게 다르게 읽을까요?','계산한 기간·나이·역할을 생활 단계에 맞춰 나란히 봅니다. 현재 고민을 어린 시절에 그대로 적용하지 않습니다.'
    return None

def build(f,p,topic,locked,sells,revised=False):
    if revised:return None
    resting='user_requests_rest' in p.packet['boundaries']
    characters=[]
    preferred_axis={'hidden_unexpressed':'expression','visible_unrooted':'roots',
        'support_shortfall':'support','constrained':'controls','supply_without_target':'relations',
        'unobserved':'balance','period_only':'period','supported':'resources'}.get(p.decision,'roles')
    goal=(topic or {}).get('choice3')
    if p.packet['concern']=='money' and goal in ('earn','keep'):
        preferred_axis='production' if goal=='earn' else 'resources'
    for target in LENS_AXES:
        if target==p.packet['character']['id'] or not lens.covers(target,p.packet['concern']):continue
        public=lens.public(target)
        if not public['released']:continue
        other=r.analyze(f,target,p.packet['concern'],topic)
        role=other.facts['role.'+other.lens_group]['value']
        from .rule_perspective import observation
        angle,finding,meaning=observation(other,LENS_AXES[target][0])
        from .counselor_focus import select as counselor_focus
        focus=counselor_focus(other)
        characters.append(dict(lens_id=target,name=public['name'],question=focus['question'] if focus else '“'+angle+'”을 내 고민에 적용하면?',
            reason=finding+' '+meaning,_rank=(-LENS_AXES[target].index(preferred_axis) if preferred_axis in LENS_AXES[target] else -9,
                other.lens_group!=p.lens_group,role['season'],len(role['main_roots']))))
    characters.sort(key=lambda x:x['_rank'],reverse=True)
    for row in characters:row.pop('_rank')
    paid=None
    if sells and not resting and not (p.packet['concern']=='health' and (topic or {}).get('choice3')=='care'):
        # The role map and annual analysis are already answered for free.
        preferred='daeun_now' if (topic or {}).get('choice5')=='compare' else 'concern_pattern'
        cut=next((x for x in locked if x['id']==preferred),None)
        if cut:
            from .free_reading_brief import takeaway
            paid=dict(chapter_id=cut['id'],question=cut.get('reader_question') or cut['title'],
                free_answer=takeaway(p))
            if cut['id']=='concern_pattern':
                from .paid_decision_brief import select
                item=select(p)
                if item:
                    paid['question']=item['case'].question
                    paid['next_reason']='성향 해석과 내 상황 판단표는 무료로 읽고 저장할 수 있습니다. 더 읽고 싶다면 두 선택의 비용과 후속 상황을 펼쳐 비교할 수 있습니다.'
                    paid['answer_points']=['두 선택을 나란히 비교하는 상세 풀이', '상대의 답에 따라 달라지는 후속 사례', '진행 후 결과를 다시 검토하는 풀이']
                    from .paid_signature import build as signature
                    if not signature(p):
                        paid['next_reason']='내 고민의 실제 조건을 비교하고, 어떤 답을 들으면 선택을 바꿀지 살펴봅니다.'
                        paid['answer_points']=['내가 확인한 답에 따른 다음 행동','선택에 따르는 부담과 비용','다른 선택으로 바꿔야 할 신호']
            else:
                paid['next_reason']='같은 고민도 시기별로 함께 살필 조건이 달라집니다. 현재 대운과 내 사주의 각 자리가 만나는 부분을 자세히 비교합니다.'
    case_title=p.term(p.target)
    if p.packet['character']['id']=='pungun':
        from .personal_portrait import heading
        case_title=heading(p)
        from .self_knowledge import build as editorial
        free_item=editorial(p)
        if free_item:
            case_title=free_item['headline']
            if paid:
                paid['free_answer']=free_item['headline']
                if paid['chapter_id']=='concern_pattern':
                    from .paid_signature import build as signature
                    deeper=signature(p)
                    if deeper:
                        paid['question']=deeper['title']
                        paid['next_reason']='무료에서는 겉모습과 속마음, 반복되는 반응을 읽고 내 답을 남깁니다. 심화풀이에서는 두 성향이 함께 작용하는 이유와 그 성향이 실제 선택에서 드러나는 모습을 더 자세히 읽습니다.'
                        paid['answer_points']=['두 성향이 함께 만드는 강점과 부담','고른 고민에서 반복되는 선택의 이유','서로 다른 선택과 그 뒤의 상황 비교']
    from .counselor_focus import select as counselor_focus
    focus=counselor_focus(p)
    if paid and paid['chapter_id']=='concern_pattern' and focus:
        promised=next(x for x in locked if x['id']==paid['chapter_id'])
        paid.update(question=focus['next_question'],free_answer=focus['answer'],
                    next_reason=promised['reader_deliverable'],
                    answer_points=['이 조합에서 바꿀 선택과 감수할 것' if focus['route']['pair'] else focus['route']['case'].question,
                                   '선택 A · 적용할 조건과 감수할 비용','실행한 뒤 판단을 바꿀 신호'])
    return dict(version=r.VERSION,conclusion=r.conclusion(p),case_title=case_title,resting=resting,
        characters=characters,timing_question='현재와 다음 대운에서 '+p.term(p.target)+'의 조건은 어떻게 달라질까?',paid=paid)
