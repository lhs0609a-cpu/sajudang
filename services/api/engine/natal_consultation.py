"""Choose a question from the chart's ranked roles and the selected concern."""
from . import personal_portrait as portrait
from .rule_free_depth import situation

def reading(p):
    q = portrait.select(p)
    primary = situation(p, q.primary)
    secondary = situation(p, q.secondary or q.primary)
    action = portrait.application(p, q)
    return dict(scene=action.scene, action=action.action,
                check=secondary.question, risk=primary.blind_spot,
                basis=portrait.readable_basis(p,q))
