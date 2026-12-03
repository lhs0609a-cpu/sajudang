"""The free consultation uses the same evidence plan as paid chapters."""
from . import rule_reading as rules
VERSION=rules.VERSION

def plan(ctx):
    return rules.analyze(ctx.f,ctx.lens_id,ctx.concern,ctx.topic,revised=ctx.revised)

def build(ctx):return rules.core(plan(ctx))
def structural(ctx):return rules.section('사주에서 확인한 근거',rules.proof(plan(ctx)))
def specialist(ctx):return rules.detail(plan(ctx),'character')
def story(ctx):return rules.section('직접 고른 고민에 적용하면',rules.application(plan(ctx)))
def reassurance(ctx):return rules.section('해석의 범위',rules.scope(plan(ctx)))
def boundaries(ctx):
    p=plan(ctx)
    return rules.section('직접 고른 실행 범위',rules.application(p)) if 'user_requests_rest' in p.packet['boundaries'] else ''
def case(ctx):
    p=plan(ctx)
    return (p.term(p.target),rules.conclusion(p),rules.proof(p),rules.application(p),rules.scope(p))
