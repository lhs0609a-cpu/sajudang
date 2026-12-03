"""Compatibility adapter for evidence-derived next readings."""
from .rule_journey import build as journey
from .rule_reading import analyze

def build(ctx,locked,sells):
    return journey(ctx.f,analyze(ctx.f,ctx.lens_id,ctx.concern,ctx.topic,revised=ctx.revised),ctx.topic,locked,sells,ctx.revised)
