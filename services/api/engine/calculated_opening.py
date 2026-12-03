"""Read the natal placement before considering a request for action."""
from html import escape

from . import personal_portrait as portrait
from . import rule_reading as rules


def segment(ctx, plan):
    ranked = portrait.select(plan)
    traits = portrait.interpretation(plan, ranked)
    situation = portrait.application(plan, ranked)
    pillars = " · ".join(
        row["label"] + " " + row["gz"] for row in ctx.f.pillars
        if row.get("gz") and (ctx.f.hour_known or row["label"] != "시주")
    )
    boundary = rules.boundary_action(plan)
    sections = [
        rules.section(situation.title, situation.scene),
        rules.section("겉으로 드러나는 태도와 속으로 지키는 기준", traits.core, traits.scene),
        rules.section("이 방식이 부담으로 돌아오는 순간", traits.cost),
        rules.section("이렇게 읽은 명식", pillars, portrait.readable_basis(plan, ranked)),
    ]
    if boundary:
        sections.append("<p>" + escape(boundary) + "</p>")
    else:
        sections.append(rules.section("내 경험에 대입해 보면", situation.action))
    return dict(label="내 사주에서 읽은 성향",
                html='<div class="first-reading-teaser" data-natal-opening="2">' + "".join(sections) + "</div>")
