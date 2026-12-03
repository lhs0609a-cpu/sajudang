"""Auditable inputs for interpretation; never returns an authored answer.

Keep astronomical calculation, symbolic inferences and user disclosures in
different namespaces. An evidence ID is not a probability or a life event.
"""
from hashlib import sha256
from itertools import combinations
import json

from .constants import HIDDEN, TEN_GOD_GROUP, ten_god, CHUNG, HAP
from .reading_context import role_evidence, validated_topic, answers, FOCUS, CONCERN_GROUP

VERSION = 'chart-evidence-v1'

# Interpretation scope, not paragraphs selected by character name.
LENS_AXES = {
    'pungun': ('period','strength','roles'), 'baegun': ('balance','season','roots'),
    'cheongam': ('season','roles','roots'), 'sigye': ('period','contacts','season'),
    'eunbyeol': ('expression','balance','roles'), 'jeokhyeol': ('agency','controls','strength'),
    'monghwa': ('hidden','contacts','expression'), 'seoyeok': ('relations','balance','roots'),
    'paeseon': ('resources','controls','strength'), 'myeonsang': ('positions','expression','roots'),
    'wolha': ('day_branch','contacts','relations'), 'hongmae': ('resources','relations','controls'),
    'yeondam': ('relations','day_branch','hidden'), 'hwagyeong': ('contacts','expression','positions'),
    'haengsu': ('production','resources','roots'), 'hunjang': ('support','production','season'),
    'yakcho': ('support','balance','strength'), 'ilgwan': ('calendar','period','roots'),
    'nopa': ('strength','support','positions'), 'dongja': ('support','expression','balance'),
}

# Selection IDs choose the question to test; they never choose its answer.
GOAL_TARGETS = {
 'money':(3,{'earn':'재성','keep':'재성','debt':'관성','decision':'인성'}),
 'work':(2,{'pay':'재성','rise':'관성','people':'비겁','hold':'인성'}),
 'love':(3,{'talk':'식상','end':'비겁','understand':'인성','marry':'관성'}),
 'people':(3,{'distance':'비겁','talk':'식상','repair':'관성','understand':'인성'}),
 'dir':(2,{'study':'인성','home':'재성','business':'식상'}),
 'health':(3,{'care':'인성','rest':'인성'}),
 'real_estate':(3,{'live':'인성','inheritance':'비겁'}),
}

def canonical(value):
    return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':'))

def build(f, lens_id, concern, topic=None, *, incoming=None):
    if lens_id not in FOCUS or concern not in CONCERN_GROUP:
        raise ValueError('Unknown character or concern')
    if not f.hour_known and any(p['label']=='시주' for p in f.pillars):
        raise ValueError('Unknown birth time must not contribute a time pillar')
    topic=validated_topic(concern,lens_id,topic)
    roles=role_evidence(f)
    facts=[]
    def fact(ident,kind,value,derived_from=()):
        facts.append({'id':ident,'kind':kind,'value':value,'derived_from':list(derived_from)})
        return ident
    pillar_ids=[]
    for p in f.pillars:
        ident=fact('natal.'+p['label'],'calculation',dict(p))
        pillar_ids.append(ident)
        if p['label']!='일주':
            fact(ident+'.stem_role','calculation',{'stem':p['gan'],'ten_god':ten_god(p['gan'],f.day_gan)},[ident,'natal.일주'])
        fact(ident+'.hidden','calculation',[
            {'stem':stem,'weight':weight,'ten_god':ten_god(stem,f.day_gan)} for stem,weight in HIDDEN[p['ji']]
        ],[ident,'natal.일주'])
    fact('chart.scope','calculation',{'hour_known':f.hour_known,'pillar_count':len(f.pillars)},pillar_ids)
    fact('chart.elements','calculation',f.elements,pillar_ids)
    fact('chart.strength','calculation',{'classification':f.strength,'internal_score':f.strength_score,
         'season_supported':f.deuk_ryeong,'branch_supported':f.deuk_ji,
         'score_is_not_outcome_probability':True},['chart.elements',*pillar_ids])
    fact('chart.balance','calculation',{'balancing_element':f.yongsin,'weak_elements':f.weak_els,
         'strong_element':f.strong_el},['chart.elements','chart.strength'])
    findings=[]
    for group,r in roles.items():
        ident=fact('role.'+group,'calculation',{'counted':r.counted,'stems':list(r.stems),'roots':list(r.roots),
            'main_roots':list(r.main_roots),'season':r.season,'mode':r.mode},pillar_ids)
        findings.append({'id':'placement.'+group,'rule':'stem-and-hidden-placement',
                         'result':r.mode,'subject':group,'evidence_ids':[ident]})
    group_order=('비겁','식상','재성','관성','인성')
    for group in group_order:
        following=group_order[(group_order.index(group)+1)%5]
        a,b=roles[group],roles[following]
        a_present=a.mode!='absent';b_present=b.mode!='absent'
        # Symbolic presence of both stages, not a forecast of real-world output.
        state=('both_present' if a_present and b_present else 'source_only' if a_present
               else 'destination_only' if b_present else 'both_unobserved')
        findings.append({'id':'generation.'+group+'.'+following,'rule':'five-role-generation',
            'result':state,'subject':[group,following],'evidence_ids':['role.'+group,'role.'+following]})
    for left,right in combinations(f.pillars,2):
        a,b=left['ji'],right['ji']
        kind='clash' if CHUNG[a]==b else 'join' if HAP[a]==b else 'repeat' if a==b else None
        if kind:
            fact('contact.'+left['label']+'.'+right['label'],'calculation',
                 {'relation':kind,'branches':[a,b],'positions':[left['label'],right['label']]},
                 ['natal.'+left['label'],'natal.'+right['label']])
    periods=[]
    def period(ident,gz,scope,**bounds):
        god=ten_god(gz[0],f.day_gan);group=TEN_GOD_GROUP[god]
        hits=[]
        for p in f.pillars:
            kind='clash' if CHUNG[gz[1]]==p['ji'] else 'join' if HAP[gz[1]]==p['ji'] else 'repeat' if gz[1]==p['ji'] else None
            if kind:hits.append({'position':p['label'],'branch':p['ji'],'relation':kind})
        value={'gz':gz,'ten_god':god,'group':group,'scope':scope,'contacts':hits,**bounds}
        fact(ident,'calculation',value,pillar_ids)
        periods.append(ident)
        findings.append({'id':ident+'.comparison','rule':'incoming-role-and-natal-placement',
                         'result':roles[group].mode,'subject':group,'evidence_ids':[ident,'role.'+group]})
    period('period.annual',f.year_gz,'year',year=f.year_num,boundary='lichun')
    if f.daeun and f.daeun_started:
        d=f.daeun[f.daeun_now];start=f.birth_year+d['start_age']
        period('period.current_decade',d['gz'],'decade',start_year=start,end_year=start+9)
        nxt=f.daeun_now+1
    else:nxt=0
    if nxt<len(f.daeun):
        d=f.daeun[nxt];start=f.birth_year+d['start_age']
        period('period.next_decade',d['gz'],'decade',start_year=start,end_year=start+9)
    if incoming:
        period('period.requested',incoming,'requested')
    disclosure_ids=[]
    for row in answers(concern,lens_id,topic):
        key='choice' if row['slot']==1 else 'choice'+str(row['slot'])
        disclosure_ids.append(fact('input.'+key,'user_disclosure',
                              {'option_id':topic[key],'question':row['question'],'answer':row['label']}))
    # A concern selects what is examined, never substitutes for chart evidence.
    from .topic import focus_group
    primary=focus_group(f,concern,topic) or CONCERN_GROUP[concern]
    if concern=='love':
        from .bank import concern_group
        primary=concern_group(concern,f.sex)
    if concern=='real_estate':
        from .real_estate_reading import focus
        primary=focus(topic) or primary
    slot,targets=GOAL_TARGETS[concern]
    primary=targets.get((topic or {}).get('choice'+str(slot)),primary)
    if concern=='money' and (topic or {}).get('choice3')=='earn':
        principal='generation.식상.재성'
    else:principal='placement.'+primary
    boundaries=[]
    if not f.hour_known:boundaries.append('unknown_birth_time')
    if not f.daeun_started:boundaries.append('before_first_decade')
    if (topic or {}).get('choice5')=='pause' or (topic or {}).get('choice4')=='overloaded':boundaries.append('user_requests_rest')
    if concern=='health':boundaries.append('no_medical_diagnosis_or_risk_prediction')
    if concern in ('money','real_estate'):boundaries.append('no_profit_or_investment_timing_prediction')
    if concern=='love':boundaries.append('no_inferred_partner_feelings_or_consent')
    if lens_id=='yeondam' and (topic or {}).get('choice5') in ('c','d','e'):
        boundaries.append('explicit_no_contact')
    if lens_id=='dongja' and ((topic or {}).get('choice4') in ('c','d') or (topic or {}).get('choice5')=='e'):
        boundaries.append('user_requests_rest')
    if lens_id=='yakcho' and (topic or {}).get('choice5') in ('c','d','e'):
        boundaries.append('respect_explicit_recovery_choice')
    packet={'version':VERSION,'character':{'id':lens_id,'axes':LENS_AXES[lens_id],'role_focus':FOCUS[lens_id]},
            'concern':concern,'facts':facts,'findings':findings,'principal_finding_id':principal,
            'user_disclosure_ids':disclosure_ids,'period_ids':periods,'boundaries':sorted(set(boundaries)),
            'epistemic_scope':'traditional symbolic interpretation; calculated symbols are not observed life events'}
    ids={x['id'] for x in facts}
    assert all(set(x['derived_from'])<=ids for x in facts)
    assert all(set(x['evidence_ids'])<=ids for x in findings)
    assert principal in {x['id'] for x in findings}
    packet['fingerprint']=sha256(canonical(packet).encode()).hexdigest()
    return packet
