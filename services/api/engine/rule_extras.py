"""Validate extra inputs and compare them with the calculated chart.

Only option labels and factual symbols are read from the option registries.
No card, face, blood-type or situation personality paragraph is evaluated.
"""
from . import extras as registry,visual,rule_reading as r,rule_chapters as chapters


def build(f,p,kind,payload,lens_id,*,facts_only=False):
    if not payload:return None
    if not isinstance(payload,dict):raise registry.ExtraInputError('추가 입력은 항목별로 선택해 주세요.')
    t=registry.text();labels=[];floor=0
    def pick(table,value):
        if not isinstance(value,str) or value not in table:raise registry.ExtraInputError('목록에 있는 항목을 선택해 주세요.')
        item=table[value]
        return item['label'] if isinstance(item,dict) else str(item)
    if kind=='partner':
        from .fortune_reading import compatibility_rows
        other=registry._partner_features(payload)
        if facts_only:
            pillars={row['label']:row['gz'] for row in other.pillars if row.get('gz') and (other.hour_known or row['label']!='시주')}
            return dict(id=kind,title='두 사람의 실제 명식 비교',html='',min_level=1,
                        evidence={'상대기둥':pillars,'상대십신빈도':other.ten_gods,'상대시간확인':other.hour_known})
        body=''.join(r.section(x['axis'],x['reading'],x.get('basis','')) for x in compatibility_rows(f,other,True))
        return dict(id=kind,title='두 사람의 실제 명식 비교',html=body,min_level=1)
    if kind=='context':
        labels=[pick(t['SITUATION'],payload.get('situation')),
                pick({'push':'밀어붙이는 중','hold':'버티는 중','let':'놓으려는 중'},payload.get('stance'))]
        try:months=max(0,int(payload.get('since_months',0)))
        except (TypeError,ValueError):raise registry.ExtraInputError('기간은 개월 수로 입력해 주세요.')
        labels.append(str(months)+'개월');floor=1
    elif kind=='meet':
        labels=[pick(t['MEET_WHO'],payload.get('who')),pick(t['MEET_HOW'],payload.get('how'))];floor=1
    elif kind=='blood':labels=[pick({k:k+'형' for k in ('A','B','O','AB')},str(payload.get('type','')).upper())]
    elif kind=='image':labels=[pick(t['IMAGE'],payload.get('pick'))]
    elif kind=='cards':
        choices=payload.get('picks')
        if not isinstance(choices,list) or len(choices)!=3:raise registry.ExtraInputError('카드는 세 장을 선택해 주세요.')
        labels=[pick(t['CARD'],value) for value in choices]
    elif kind=='face':
        shape=payload.get('shape')
        if shape!='unknown':labels.append(visual._one(visual.FACE,shape)['label'])
        parts=payload.get('features',{})
        if not isinstance(parts,dict) or set(parts)-set(visual.FEATURES):raise registry.ExtraInputError('얼굴 부위를 다시 확인해 주세요.')
        for key,value in parts.items():
            if value in (None,'unknown'):continue
            _,options=visual.FEATURES[key]
            labels.append(pick({row[0]:row[1] for row in options},value))
        if not labels:raise registry.ExtraInputError('얼굴형이나 특징을 하나 이상 골라 주세요.')
    elif kind=='body':
        regions=payload.get('regions');allowed=dict(visual.BODY_REGIONS)
        if not isinstance(regions,list) or not 1<=len(regions)<=3 or any(not isinstance(x,str) or x not in allowed for x in regions) or len(set(regions))!=len(regions) or ('whole' in regions and len(regions)>1):
            raise registry.ExtraInputError('부위는 세 곳까지, 전반적인 컨디션은 단독으로 골라 주세요.')
        labels=[allowed[x] for x in regions]+[visual._one(visual.BODY_STATES,payload.get('state'))['label'],
                pick(dict(visual.DURATIONS),payload.get('duration')),pick(dict(visual.IMPACTS),payload.get('impact'))]
    elif kind=='scene':
        if payload.get('lens_id')!=lens_id or lens_id not in visual.SCENES:raise registry.ExtraInputError('이 상담자의 장면을 선택해 주세요.')
        labels=[visual._one(visual.SCENES[lens_id][1]+visual.CURRENT_SCENE[1],payload.get('pick'))['label']]
    else:return None
    body=r.section('직접 선택한 정보',' · '.join(labels))
    if kind=='body':
        body+=r.section('풀이에 반영하는 범위','직접 알려 준 몸의 상태입니다. 이 선택이나 사주로 증상의 원인을 정하지 않습니다.',
            '심하거나 갑자기 시작한 불편은 의료진의 확인을 먼저 받으세요. 위급하면 119에 도움을 요청하세요.' if payload.get('impact')=='severe' else '불편이 계속되거나 일상에 지장이 있다면 의료진과 상의하세요.')
    elif kind in ('face','blood','cards','image'):
        body+=r.section('사주와 구분해 읽는 정보','이 선택으로 성격이나 운명을 판정하지 않습니다. 아래 사주 해석은 입력한 출생 정보에서 계산합니다.')
    if not facts_only:
        body+=chapters.role_pair(p,p.source,p.target)
    return dict(id=kind,title='직접 선택한 정보와 사주 비교',html=body,min_level=floor,
                evidence={'입력종류':kind,'직접선택':labels})
