"""Predeclared free-reading experiment; aggregate output only.

Primary outcome: confirmed one/all Pungun purchase within seven days of the
first visible exposure. Client pay_done and self-report are not purchases.
"""
from datetime import datetime,timedelta,timezone
from experiments import wilson

ID=2
START=datetime(2026,10,7,tzinfo=timezone.utc)
END=datetime(2026,10,12,1,55,tzinfo=timezone.utc)
STOPPED_REASON='본문 개편과 중복 요약 제거로 신규 모집을 조기 종료했습니다. 이 실험으로 개편 전후의 전환 효과를 판정하지 않습니다.'
WINDOW=timedelta(days=7)
TARGET=5000
EVENTS={'free_reading_exposed','free_evidence_open','free_feedback_view','free_specificity','free_purchase_intent','free_offer_click'}

def variant(sid):
    h=2166136261
    for byte in ('free-specificity-v1:'+sid).encode():h=((h^byte)*16777619)&0xffffffff
    return h%2

def date(value):
    try:
        t=datetime.fromisoformat(value.replace('Z','+00:00'))
        return t.replace(tzinfo=timezone.utc) if t.tzinfo is None else t
    except (ValueError,TypeError,AttributeError):return None

def summary(events,orders,now=None,scan_capped=False):
    now=now or datetime.now(timezone.utc)
    rows=[(e,date(e.get('at'))) for e in events]
    rows=[(e,t) for e,t in rows if t and START<=t<=now]
    qa={e.get('sid') for e,t in rows if e.get('name')=='visit_context' and e.get('yes')==1}
    seen={}
    for e,t in rows:
        sid=e.get('sid')
        if sid and sid not in qa and e.get('name')=='free_reading_exposed' and e.get('n')==ID and e.get('screen')=='d0' and t<END:
            seen[sid]=min(t,seen.get(sid,t))
    groups=[]
    for arm in (0,1):
        cohort={s:t for s,t in seen.items() if variant(s)==arm}
        mature={s:t for s,t in cohort.items() if t+WINDOW<=now}
        steps={n:set() for n in ('free_evidence_open','free_feedback_view','free_offer_click','price_click','price_view','pay_start','checkout_request','checkout_blocked','pay_fail')}
        feedback={'free_specificity':{},'free_purchase_intent':{}}
        for e,t in sorted(rows,key=lambda x:x[1]):
            sid=e.get('sid');name=e.get('name')
            if sid not in cohort or not cohort[sid]<=t<=cohort[sid]+WINDOW:continue
            if name.startswith('free_') and e.get('n')!=ID:continue
            if name in steps:steps[name].add(sid)
            if name in feedback and sid not in feedback[name] and e.get('yes') in range(4 if name=='free_specificity' else 3):
                feedback[name][sid]=e['yes']
        buyers=set();refund_buyers=set();gross=refunds=0
        for order in orders:
            sid=order.get('analytics_sid');paid=date(order.get('paid_at'))
            if sid not in mature or not paid or not mature[sid]<=paid<=mature[sid]+WINDOW:continue
            if order.get('renewal') or order.get('product_id'):continue
            if not (order.get('tier')=='all' or (order.get('tier')=='one' and order.get('lens_id')=='pungun')):continue
            if order.get('status') not in ('paid','refunded','canceled'):continue
            buyers.add(sid);amount=max(0,int(order.get('amount') or 0));gross+=amount
            if order.get('status') in ('refunded','canceled'):refunds+=amount;refund_buyers.add(sid)
        n=len(mature)
        groups.append(dict(variant=arm,exposed=len(cohort),mature=n,immature=len(cohort)-n,buyers=len(buyers),
            conversion=len(buyers)/n if n else None,ci95=wilson(len(buyers),n),gross=gross,refunds=refunds,
            net=gross-refunds,refund_buyers=len(refund_buyers),steps={k:len(v) for k,v in steps.items()},
            feedback={k:[sum(v==i for v in answers.values()) for i in range(4 if k=='free_specificity' else 3)] for k,answers in feedback.items()}))
    total=len(seen);srm=sum((g['exposed']-total/2)**2/(total/2) for g in groups) if total else 0
    warning=total>=100 and srm>10.828
    complete=now>=END+WINDOW
    ready=not STOPPED_REASON and complete and all(g['mature']>=TARGET for g in groups) and not warning and not scan_capped
    return dict(id=ID,name='풍운도령 무료 상세 · 사주별 장면을 먼저 제시',start=START.isoformat(),enrollment_end=END.isoformat(),
        final_review_after=(END+WINDOW).isoformat(),groups=groups,target_per_arm=TARGET,window_days=7,
        sample_ratio_warning=warning,scan_capped=scan_capped,decision='ready_for_review' if ready else 'not_evaluable' if complete else 'collecting',
        winner=None,minimum_detectable_goal='2%→3% 구매 전환을 가정한 +50% 상대 개선 목표. 관측 효과나 보장은 아님.',
        stopped_reason=STOPPED_REASON,
        note=(STOPPED_REASON or '모집과 각 7일 관찰을 끝낸 뒤 검토합니다.')+' 군당 5,000명 미만·배정 이상·잘린 주문 집계이면 승자를 정하지 않습니다. 순매출은 수수료·세금 차감 전입니다.',
        limits='익명 브라우저 단위이므로 기기 간 이동·저장 차단·미연결 주문은 추적하지 못합니다. 설문은 자발적 응답이며 구매 의사의 대리 지표입니다. 모집 중단 후 본문과 상품 설명이 개편되어 관찰 기간의 구매를 기존 제시 순서의 효과로 단정할 수 없습니다.')
