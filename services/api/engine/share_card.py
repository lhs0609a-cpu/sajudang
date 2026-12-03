"""Opt-in, minimal public cards derived only from the free natal portrait."""
from . import rule_reading as r
from .personal_portrait import select
from . import portrait_month_library as month
from .guard import enforce_deep

VERSION='sentence-card-v1'
def preview(f,lens_id='pungun'):
 # No concern, personal answer, name, or paid text enters this public surface.
 p=r.analyze(f,lens_id,'dir')
 q=select(p)
 outer=p.facts['natal.월주.stem_role']['value']['ten_god']
 inner=max(p.facts['natal.월주.hidden']['value'],key=lambda v:v['weight'])['ten_god']
 reading=month.ROWS[outer][month.GODS.index(inner)]
 return enforce_deep(dict(version=VERSION,cards=[
  dict(id='outer_inner',label='겉과 속의 차이',headline=reading.headline,detail=reading.scene),
  dict(id='motive',label='내가 움직이는 이유',headline=q.pattern.headline,detail=q.pattern.motive),
  dict(id='boundary',label='나에게 남길 문장',headline=reading.action,detail='이 문장이 실제 나와 닮았는지, 나를 아는 사람의 생각도 들어보세요.'),
 ],notice='전통적 사주 해석에서 고른 문장입니다. 실제 모습과 다른 부분도 있을 수 있어요.',
 excludes=['이름','생년월일시','출생지','사주 글자','고민과 답변','유료 본문']))

def payload(f,lens_id,card_id):
 from .concern_reading import VERSION as READING_VERSION
 result=preview(f,lens_id)
 card=next((c for c in result['cards'] if c['id']==card_id),None)
 if not card:raise ValueError('Unknown card')
 return dict(reveal='sentence',reading_version=READING_VERSION,card_version=VERSION,
  headline=card['headline'],three_lines=[card['detail']],card_label=card['label'],
  name=None,from_name=None,caveats=[result['notice']],prompt='내가 보는 나와 네가 보는 나, 어떤 부분이 닮았어?')
