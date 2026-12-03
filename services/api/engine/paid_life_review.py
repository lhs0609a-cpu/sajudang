"""Age-aware timelines and a retrospective that does not repeat the timeline."""
from html import escape
from . import rule_reading as r
from .rule_consultation import frame
from .constants import TEN_GOD_GROUP, ten_god

LIFE = {
 '비겁': ('내 선택과 주변의 기준', '놀이·친구 관계에서 스스로 정한 것과 어른이 정한 것을 구분합니다.', '진학·활동에서 내 선택과 주변 기대가 같았는지 돌아봅니다.'),
 '식상': ('생각을 표현하고 시도하는 방식', '질문하거나 만들어 본 것을 어른이 어떻게 받아줬는지, 기억나는 장면만 봅니다.', '배운 것을 직접 해본 경험과 평가받은 경험을 구분합니다.'),
 '재성': ('쓸 수 있는 자원과 분담', '용돈·물건·시간을 누가 정하고 나눴는지 봅니다.', '학업과 활동에 필요한 시간·비용 중 스스로 정할 수 있었던 범위를 봅니다.'),
 '관성': ('정해진 규칙과 맡은 역할', '가정·학교의 규칙을 배운 경험과 그 규칙을 바꿀 수 있었는지를 구분합니다.', '학교·집단의 기준과 내가 맡은 역할을 비교합니다. 성인의 직장 책임으로 바꿔 읽지 않습니다.'),
 '인성': ('배움과 도움을 받는 방식', '새로운 것을 배울 때 누구에게 물어볼 수 있었는지 돌아봅니다.', '자료를 이해한 것과 도움을 구해 실제로 해결한 것을 나눠 봅니다.'),
}

def group(f,d):
 return TEN_GOD_GROUP[ten_god(d['gz'][0],f.day_gan)]

def stage_text(f,p,d):
 start=d['start_age'];end=start+9;g=group(f,d)
 if r.boundary_action(p):return ('성장기' if start<18 else '성인기'),'계산한 역할만 표시합니다. 지금 선택한 경계를 바꾸거나 과제를 더하지 않습니다.'
 if end<13:return '어린 시절',LIFE[g][1]
 if start<18:
  text=LIFE[g][1] if start<13 else LIFE[g][2]
  if end>=18:text+=' 성인기에 걸치는 뒤쪽 기간은 실제 진학·일·생활 경험이 있었던 범위에서만 별도로 비교합니다.'
  return '성장기'+('·성인기 경계' if end>=18 else ''),text
 if end<f.age:
  return '지나온 성인기',f'{LIFE[g][0]}에 관한 실제 경험이 있었는지 봅니다. 지금 고른 고민이 그때도 있었다고 가정하지 않습니다.'
 obj=frame(p,g)
 return ('현재 구간' if start<=f.age else '앞으로의 구간'),f'이번 고민에서는 {r.particle(obj.finish,("을","를"))} 살핍니다. 확인할 자료는 {obj.document}입니다. 실제로 해당 선택을 할 때만 적용합니다.'

def timeline(f,p):
 body=r.section('연령과 선택할 수 있었던 범위를 함께 봅니다',
  '이 표는 사건의 예언이나 과거 사실의 기록이 아닙니다. 각 구간의 계산상 주제와 그 나이에 가능한 비교를 나눴습니다. 과거 구간에는 현재 고민을 소급하지 않습니다.')
 rows=[]
 topic={ident.split('.')[1]:row['value']['option_id'] for ident,row in p.facts.items() if ident.startswith('input.')}
 for d in f.daeun:
  q=r.analyze(f,p.packet['character']['id'],p.packet['concern'],topic,incoming=d['gz'])
  hits=q.facts['period.requested']['value']['contacts']
  connections=' · '.join(hit['position']+' '+{'join':'합','clash':'충','repeat':'반복'}[hit['relation']] for hit in hits) or '직접적인 합·충·반복 없음'
  g=group(f,d);start=f.birth_year+d['start_age'];stage,question=stage_text(f,p,d)
  v=p.facts['role.'+g]['value']
  placement=f'원국: {r.MODE_WORD[v["mode"]]} · '+('태어난 달의 중심' if v['season'] else '태어난 달의 중심과는 구분')
  rows.append('<tr>'+''.join('<td>'+escape(x)+'</td>' for x in (
   f'{start}~{start+9}년 · {d["start_age"]}~{d["start_age"]+9}세 · {d["gz"]}',
   stage,ten_god(d['gz'][0],f.day_gan)+' · '+LIFE[g][0]+' / '+placement+' / 원국과의 연결: '+connections,question))+'</tr>')
 body+='<div class="reading-comparison-table" tabindex="0" role="region" aria-label="연령별 대운 비교"><table class="reading-facts"><thead><tr><th>기간·나이</th><th>생활 단계</th><th>계산한 주제</th><th>적용할 범위</th></tr></thead><tbody>'+''.join(rows)+'</tbody></table></div>'
 return body

def retrospective(f,p):
 past=[d for d in f.daeun if d['start_age']+10<=f.age]
 if not past:return r.section('아직 끝난 대운 구간이 없습니다','과거 대운을 비교할 자료가 생기기 전에는 실제로 확인한 경험을 기준으로 읽습니다.')
 last=past[-1];g=group(f,last);start=f.birth_year+last['start_age']
 body=r.section('과거를 맞추는 대신, 지금의 해석을 검증합니다',
  f'가장 최근에 끝난 {start}~{start+9}년을 먼저 봅니다. 계산상 비교 주제는 {LIFE[g][0]}입니다. 그 시기에 특별한 사건이 있었다고 가정하지 않습니다.')
 if len(past)>1:
  prev=past[-2];pg=group(f,prev);ps=f.birth_year+prev['start_age']
  body+=r.section('바로 앞 구간과 무엇을 비교할까?',
   f'{ps}~{ps+9}년의 주제는 {LIFE[pg][0]}입니다. '+
   ('계산상 주제가 같으므로 같은 문장을 두 번 증거로 세지 않습니다. 역할이나 선택권이 실제로 달라졌는지부터 봅니다.' if pg==g else
    '두 주제가 다르더라도 사건이 달랐다는 결론은 아닙니다. 비슷한 선택을 했던 실제 장면이 있을 때만 대응 방식을 비교합니다.'))
 _,context=stage_text(f,p,last)
 body+=r.section('당시의 나이에 맞춰 남길 것',context)
 if r.boundary_action(p):return body+r.section('지금은 회고 과제를 추가하지 않습니다',r.boundary_action(p))
 return body+r.section('해석과 맞았던 장면만 고르지 않습니다',
  '비슷한 요구를 받았지만 결과가 달랐던 두 장면이 기억난다면, 당시 내 선택권·받은 도움·상대의 반응을 나눠 봅니다. 기억나지 않으면 빈칸으로 둡니다.',
  '결과가 달라진 이유가 실제 역할이나 환경의 변화로 설명된다면 그 사실을 먼저 남깁니다. 시기 해석이 모든 차이를 설명한 것으로 계산하지 않습니다.')+r.section('지금 가져올 것과 가져오지 않을 것',
  '다시 쓸 수 있는 것은 당시 효과가 확인된 방식입니다. 지금도 같은 권한과 자원이 있는지 확인한 뒤 가져옵니다. 예전에 참아서 넘어간 방식이라면 성공으로 기록하기 전에 그때 남은 부담까지 봅니다.',
  '맞지 않았던 장면은 해석을 수정할 자료입니다. 같은 설명에 기억을 맞추기보다, 현재 선택에서 확인해야 할 사실을 바꿉니다.')

def self_report(p,axis4):
 if not axis4:return ''
 body=r.section('직접 고른 성격 유형과 실제 선택은 따로 봅니다',
  f'입력한 유형은 {axis4}입니다. 자기보고를 사주 계산으로 검증하거나 두 분류가 일치한다고 판정하지 않습니다.')
 if r.boundary_action(p):return body+r.section('현재의 선택을 우선합니다',r.boundary_action(p))
 preferences={
  'E':('사람과 이야기하며 정리하는 편','대화에서 명확해진 것과 상대에게 맞추느라 바뀐 판단'),
  'I':('혼자 정리할 시간이 필요한 편','생각을 정리하는 시간과 필요한 답을 전하지 않은 시간'),
  'S':('구체적인 경험과 자료를 보는 편','이미 확인한 사실과 새 상황이라 아직 확인하지 못한 사실'),
  'N':('가능성과 전체 방향을 보는 편','가능한 이야기와 현재 자료로 지지되는 선택'),
  'T':('일관된 기준을 먼저 보는 편','논리적으로 맞는 조건과 관련된 사람이 실제로 동의한 조건'),
  'F':('관계와 영향을 먼저 보는 편','상대를 이해하는 것과 내가 감당할 범위에 동의하는 것'),
  'J':('미리 정리하고 결정하는 편','이미 정한 계획과 새 사실 때문에 바꿔야 하는 부분'),
  'P':('여지를 두고 조정하는 편','선택지를 열어 둘 이익과 결정을 미룰 때 늘어나는 부담')}
 for ch in axis4.upper():
  if ch in preferences:
   label,distinction=preferences[ch]
   body+=r.section(label+'이라고 느낀다면',distinction+'을 구분합니다. 실제 행동이 이 선호와 다르면 행동을 우선합니다.')
 return body+r.section('이번 고민에서 비교할 실제 장면',
  f'{frame(p).document}에서 결정을 내린 장면 하나를 놓고, 내가 편한 방식이 필요한 정보를 얻는 데 도움이 됐는지 봅니다. 유형의 장단점을 새 결론으로 붙이는 대신 실제 선택에 도움이 된 방식만 남깁니다.')
