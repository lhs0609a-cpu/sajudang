"""Paid, evidence-updatable decision brief. Real answers override chart order."""
from hashlib import sha256
from . import rule_reading as r
from .paid_decision_brief import select, CASES
from .paid_chart_thesis import select as thesis
from .paid_followup_cases import STEPS

QUESTIONS={
 'salary':('평가 날짜·결정권자·반영할 성과를 확인했나요?','그 성과를 낼 업무 범위와 우선순위를 합의했나요?'),
 'money':('가격에 포함된 결과와 수정 범위를 확인했나요?','추가 요청을 원래 작업과 나눠 처리할 수 있나요?'),
 'saving':('같은 기간의 입금과 비정기 지출까지 맞췄나요?','공동 비용을 포함해 실제로 조정할 항목을 정했나요?'),
 'invest':('원금·평가액·확정 손익·비용을 구분했나요?','확정된 지급 약속과 현재 사용할 자금을 따로 확인했나요?'),
 'work':('최종 승인자와 완료 기준을 같은 내용으로 확인했나요?','응답 기한과 지연될 때 바꿀 범위를 정했나요?'),
 'exam':('공식 평가 기준에 맞춰 어디에서 막히는지 확인했나요?','막힌 부분을 연습할 시간과 피드백을 확보했나요?'),
 'love':('서로 원하는 행동과 동의한 범위를 확인했나요?','서로 동의한 약속을 지킬 여건이 있나요?'),
 'people':('내가 맡기로 동의한 일과 끝나는 시점을 밝혔나요?','다음 담당과 넘길 일을 실제로 나눌 수 있나요?'),
 'dir':('관심 분야에서 반복하는 실제 작업을 확인했나요?','기존 생활을 유지하며 시험할 시간과 비용이 있나요?'),
 'health':('비워 둔 시간에 스스로 더한 일과 외부 요청을 구분했나요?','줄이기 어려운 요청을 나누거나 도움받을 여건이 있나요?'),
 'real_estate':('후보의 자료·반복 비용·이동 조건을 확인했나요?','함께 영향을 받는 사람과 비용·이동 부담을 합의했나요?'),
}

WORDS={
 'salary':('평가 날짜와 결정권자, 반영할 성과를 함께 확인하고 싶습니다.','새 목표를 지키려면 기존 업무 중 무엇을 줄일지 정하고 싶습니다.','합의한 평가 항목과 실제 반영된 항목을 나란히 확인하고 싶습니다.'),
 'money':('이 금액에 포함된 결과와 수정 범위를 먼저 맞추고 싶습니다.','원래 범위와 추가 요청을 나눠 일정과 금액을 협의하고 싶습니다.','처음 약속과 실제 받은 금액, 투입한 시간을 함께 비교하겠습니다.'),
 'saving':('같은 기간의 실제 입금과 비정기 비용까지 맞춰 보겠습니다.','함께 쓰는 비용 중 각자 바꿀 수 있는 몫을 나누고 싶습니다.','목표 금액보다 실제 유지한 금액과 다시 꺼낸 이유를 확인하겠습니다.'),
 'invest':('원금과 평가액, 확정 손익, 비용을 따로 확인하겠습니다.','확정된 지급일과 현재 사용 가능한 자금을 먼저 구분하겠습니다.','이전과 이번의 입출금과 비용을 같은 기준으로 비교하겠습니다.'),
 'work':('최종 승인자와 완료 기준을 한 가지 내용으로 맞추고 싶습니다.','답이 필요한 기한과 지연될 때 바꿀 범위를 정하고 싶습니다.','원래 기준을 충족하지 못한 부분과 중간에 추가된 요청을 나누겠습니다.'),
 'exam':('공식 기준에 맞춰 자료 없이 풀 때 처음 막히는 곳을 확인하겠습니다.','확인한 약점을 연습할 시간과 피드백 받을 방법을 정하겠습니다.','외운 답과 다른 문제에서도 설명할 수 있는 원리를 구분하겠습니다.'),
 'love':('서로 대화할 의사가 있다면 원하는 행동과 동의할 수 있는 범위를 묻고 싶어요.','서로 동의한 약속을 실제로 지킬 수 있는 조건을 이야기하고 싶어요.','서로 동의했던 내용과 이후의 행동을 나란히 보고 싶어요.'),
 'people':('제가 맡기로 한 범위와 언제까지인지 먼저 분명히 하고 싶어요.','다음에 누가 맡고 어떤 자료를 넘길지 정하고 싶어요.','실제로 맡은 일이 동의한 범위 안이었는지 확인하고 싶어요.'),
 'dir':('좋은 결과뿐 아니라 반복해서 하는 작업을 확인하겠습니다.','생활을 유지하면서 시험할 수 있는 시간과 비용부터 정하겠습니다.','직접 해본 작업의 경험과 생활 조건을 구분해 다음 선택을 보겠습니다.'),
 'health':('쉬는 시간에 스스로 더한 일과 외부 요청을 따로 보겠습니다.','지금 줄이기 어려운 요청을 다른 사람과 나눌 수 있는지 묻겠습니다.','비운 시간과 실제 남은 부담을 비교하되 기록 자체가 부담이면 생략하겠습니다.'),
 'real_estate':('설명으로 들은 조건과 자료나 현장에서 확인한 조건을 나누겠습니다.','함께 영향을 받는 비용과 이동 부담을 각자 감당할 수 있는지 묻겠습니다.','확인한 조건과 실제 생활에서 중요했던 조건의 차이를 살펴보겠습니다.'),
}

def build(p):
 from .paid_signature import build as signature
 item=select(p);chart=thesis(p)
 if not item or not chart:return None
 key=item['key'];case=item['case'];steps=STEPS[key]
 questions=[dict(id='criteria',text=QUESTIONS[key][0]),dict(id='capacity',text=QUESTIONS[key][1]),
            dict(id='result',text='위 조건대로 진행한 뒤 비교할 실제 결과가 있나요?')]
 # The recommendation is explicitly a reading order, not a report of user facts.
 reasons=[dict(label=label,text=r.proof(p,g),evidence_id='role.'+g)
          for label,g in [('출발점',p.source),('원하는 결과',p.target),('함께 지킬 조건',p.controller)]]
 outcomes={}
 for route,idx in [('clarify',0),('conditions',1),('review',2)]:
  step=steps[idx]
  outcomes[route]=dict(title=step.question,action=step.action,cost=step.cost,
     switch=step.switch,say=step.say)
 # Clarification answers do not imply that the hypothetical follow-up event
 # (a changed promise, failed attempt, or record mismatch) actually happened.
 baseline=CASES[key]
 outcomes['clarify'].update(title='먼저 확인할 기준이 남아 있습니다',action=baseline.a_when,cost=baseline.a_cost,
   switch='이 기준을 실제로 확인했다면 첫 번째 답을 바꾸고, 실행 여건이 갖춰졌는지로 판단을 옮깁니다.')
 outcomes['conditions'].update(title='기준보다 실행 여건을 조정할 차례입니다',action=baseline.b_when,cost=baseline.b_cost,
   switch='실행 여건도 확인되면 두 번째 답을 바꿉니다. 기준 자체가 바뀌었다면 첫 번째 항목으로 돌아갑니다.')
 outcomes['review'].update(title='결과가 나온 뒤에는 원인을 나누어 봅니다',action=baseline.result,
   cost='같은 기준으로 비교할 자료를 다시 찾는 시간이 듭니다. 한 번의 결과를 성격이나 운 전체의 문제로 확대하지 않습니다.')
 for route,words in zip(('clarify','conditions','review'),WORDS[key]):outcomes[route]['say']=words
 outcomes['try']=dict(title='확인한 조건으로 한 건을 진행하고 결과를 봅니다',
   action='앞의 두 조건을 확인했고 아직 결과는 없다고 답했습니다. 이미 정한 범위 안에서 한 건을 진행한 뒤, 아래 비교 자료에서 실제로 달라진 항목을 봅니다. 합의나 준비를 처음부터 반복할 단계는 아닙니다.',
   cost='결과가 나오기까지 시간과 실행 비용이 듭니다. 확인된 조건이 있다는 사실이 원하는 결과를 보장하지는 않습니다.',
   switch='진행 중 기준이나 감당할 범위가 달라지면 그 항목을 다시 선택해 판단표를 갱신합니다.',
   say='이미 확인한 조건은 유지하고, 이번에 달라진 결과와 추가 부담을 나누어 보겠습니다.')
 # No therapeutic, trading, or contract action is inferred from completing a checklist.
 if key in ('invest','health','real_estate'):
  outcomes['try']['action']='확인한 자료로 조건의 비교를 이어갑니다. 이 표의 완료는 거래·계약·치료를 실행하라는 권고가 아닙니다. 실제 결정은 해당 자료와 필요한 전문가의 검토를 기준으로 합니다.'
 outcomes['unknown']=dict(title='아직 확인하지 못한 항목을 남겨 둡니다',
   action='모르는 답을 부정이나 동의로 바꾸지 않습니다. 위에서 미확인으로 둔 항목 중 답에 따라 선택이 달라질 한 가지부터 확인합니다.',
   cost='결론이 늦어질 수 있습니다. 확인 전에는 예상한 약속이나 결과를 확정된 것으로 계산하지 않습니다.',
   switch='확인한 사실이 생기면 해당 답만 바꿉니다. 선택했던 답은 출생 정보에서 추측한 사실이 아닙니다.',
   say='제가 확인한 부분과 아직 답을 받지 못한 부분을 나눠 이야기하겠습니다.')
 return dict(id=sha256((p.packet['fingerprint']+r.VERSION).encode()).hexdigest()[:24],version=1,
  question=baseline.question,headline=chart['title'],interpretation=chart['insight'],priority=chart['priority'],
  first_check={'A':'criteria','B':'capacity','trial':'result'}[item['route']],
  context_reason=item['reason'],evidence=reasons,questions=questions,outcomes=outcomes,
  reading=chart['depth'],signature=signature(p),
  record=baseline.record,scope=r.scope(p),
  rules=[dict(when={'criteria':'no'},outcome='clarify'),
         dict(when={'criteria':'yes','capacity':'no'},outcome='conditions'),
         dict(when={'criteria':'yes','capacity':'yes','result':'no'},outcome='try'),
         dict(when={'criteria':'yes','capacity':'yes','result':'yes'},outcome='review')])
