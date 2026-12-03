"""Compatibility entry points: every answer is calculated from chart evidence."""
from . import rule_reading as rules

def answer(ctx):
    return rules.conclusion(rules.analyze(ctx.f,ctx.lens_id,ctx.concern,ctx.topic,revised=ctx.revised))

def friction(ctx):
    return rules.application(rules.analyze(ctx.f,ctx.lens_id,ctx.concern,ctx.topic,revised=ctx.revised))
