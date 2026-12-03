"""Three short cards; the UI asks one optional fit question after the reading."""
from html import escape

def render(p,stage):
 from .self_knowledge import build,attributes
 from .self_current_problem import topic_key
 from .self_problem_depth import DOMAINS
 from . import rule_reading as rules
 item=build(p)
 opening=item.get('opening')
 _,facts,_=DOMAINS[topic_key(p)]
 if stage=='portrait':
  title=opening['headline'] if opening else item['headline']
  paragraphs=[opening['scene'] if opening else item['inner']]
  label='01 · 내가 보이는 모습'
 elif stage=='0':
  from .personal_portrait import select
  from .self_knowledge_synthesis import position_reading
  title='밖에서는 괜찮은데, 가까운 사이에서 마음이 남는다면?'
  paragraphs=[position_reading(p,select(p)),f'이 대비는 실제 조건인 {facts}와 함께 비교해야 합니다.']
  label='02 · 관계에 따라 달라지는 기준'
 else:
  options=item.get('problem',{}).get('options',[])
  title=options[0]['question'] if options else '같은 행동도 이유에 따라 첫 행동이 달라집니다'
  example=options[0]['reasons'][0] if options else None
  paragraphs=([opening['action']] if opening else [])+[' / '.join(o['label'] for o in options)]
  if example:
   paragraphs.append('예를 들어 “'+example['label']+'”에 해당한다면: '+example.get('base_action',example['action']))
   alternative=options[0]['reasons'][1]
   paragraphs.append('반면 “'+alternative['label']+'”라면: '+alternative.get('base_action',alternative['action']))
  paragraphs.append('내 이유는 무료풀이에서 직접 고를 수 있습니다.')
  label='03 · 내 고민에 적용하기'
 body='<div class="first-reading-teaser" data-complete-first-reading="'+escape(stage)+'" '+attributes(item,include_narrative=False)+'>'
 body+=rules.section(title,*paragraphs)
 if stage=='portrait':
  body+='<details class="reading-evidence"><summary>이 모습을 먼저 읽은 근거</summary><p>'+escape(opening['basis'] if opening else item['basis'])+'</p><p>'+escape(item['caveat'])+'</p></details>'
 body+='<a class="teaser-answer-link" href="/pay?step=d0#free-reading-reason">내 상황의 이유와 첫 행동 읽기 · 무료 <span aria-hidden="true">↗</span></a></div>'
 return dict(label=label,html=body)
