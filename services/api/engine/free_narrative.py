"""Legacy entry names backed by the deterministic evidence engine."""
from . import rule_reading as rules
from .free_consultation import plan
VERSION=rules.VERSION

def leading_roles(ctx):
    maximum=max(r.counted for r in ctx.roles.values())
    return [r for r in ctx.roles.values() if r.counted==maximum]
def paired_roles(ctx):return leading_roles(ctx)[:2]
def build(ctx):return rules.core(plan(ctx))
def period(ctx):return rules.periods(plan(ctx))
def perspective(ctx):return rules.detail(plan(ctx),'character')
