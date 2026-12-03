"""Shared first-reading entry point."""
from . import rule_reading as rules

VERSION="authored-first-v1"

STAGES = {
    "portrait": ("내 사주에서 먼저 짚을 장면","portrait"),
    "0": ("시기를 판단할 때 확인할 일","spine_scene"),
    "2": ("반대 사례와 다음 행동","2"),
}

def segment(ctx,stage):
    from . import authored_reading as author
    label,chapter=STAGES[stage]
    title,paragraphs=author.compose(ctx.f,ctx.lens_id,ctx.concern,ctx.topic,label,"free",
                                   mbti=getattr(ctx,"axis4",None),revised=ctx.revised,chapter_id=chapter)
    return dict(label=label,html='<div class="first-reading-teaser">'+author.markup(title,paragraphs)+'</div>')

def payoff(ctx):
    return rules.core(rules.analyze(ctx.f,ctx.lens_id,ctx.concern,ctx.topic,revised=ctx.revised))
