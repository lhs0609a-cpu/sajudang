"""Evidence-selected specialist judgements, separate from interview decisions.

No identity, random seed, or birthday string is used to vary prose. Each lens
selects a hypothesis from calculated inputs, with a concrete disconfirmation.
Counts describe symbols, never measured personality or prediction confidence.
"""
from .chart_synthesis import analyze, section, LABEL, POSITION
from .constants import TEN_GOD_GROUP
from .guard import enforce

VERSION = 'specialist-reading-v1'

# Each row: focus, evidence chapters, three (conclusion, experiment, counterexample).
PROFILES = {
 'pungun': ('버틸 힘과 새로 맡을 일', ('support', 'timing'), (
  ('새 일을 받을 때 도움까지 한 약속으로 묶는 쪽으로 읽소.', '맡으려는 일의 마감 옆에 필요한 사람과 결정권을 함께 적고, 지원이 빠지면 범위를 줄여 보시오.', '도움을 이미 충분히 받고 있다면 지원 부족보다 맡은 일의 목적을 다시 보시오.'),
  ('힘을 더 모으기보다 쌓아 둔 준비를 밖으로 꺼낼 때로 읽소.', '추가로 배우려던 것을 잠시 멈추고 지금 완성할 수 있는 결과 하나를 실제로 보여주시오.', '이미 실행은 충분하고 결과를 받아 줄 곳이 없다면 만드는 양보다 전달할 대상을 바꾸시오.'),
  ('움직일 여지는 있지만 끝낼 범위를 먼저 정할 때로 읽소.', '새 제안을 고를 때 이번에 끝낼 범위와 다음으로 미룰 범위를 함께 정하시오.', '계속 범위만 줄여 아무것도 시도하지 못했다면 작게 시작할 조건부터 확인하시오.'))),
 'baegun': ('계절의 도움과 생활의 버팀목', ('support', 'positions'), (
  ('계절과 가까운 자리의 뒷받침이 함께 잡혀, 환경만 탓하기보다 힘을 쓰는 방향을 살피오.', '비슷한 여건에서 잘된 일과 막힌 일을 비교하고, 목표나 역할이 달랐는지 보시오.', '여건이 실제로 크게 달랐다면 같은 환경이었다는 전제부터 버리시오.'),
  ('계절과 가까운 자리의 도움 여부가 달라, 장소에 따라 달라지는 반응을 살피오.', '집과 바깥에서 같은 일을 할 때 방해받는 시간과 도움받는 방식을 비교하시오.', '어느 장소에서도 같은 반응이면 장소보다 일의 성격을 확인하시오.'),
  ('계절과 가까운 자리에서 도움을 잡기 어려워, 의지보다 주변 조건을 먼저 살피오.', '혼자 해결하던 일에 안내나 동행을 붙여 보고 막히는 지점이 달라지는지 확인하시오.', '도움을 붙여도 달라지지 않으면 목표 자체가 맞는지 다시 보시오.'))),
 'cheongam': ('생각을 결정으로 옮기는 조건', ('pair', 'positions'), (
  ('배우고 확인하는 역할이 표현보다 두드러져, 더 알아보는 일이 결정을 늦추는지 살피오.', '결정을 바꿀 정보만 남기고 나머지 검색을 멈춘 뒤 작은 선택을 실행하시오.', '빠진 정보가 실제 비용이나 책임을 바꾼다면 확인을 생략하지 마시오.'),
  ('표현하고 실행하는 역할이 배움보다 두드러져, 빨리 정한 답의 전제를 살피오.', '이미 정한 답이 틀릴 수 있는 조건 하나를 적고 그 조건부터 확인하시오.', '그 전제까지 확인했다면 결정을 다시 미루는 근거로 쓰지 마시오.'),
  ('배움과 표현 어느 쪽도 더 많지 않아, 정보의 양보다 선택 기준을 살피오.', '선택지마다 지키고 싶은 조건과 포기할 조건을 따로 적어 비교하시오.', '조건을 적어도 선택이 같다면 정보보다 책임을 나눌 방법을 살피시오.'))),
 'sigye': ('긴 흐름과 올해의 연결', ('timing', 'contacts'), (
  ('현재 10년 운이 아직 시작되지 않아, 올해의 주제를 장기 운명으로 늘리지 않소.', '올해 필요한 준비를 현재 생활 일정에 맞추고 먼 시기의 약속은 열어 두시오.', '첫 구간 이전이라는 계산을 능력이나 성숙도의 판단으로 쓰지 마시오.'),
  ('긴 흐름과 올해가 같은 역할을 가리켜, 새 목표보다 미완료된 일을 살피오.', '계속 미뤄 둔 약속 중 지금 마무리할 것을 골라 끝나는 조건을 정하시오.', '그 주제가 실제 생활에 없다면 억지로 미완료 사건을 찾지 마시오.'),
  ('긴 흐름과 올해의 역할이 달라, 기존 계획과 새 요구의 순서를 살피오.', '유지할 장기 계획을 먼저 적고 올해만 필요한 조정을 그 아래에 따로 놓으시오.', '새 요구가 잠깐의 일이면 장기 계획 전체를 바꾸지 마시오.'))),
 'eunbyeol': ('익숙한 방식과 새 요구', ('pair', 'timing'), (
  ('올해 역할이 원래 가장 많은 묶음과 겹쳐, 익숙한 반응을 더 세게 쓰는지 살피오.', '막힌 일에 늘 쓰던 방법을 더하기 전에 다른 방식으로 작은 부분만 시도하시오.', '익숙한 방법이 지금도 잘 통한다면 바꾸기 위한 변화는 필요 없소.'),
  ('올해 역할이 원래 적게 보인 묶음에 들어와, 익숙하지 않은 요청을 배우는 쪽을 살피오.', '새 요청의 예시나 기준을 받아 보고 모르는 부분부터 물으시오.', '이미 해본 일이면 낯선 역할이라는 해석보다 실제 경험을 우선하시오.'),
  ('올해 역할이 원래 있던 여러 힘 중 하나여서, 방법을 늘리기보다 골라 쓰는 쪽을 살피오.', '같은 문제를 해결했던 방법들을 비교하고 이번 조건에 맞는 것만 남기시오.', '방법을 고를 정보가 없으면 먼저 상황을 확인하시오.'))),
 'jeokhyeol': ('가까운 관계의 끌림과 마찰', ('natal', 'positions'), (
  ('가까운 자리와 맞서는 글자가 있어, 끌림의 크기보다 다를 때 지킬 경계를 살피오.', '의견이 다른 작은 일에서 서로 멈춰 달라는 말을 존중하는지 확인하시오.', '글자의 맞섬만으로 다툼이나 이별이 있었다고 정하지 마시오.'),
  ('가까운 자리와 묶이는 글자가 있어, 함께하려는 마음 속 각자의 선택을 살피오.', '함께하기로 한 일 중 혼자 정해도 되는 범위를 서로 말해 보시오.', '서로의 선택을 이미 존중한다면 묶임을 의존으로 해석하지 마시오.'),
  ('가까운 자리에서 직접 맞서거나 묶이는 짝이 없어, 관계 방식 자체를 먼저 살피오.', '좋아하는 표현과 실제 지켜지는 약속을 따로 비교하시오.', '직접 짝이 없다는 것을 인연이 없다는 뜻으로 읽지 마시오.'))),
 'monghwa': ('새로운 곳과 일상의 차이', ('pair', 'positions'), (
  ('기회를 넓히는 역할이 준비보다 두드러져, 새 생활의 비용을 살피오.', '옮긴 뒤의 평범한 하루를 적고 이동·생활·준비에 드는 시간을 확인하시오.', '이미 그 생활을 충분히 경험했다면 상상만 하고 있다고 정하지 마시오.'),
  ('준비와 배움이 기회를 넓히는 역할보다 두드러져, 떠날 준비가 끝없이 늘어나는지 살피오.', '오래 알아본 선택을 짧게 체험해 보고 조사에서 몰랐던 조건을 기록하시오.', '필수 준비가 빠졌다면 체험을 큰 약속으로 바꾸지 마시오.'),
  ('기회와 준비가 같은 비중이어서, 지금을 고쳐도 새 선택이 필요한지 살피오.', '현재 불편 하나를 줄인 경우와 새 생활로 옮긴 경우를 나란히 그려 보시오.', '현재를 개선해도 원하는 것이 남으면 단순한 도피라고 부르지 마시오.'))),
 'seoyeok': ('남의 기준과 내 선택', ('pair', 'support'), (
  ('규칙과 책임의 역할이 내 선택보다 두드러져, 남의 성공 조건을 그대로 받는지 살피오.', '조언한 사람과 내 시간·책임 조건이 다른 부분을 확인하시오.', '조건이 실제로 비슷하면 남의 조언이라는 이유만으로 버리지 마시오.'),
  ('내 선택의 역할이 규칙보다 두드러져, 내 방식이 통하지 않는 조건을 살피오.', '내가 바꿀 수 없는 기준을 먼저 확인하고 그 안에서 바꿀 부분을 고르시오.', '바꿀 수 있는 관행까지 고정된 규칙으로 받아들이지 마시오.'),
  ('내 선택과 외부 기준이 같은 비중이라, 비교 대상의 조건을 먼저 살피오.', '따르고 싶은 사례와 내 조건을 비교한 뒤 작은 범위에서 적용하시오.', '비교할 근거가 없다면 성공담만으로 선택을 굳히지 마시오.'))),
 'paeseon': ('추가할 일과 내려놓을 일', ('pair', 'support'), (
  ('성과·책임의 역할이 준비·자기 몫보다 많아, 더 맡기 전 비울 자리를 살피오.', '새 일을 받을 때 줄이거나 넘길 기존 일을 같은 약속 안에서 정하시오.', '이미 여유가 충분하다면 과부하라는 설명을 강요하지 마시오.'),
  ('준비·자기 몫이 성과·책임보다 많아, 줄이기보다 꺼내 쓸 준비를 살피오.', '이미 갖춘 것을 쓸 작은 일을 시작하고 추가 준비는 필요한 만큼만 하시오.', '준비가 실제로 갖춰지지 않았다면 글자 수로 준비 완료를 대신하지 마시오.'),
  ('두 쪽의 비중이 같아, 일의 개수보다 동시에 끝내려는 순서를 살피오.', '같이 진행하던 일을 순서대로 끝내는 방식으로 바꿔 보시오.', '순서를 바꿔도 부담이 같다면 일의 양 자체를 다시 확인하시오.'))),
 'myeonsang': ('바깥 역할과 가까운 감정', ('positions', 'natal'), (
  ('밖과 가까운 생활의 역할이 같아, 장소가 바뀌어도 같은 기준을 쓰는지 살피오.', '일에서 쓰는 평가 기준을 가까운 사람에게도 적용하는지 돌아보시오.', '장소마다 이미 다른 방식을 쓴다면 같은 글자로 같은 반응을 단정하지 마시오.'),
  ('가까운 자리에 맞섬이 더해져, 속상한 원인과 말을 건넨 대상을 나누어 살피오.', '속상했던 사건과 이야기를 듣는 사람을 구분하고 대화할 목적부터 말하시오.', '감정의 원인이 그 사람에게 있다면 다른 곳의 문제로 돌리지 마시오.'),
  ('밖과 가까운 생활의 역할이 달라, 집에 돌아온 뒤 필요한 방식의 전환을 살피오.', '일을 마친 뒤 바로 답해야 할 말과 쉬고 나서 할 말을 나누시오.', '전환이 이미 편하다면 숨은 감정 문제가 있다고 보지 마시오.'))),
 'wolha': ('표현한 바람과 관계의 규칙', ('pair', 'positions'), (
  ('표현의 역할이 규칙보다 두드러져, 설명의 양보다 서로 합의한 행동을 살피오.', '서운한 이유를 늘어놓은 뒤 다음에 바라는 행동 하나를 분명히 말하시오.', '이미 구체적으로 말했는데 무시됐다면 더 잘 설명할 책임을 혼자 지지 마시오.'),
  ('규칙의 역할이 표현보다 두드러져, 당연히 알 거라 여긴 기대를 살피오.', '상대가 알아주길 기다린 약속 중 말로 전하지 않은 것을 확인하시오.', '분명히 전달한 요구라면 표현 부족으로 돌리지 마시오.'),
  ('표현과 규칙이 같은 비중이라, 말한 뒤 실제로 달라지는지를 살피오.', '합의한 행동을 다시 확인할 때를 정하고 서로 지킨 내용을 보시오.', '합의 자체가 없었다면 약속 위반이라고 단정하지 마시오.'))),
 'hongmae': ('함께 사는 데 드는 몫', ('pair', 'positions'), (
  ('돈·살림의 역할이 자기 몫보다 두드러져, 생활을 챙기느라 내 시간을 놓치는지 살피오.', '함께 쓰는 비용과 보이지 않는 돌봄 시간을 같이 적고 분담을 논의하시오.', '이미 공정하게 나누고 있다면 한쪽이 희생한다고 정하지 마시오.'),
  ('자기 몫의 역할이 돈·살림보다 두드러져, 독립과 공동 책임을 함께 살피오.', '각자 쓸 돈과 함께 부담할 생활비의 경계를 말로 맞추시오.', '독립된 생활이 공동 책임 회피라는 뜻은 아니오.'),
  ('살림과 자기 몫의 비중이 같아, 나눈 양보다 조정할 수 있는지를 살피오.', '한쪽의 일정이 바뀔 때 분담도 다시 정할 수 있는지 확인하시오.', '정확히 반씩 나누는 것이 모든 상황에서 공정한 것은 아니오.'))),
 'yeondam': ('연락할 마음과 상대의 경계', ('positions', 'contacts'), (
  ('올해가 가까운 자리와 맞서므로, 달라진 마음을 바로 연락으로 옮기기 전 목적을 살피오.', '보내려는 말이 전달인지 답을 요구하는 말인지 나누고, 거절이나 차단이 있으면 보내지 마시오.', '글자의 맞섬으로 상대의 마음이나 재회 여부를 판단하지 마시오.'),
  ('올해가 가까운 자리와 묶이거나 반복되어, 떠오른 기억과 현재의 동의를 구분하오.', '추억이 떠올랐다는 사실과 상대가 대화를 원한다는 근거를 따로 보시오. 거절은 그대로 존중하시오.', '기억이 선명하다는 이유로 상대도 같은 마음이라고 읽지 마시오.'),
  ('올해와 가까운 자리의 직접 짝이 없어, 연락의 근거를 현실에서 확인하오.', '상대가 마지막으로 표현한 경계를 먼저 확인하고 답이 없을 때 추가 연락을 멈출 기준을 정하시오.', '직접 짝이 없다는 것으로 연락의 성공이나 실패를 정하지 마시오.'))),
 'hwagyeong': ('말한 의도와 지켜진 행동', ('positions', 'pair'), (
  ('밖과 안의 역할이 같아, 내가 당연하게 여긴 방식의 영향을 살피오.', '좋은 뜻이었다는 설명 다음에 상대가 실제로 확인할 수 있는 행동을 붙이시오.', '상대가 불편을 말하지 않았는데 피해를 입었다고 대신 정하지 마시오.'),
  ('표현이 규칙보다 두드러져, 바꾸자는 말과 지킬 약속 사이를 살피오.', '제안한 변화 중 내가 먼저 지킬 부분을 정하고 실행한 뒤 설명하시오.', '이미 행동을 바꿨다면 설명을 더 늘리는 것으로 해결하려 하지 마시오.'),
  ('밖과 안의 역할이 달라, 같은 말이 다른 기대 속에서 어떻게 들리는지 살피오.', '내가 한 말과 상대가 기대한 행동을 나란히 확인하고 다음 약속을 맞추시오.', '상대의 해석을 듣지 못했다면 오해의 내용을 지어내지 마시오.'))),
 'haengsu': ('만든 성과와 남는 대가', ('pair', 'support'), (
  ('만드는 역할이 돈의 역할보다 두드러져, 결과물과 대가를 잇는 조건을 살피오.', '많이 만든 작업 하나의 범위·수정 횟수·대가가 정해져 있는지 확인하시오.', '이미 적정 대가를 받고 있다면 실력이 돈으로 이어지지 않는다고 정하지 마시오.'),
  ('돈의 역할이 만드는 역할보다 두드러져, 받은 약속을 실제로 끝낼 여력을 살피오.', '늘어난 주문이나 약속을 끝내는 데 필요한 시간과 외부 비용을 먼저 계산하시오.', '납품 여력이 충분하다면 거래가 늘었다는 것 자체를 부담으로 보지 마시오.'),
  ('성과와 대가의 역할이 같은 비중이라, 겉의 매출보다 남는 구조를 살피오.', '완료한 일의 수입에서 비용과 들인 시간을 빼고 계속할 범위를 정하시오.', '글자 수가 같아도 실제 수입과 비용이 같다는 뜻은 아니오.'))),
 'hunjang': ('더 배울 것과 보여줄 것', ('pair', 'support'), (
  ('배움이 표현보다 두드러져, 공부한 것을 평가받는 작은 자리를 살피오.', '자료를 추가하기 전에 지금 아는 것으로 짧은 초안을 끝내 피드백을 받으시오.', '필수 지식이 빠진 작업이면 공개보다 그 부분의 학습을 먼저 하시오.'),
  ('표현이 배움보다 두드러져, 반복하는 실수를 설명할 기초를 살피오.', '최근 고친 부분 중 이유를 설명하지 못하는 것을 골라 원리를 확인하시오.', '기초가 충분하면 계속 공부하라는 말로 실행을 막지 마시오.'),
  ('배움과 표현이 같은 비중이라, 학습과 적용을 번갈아 이어 가는지 살피오.', '새로 배운 내용을 바로 작은 문제에 적용하고 막힌 곳만 다시 배우시오.', '동률은 학습량과 실력이 같다는 측정 결과가 아니오.'))),
 'yakcho': ('일을 마치는 조건과 쉬는 자리', ('support', 'pair'), (
  ('뒷받침이 작게 계산되어, 더 버티는 방법보다 생활의 도움을 살피오.', '오늘 꼭 끝낼 일을 줄이고 나눌 수 있는 책임부터 주변에 말하시오.', '몸의 상태는 글자로 판단하지 않소. 실제 증상과 생활의 어려움은 적절한 의료 도움으로 확인하시오.'),
  ('규칙·책임이 표현보다 두드러져, 쉬는 중에도 남아 있는 의무를 살피오.', '일을 끝낸 뒤 응답할 요청과 다음에 처리할 요청을 구분하시오.', '이미 휴식 경계가 있다면 사주를 이유로 문제가 있다고 정하지 마시오.'),
  ('일을 더 해내는 힘보다 끝내는 기준을 살피는 쪽이오.', '하던 일을 마칠 기준을 정하고 남은 생각은 메모한 뒤 일에서 떨어져 보시오.', '쉬어도 불편이 지속되면 사주 풀이로 원인을 대신하지 마시오.'))),
 'ilgwan': ('계산으로 말할 수 있는 범위', ('positions', 'support'), (
  ('출생 시간이 없어 확인한 세 자리 안에서만 결론을 좁히오.', '지금 풀이의 조건을 실제 경험에 대고 맞지 않는 부분을 표시하시오. 출생 시간을 알게 되면 다시 비교하시오.', '시간이 비었다고 임의의 시각을 넣어 확신을 만들지 마시오.'),
  ('가장 많은 역할이 동률이므로, 한 가지 성격으로 정하지 않고 조건을 비교하오.', '서로 다른 설명 중 어떤 상황에서 어느 쪽이 나타나는지 사례를 나누시오.', '동률 중 하나만 맞는다고 다른 역할이 없다고 정하지 마시오.'),
  ('확인한 역할의 차이는 있지만, 계산 사실과 생활의 추정을 따로 보오.', '풀이에서 계산한 글자와 실제로 확인해야 할 사건을 구분해 표시하시오.', '구성이 뚜렷해도 실제 사건까지 확인된 것은 아니오.'))),
 'nopa': ('처음의 의무와 지금의 생활', ('positions', 'natal'), (
  ('바깥 역할과 가까운 생활이 같아, 오래 지켜 온 기준이 지금도 필요한지 살피오.', '예전에는 도움이 됐던 약속 중 지금도 유지할 이유가 있는 것을 골라 보시오.', '오래됐다는 이유만으로 그 약속이 낡았다고 보지 마시오.'),
  ('가까운 자리에 맞섬이 있어, 과거의 약속과 지금 생활을 함께 지킬 조건을 살피오.', '고마웠던 마음과 앞으로 감당할 수 있는 범위를 따로 말하시오.', '글자의 맞섬을 가족과의 실제 불화로 옮기지 마시오.'),
  ('바깥 역할과 가까운 생활이 달라, 타인의 기대와 내 일상을 나누어 살피오.', '주변에는 좋은 선택이라도 내 하루에 무엇을 요구하는지 적어 보시오.', '주변 기대와 내 뜻이 이미 같다면 갈등을 만들어 낼 필요는 없소.'))),
 'dongja': ('오늘 감당할 수 있는 작은 선택', ('support', 'pair'), (
  ('뒷받침이 작게 잡혀, 오늘은 해결할 양보다 도움받을 일을 고르는 쪽이오.', '혼자 붙잡은 일 중 누군가에게 물어보거나 맡길 수 있는 것 하나만 고르시오.', '도움이 필요 없고 여유가 있다면 더 쉬어야 한다고 강요하지 마시오.'),
  ('준비의 역할이 실행보다 커, 오늘 끝낼 아주 작은 결과를 고르는 쪽이오.', '생각하던 일의 가장 작은 부분만 끝내고 오늘은 거기서 멈춰도 되오.', '지금 쉬고 싶다고 답했다면 작은 결과조차 숙제로 만들지 마시오.'),
  ('움직이는 역할이 준비보다 작지 않아, 오늘 더할 일보다 마칠 일을 고르는 쪽이오.', '벌여 둔 일에서 끝낼 것 하나만 남기고 나머지는 다시 볼 때로 옮기시오.', '실제로 벌여 둔 일이 없다면 할 일을 새로 만들어 내지 마시오.'))),
}


def decide(f, lens_id):
    """Return only the selected branch and the exact evidence used to select it."""
    s = analyze(f)
    g = s['groups']
    b, x, m, o, i = (g[k] for k in ('비겁', '식상', '재성', '관성', '인성'))
    day_clash = any(p['kind'] == 'clash' and '일주' in (p['left'], p['right']) for p in s['natal_contacts'])
    day_join = any(p['kind'] == 'join' and '일주' in (p['left'], p['right']) for p in s['natal_contacts'])
    day_year = [p['kind'] for p in s['year_contacts'] if p['position'] == '일주']
    same = s['month_role'] == s['private_role']
    annual_count = g[s['year_group']]
    compare = lambda a, z: 0 if a > z else 1 if a < z else 2
    branches = {
      'pungun': 0 if f.strength == '신약' else 1 if f.strength == '신강' and s['year_group'] in ('비겁','인성') else 2,
      'baegun': 0 if f.deuk_ryeong and f.deuk_ji else 1 if f.deuk_ryeong != f.deuk_ji else 2,
      'cheongam': compare(i, x), 'sigye': 0 if not s['period_group'] else 1 if s['period_group'] == s['year_group'] else 2,
      'eunbyeol': 0 if annual_count == max(g.values()) else 1 if annual_count == min(g.values()) else 2,
      'jeokhyeol': 0 if day_clash else 1 if day_join else 2,
      'monghwa': compare(m, i), 'seoyeok': compare(o, b), 'paeseon': compare(m+o, b+i),
      'myeonsang': 0 if same else 1 if day_clash else 2,
      'wolha': compare(x, o), 'hongmae': compare(m, b),
      'yeondam': 0 if 'clash' in day_year else 1 if day_year else 2,
      'hwagyeong': 0 if same else 1 if x > o else 2, 'haengsu': compare(x, m), 'hunjang': compare(i, x),
      'yakcho': 0 if f.strength == '신약' else 1 if o > x else 2,
      'ilgwan': 0 if not f.hour_known else 1 if f.top_ten_god_tied else 2,
      'nopa': 0 if same else 1 if day_clash else 2,
      'dongja': 0 if f.strength == '신약' else 1 if i > x else 2,
    }
    # Keep evidence minimal and relevant: no chart fingerprint disguised as insight.
    group_inputs = {
      'cheongam': ('인성','식상'), 'monghwa': ('재성','인성'), 'seoyeok': ('관성','비겁'),
      'paeseon': ('재성','관성','비겁','인성'), 'wolha': ('식상','관성'),
      'hongmae': ('재성','비겁'), 'haengsu': ('식상','재성'), 'hunjang': ('인성','식상'),
      'hwagyeong': ('식상','관성'), 'yakcho': ('관성','식상'), 'dongja': ('인성','식상'),
    }
    inputs = {k: g[k] for k in group_inputs.get(lens_id, ())}
    if lens_id in ('pungun','yakcho','dongja'):
        inputs['strength'] = f.strength
    if lens_id == 'pungun': inputs['year_group'] = s['year_group']
    if lens_id == 'baegun': inputs.update(season_support=f.deuk_ryeong, day_support=f.deuk_ji)
    if lens_id == 'sigye': inputs.update(period_group=s['period_group'], year_group=s['year_group'])
    if lens_id == 'eunbyeol': inputs.update(groups=g, year_group=s['year_group'])
    if lens_id in ('myeonsang','hwagyeong','nopa'):
        inputs.update(month_role=s['month_role'], private_role=s['private_role'])
    if lens_id in ('jeokhyeol','myeonsang','nopa'):
        inputs['day_contacts'] = [p for p in s['natal_contacts'] if '일주' in (p['left'], p['right'])]
    if lens_id == 'yeondam': inputs['year_day_contacts'] = [p for p in s['year_contacts'] if p['position']=='일주']
    if lens_id == 'ilgwan': inputs.update(hour_known=f.hour_known, top_ten_god_tied=f.top_ten_god_tied)
    focus, chapters, options = PROFILES[lens_id]
    branch = branches[lens_id]
    verdict, action, counter = options[branch]
    return dict(version=VERSION, lens_id=lens_id, branch=branch, focus=focus,
                chapters=chapters, inputs=inputs, verdict=verdict, action=action, counter=counter)


def evidence(d):
    """Readable proof of branch selection, including absent and tied evidence."""
    from .pungun_timing import EASY
    lines = []
    for key, value in d['inputs'].items():
        if key in LABEL:
            lines.append(f'{LABEL[key]}에 해당하는 글자 {value}개')
        elif key == 'strength': lines.append('전체 강약 계산: '+value)
        elif key in ('year_group','period_group'):
            lines.append(('올해의 역할: ' if key=='year_group' else '현재 10년 운의 역할: ')+(LABEL[value] if value else '첫 구간 진입 전'))
        elif key in ('season_support','day_support'):
            lines.append(('계절의 도움: ' if key=='season_support' else '가까운 자리의 도움: ')+('있음' if value else '잡히지 않음'))
        elif key in ('month_role','private_role'):
            lines.append(('달의 윗글자: ' if key=='month_role' else '날의 아랫글자: ')+EASY[value][0])
        elif key == 'hour_known': lines.append('출생 시간 '+('확인' if value else '미상 · 시간 자리는 제외'))
        elif key == 'top_ten_god_tied': lines.append('가장 많은 역할 '+('동률' if value else '단독'))
        elif key == 'groups': lines.extend(f'{LABEL[g]}에 해당하는 글자 {n}개' for g,n in value.items())
        elif key in ('day_contacts','year_day_contacts'):
            if not value: lines.append(('태어난 글자끼리' if key=='day_contacts' else '올해와 태어난 글자 사이')+' 가까운 자리의 직접 짝 없음')
            for p in value:
                where = POSITION[p['left']]+'·'+POSITION[p['right']] if key=='day_contacts' else '올해·'+POSITION[p['position']]
                lines.append(where+': '+{'clash':'서로 맞서는 짝','join':'서로 묶이는 짝','repeat':'같은 글자'}[p['kind']])
    return ' / '.join(lines)+'.'


def render(d, *, part='core'):
    if part == 'core':
        body = section(d['focus'], d['verdict']) + section('이 판단에 사용한 사주 근거', evidence(d))
    elif part == 'action':
        body = section('이 관점에서 먼저 해볼 일', d['action']) + section('이 해석을 바꿔야 할 때', d['counter'])
    else:
        raise ValueError('Unknown specialist reading part')
    return enforce(body, {'cut':'specialist:'+d['lens_id']})
