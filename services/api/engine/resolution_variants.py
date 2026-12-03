"""Select a distinct next problem from corroborating support/constraint facts."""
from .resolution_cases import Case

SALARY_AUTHORITY=Case(
 '보상은 늘었는데 책임에 필요한 결정권이 없다면?',
 '새로 책임진 결과, 직접 결정할 수 있는 범위, 승인 때문에 멈춘 일을 한 건씩 연결합니다. 단순히 시간이 늘어난 것과 결정권이 없어 반복된 일을 구분합니다.',
 '다음 협의에서는 책임만 줄여 달라고 하기 전에 승인 없이 정할 항목과 승인받아야 할 항목을 구분해 제안합니다. 권한을 바꾸기 어렵다면 그 승인을 전제로 완료 시점과 책임 범위를 정합니다.',
 '역할의 범위를 다시 합의해야 하고 기대한 속도나 보상 조건이 달라질 수 있습니다.',
 '결정권이 충분한데도 지연됐다면 권한 부족으로 설명하지 않습니다.',
 '실제 작업량과 숙련이 걸린 단계를 보고 지원이나 분량을 조정합니다. 상대의 승인 문제와 내가 보완할 일을 섞지 않습니다.')
SAVING_REBOUND=Case(
 '절약한 뒤 미뤄 둔 필수 지출이 몰려온다면?',
 '끝낸 지출과 결제만 뒤로 미룬 지출을 나눕니다. 다음 기간에 꼭 필요한 비용을 포함해도 줄어든 금액이 남는지 확인합니다.',
 '확정된 필수 비용을 먼저 남기고 그 뒤의 잔액으로 목표를 다시 계산합니다. 다음 달로 옮긴 비용을 절약 성과로 합산하지 않습니다.',
 '당초 저축 목표를 낮추거나 달성 시점을 늦춰야 할 수 있습니다.',
 '미뤄 둔 비용이 없는데 잔액이 줄었다면 필수 지출의 이월로 설명하지 않습니다.',
 '실제 입금 변동과 새로 생긴 반복 지출을 분리해 계획에 반영합니다. 효과가 유지된 절약 항목까지 되돌리지 않습니다.')
EXAM_RETENTION=Case(
 '답안의 오류는 줄었는데 시간이 지나면 다시 틀린다면?',
 '바로 다시 푼 답과 간격을 둔 뒤 푼 답을 구분합니다. 같은 문항을 기억한 것인지 같은 원리를 다른 문항에도 적용한 것인지 함께 봅니다.',
 '다음 학습 회차에 풀이를 가린 채 같은 원리의 다른 문항을 풀고, 되살아난 오류 한 단계만 짧게 복습합니다. 이미 유지되는 범위에는 같은 복습량을 다시 배정하지 않습니다.',
 '새 진도를 나갈 시간 일부를 재확인에 써야 합니다.',
 '간격을 둬도 풀이 근거가 유지된다면 기억 부족으로 되돌리지 않습니다.',
 '유지된 범위를 복습 목록에서 줄이고 실제 시험의 시간 제한이나 미학습 범위에 시간을 돌립니다.')
EXAM_SCORING=Case(
 '답안의 오류를 고쳤는데 채점 결과가 달라지지 않는다면?',
 '내가 고친 단계와 실제 감점 항목을 대조합니다. 설명이 길어진 것과 채점 기준의 필수 근거가 포함된 것을 구분합니다.',
 '공개된 채점 기준이나 구체적인 피드백이 있다면 빠진 조건 한 개를 답안에 표시합니다. 기준을 알 수 없다면 점수 원인을 추측하지 말고 확인할 질문으로 남깁니다.',
 '혼자 다시 풀기보다 피드백을 기다릴 시간이 필요할 수 있습니다.',
 '필수 근거를 이미 충족했다면 답을 더 길게 쓰는 문제로 돌아가지 않습니다.',
 '문항 해석·단위·답안 형식처럼 실제로 감점된 지점을 확인합니다. 확인되지 않은 원인 때문에 공부법 전체를 바꾸지 않습니다.')
DIR_ENTRY=Case(
 '좋은 피드백을 받은 작업이 실제 지원 조건도 충족할까요?',
 '호평받은 작업의 장점과 지원하려는 역할의 필수 조건을 나란히 놓습니다. 감상에 가까운 칭찬과 역할의 선발 기준에 맞는 근거를 구분합니다.',
 '부족한 조건 중 기존 작업으로 보여 줄 수 있는 것과 별도 경험이 필요한 것을 나눕니다. 이미 증명된 강점을 더 꾸미기보다 아직 판단할 수 없는 조건 하나를 보완합니다.',
 '좋은 평가를 받았어도 추가 경험이나 지원 대상의 조정이 필요할 수 있습니다.',
 '필수 조건을 충족했는데 결과가 다르다면 같은 준비를 더 쌓으라는 결론을 내리지 않습니다.',
 '실제 받은 피드백과 선발 절차에서 확인 가능한 차이를 먼저 검토합니다. 답을 얻지 못한 부분은 미확정으로 두고 다음 지원의 범위를 정합니다.')

def choose(p,key,route,case):
 from .rule_consultation import choice
 if choice(p,'choice4')=='shared':return case,'shared_cost'
 source=p.facts['role.'+p.source]['value']
 control=p.facts['role.'+p.controller]['value']
 if key=='salary' and route=='cost' and control['season']:return SALARY_AUTHORITY,'constraint_authority'
 if key=='saving' and route=='cost' and control['season']:return SAVING_REBOUND,'deferred_necessities'
 if key=='exam' and route=='record':
  return (EXAM_RETENTION,'retention') if source['mode']=='expressed_rooted' else (EXAM_SCORING,'scoring')
 if key=='dir' and route=='record' and source['mode']=='expressed_rooted':return DIR_ENTRY,'entry_requirements'
 return case,route
