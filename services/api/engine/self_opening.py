"""One evidence-bound opening, shared by first and free reading.

Do not mix a month-based headline with a whole-chart pair's hidden motive.
These are symbolic hypotheses; explicit answers remain authoritative.
"""
from . import portrait_month_library as month_library
from . import rule_reading as r

def build(p,q,legacy):
 month=month_library.select(p)
 if not month or not q.secondary:return None
 outer,inner=month['key'];reading=month['reading']
 # The scene and action come from the same authored cell as the headline.
 # The old pair-specific explanation is not appended to this opening.
 basis=f'이 장면은 월주의 겉글자 {r.particle(outer,("과","와"))} 안쪽 중심 글자 {r.particle(inner,("을","를"))} 함께 읽은 해석입니다. 사주 전체를 이 두 글자로 설명하지 않으며, 실제 행동이나 마음을 확인한 결과는 아닙니다.'
 scope='비슷한 행동이 실제로 필요한 상황에서만 나왔다면 평소 성향으로 넓히지 않습니다. 상황이 달라졌을 때도 같은 모습이 남는지 비교하고, 닮지 않았다면 이 관점을 제외하세요.'
 return dict(version='month-opening-v1',key=list(month['key']),headline=reading.headline,
  scene=reading.scene,action=reading.action,scope=scope,basis=basis,
  evidence_ids=month['evidence_ids'],question='방금 읽은 장면이 실제 경험과 가까운가요?')
