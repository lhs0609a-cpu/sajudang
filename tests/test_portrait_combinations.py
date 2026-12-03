from collections import defaultdict
from copy import deepcopy
from datetime import date
from itertools import permutations
from engine.calendar import build_chart
from engine.features import build_features
from engine.rule_reading import analyze
from engine import personal_portrait as portrait, portrait_combinations as combinations
from engine.teaser_story import story, visible_value


def plans():
    for year in (1984,1993,2001):
        for month in range(1,13):
            f=build_features(build_chart(year,month,19,13,0,'F',True),as_of=date(2026,10,6))
            yield analyze(f,'pungun','money')


def test_every_direction_is_authored_and_reversing_priority_changes_advice():
    groups=('비겁','식상','재성','관성','인성')
    assert set(combinations.DIRECTED)==set(permutations(groups,2))
    for (a,b),value in combinations.DIRECTED.items():
        reverse=combinations.DIRECTED[b,a]
        assert value.headline!=reverse.headline
        assert value.action!=reverse.action
        assert all(getattr(value,field) for field in ('headline','core','scene','risk','action'))


def test_real_charts_in_same_unordered_pair_can_have_different_conclusions():
    buckets=defaultdict(set)
    for p in plans():
        q=portrait.select(p)
        buckets[q.pattern_key].add(portrait.heading(p))
    assert sum(len(titles)>1 for titles in buckets.values())>=3


def test_support_changes_advice_without_changing_natal_roles():
    p=next(plans());q=portrait.select(p)
    p=deepcopy(p)
    p.facts['chart.strength']['value']['classification']='신강'
    normal=portrait.application(p,q).action
    p.facts['chart.strength']['value']['classification']='신약'
    for group in ('비겁','인성'):p.facts['role.'+group]['value']['counted']=0
    for group in ('식상','재성','관성'):p.facts['role.'+group]['value']['counted']=3
    limited=portrait.application(p,q).action
    assert normal!=limited
    assert '새 약속을 더하기보다 위 대화 한 가지만 먼저' in limited


def test_preview_report_and_scene_use_same_combination():
    for p in plans():
        expected=portrait.interpretation(p)
        assert story(p,'portrait').title==portrait.heading(p)
        assert story(p,'portrait').lead==expected.core
        assert visible_value(p,'portrait')==expected.scene
        assert expected.core in portrait.render(p)


def test_contact_interpretations_require_real_natal_contacts():
    seen=set()
    for p in plans():
        audit=portrait.audit(p)
        for contact in audit['combination']['contacts']:
            assert contact['id'] in p.facts
            assert contact['id'] in audit['evidence_ids']
            assert p.facts[contact['id']]['kind']=='calculation'
            seen.add(p.facts[contact['id']]['value']['relation'])
        p=deepcopy(p)
        p.facts={k:v for k,v in p.facts.items() if not k.startswith('contact.')}
        assert not portrait.audit(p)['combination']['contacts']
    assert seen=={'clash','join','repeat'}


def test_position_and_secondary_gods_are_traced_to_actual_pillars():
    observed=set()
    for p in plans():
        q=portrait.select(p);position=combinations.positional(p,q)
        main=max(p.facts['natal.일주.hidden']['value'],key=lambda v:v['weight'])
        assert position['day_god']==main['ten_god']
        assert all(k in p.facts and k.startswith('natal.') for k in position['evidence_ids'])
        observed.add(position['day_god'])
        assert combinations.DAY_DETAILS[position['day_god']][1] in portrait.render(p)
    assert len(observed)>=8


def test_missing_time_never_contributes_positional_or_contact_evidence():
    f=build_features(build_chart(1993,11,25,None,None,'F',False),as_of=date(2026,10,6))
    p=analyze(f,'pungun','money');audit=portrait.audit(p)
    assert not any('시주' in ident for ident in audit['evidence_ids'])
    assert all('시주' not in contact['id'] for contact in audit['combination']['contacts'])
