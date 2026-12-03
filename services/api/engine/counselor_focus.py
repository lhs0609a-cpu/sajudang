"""Authored counseling methods, grounded in the current concern and chart.

These are conditional examples, not inferred biographies. The same method
supplies the opening, free answer and an actual entitled comparison chapter.
No paid procedure is serialized into the free reading or its question spec.
"""
from dataclasses import dataclass
from html import escape
from pathlib import Path
import json

SESSIONS = json.loads(Path(__file__).with_name("counselor_sessions.json").read_text(encoding="utf-8"))


@dataclass(frozen=True)
class Method:
    question: str
    scene: str
    answer: str
    action: str
    next_question: str
    a: str
    b: str
    stop: str


METHODS = {
    'baegun': Method(
        '더 채워야 할까요, 이미 넘친 것을 덜어야 할까요?',
        '부족한 준비를 채우려고 시작했는데 확인할 목록만 늘고 실제 선택은 미뤄지는 장면을 생각해보세요.',
        '더 준비할 항목보다, 답을 알면 선택이 달라지는 빈칸 하나를 먼저 남깁니다.',
        '“{finish}”에 관해 아직 모르는 것 하나와 이미 확인한 것 하나를 나눠 적어보세요.',
        '빈칸 하나를 확인했는데도 결정이 안 된다면, 더 알아볼까요, 준비를 멈출까요?',
        '새로 확인한 사실 때문에 가능한 선택이 달라졌다면, 그 사실과 직접 연결된 질문 하나만 더 확인합니다. 확인 범위를 넓히는 만큼 결정이 늦어지는 비용도 함께 적습니다.',
        '같은 답을 다시 확인하고 있고 가능한 선택도 그대로라면, 자료를 더 모으기보다 작은 시도의 범위와 중단 조건을 정합니다. 불확실성이 완전히 없어지는 날을 시작 조건으로 두지 않습니다.',
        '핵심 조건이 실제로 바뀌었거나 되돌릴 수 없는 부담이 발견되면 작은 시도도 보류하고 그 조건부터 다시 확인합니다.'),
    'cheongam': Method(
        '익숙하게 잘하는 방식이 이번에도 답일까요?',
        '예전에는 통했던 방법을 더 열심히 쓰는데 이번 상대나 상황에서는 결과가 달라지는 장면입니다.',
        '잘하는 방법을 버리기 전에, 그 방법이 통했던 조건이 지금도 있는지 비교합니다.',
        '예전에 {finish_object} 확인했던 한 번과 지금을 놓고 달라진 조건 하나를 적어보세요.',
        '예전 방식이 통하지 않을 때, 방법을 고칠까요, 적용할 자리를 바꿀까요?',
        '기준과 여건은 같은데 실행 과정에서 빠진 단계가 확인되면, 그 단계만 보완해 같은 크기로 다시 시도합니다. 전부 새로 시작하는 데 드는 시간을 먼저 쓰지 않습니다.',
        '상대의 기준이나 사용할 수 있는 시간이 바뀌었다면, 익숙한 방식을 더 세게 밀지 말고 새 조건에 맞는 범위를 합의합니다. 잘하던 일을 줄여야 하는 아쉬움도 선택의 비용입니다.',
        '두 번의 결과만으로 능력 전체를 판정하지 않습니다. 비교한 조건이 서로 다르면 방법의 성공과 실패를 단정하지 않습니다.'),
    'sigye': Method(
        '기다리는 동안 무엇이 달라져야 하나요?',
        '다음 시기가 오면 움직이겠다고 정했지만, 그때 무엇이 준비돼 있어야 하는지는 비어 있는 장면입니다.',
        '날짜가 지나는 것과 실행할 조건이 갖춰지는 것을 따로 봅니다.',
        '{finish_object} 확인할 날짜 옆에, 그날까지 실제로 받아야 할 답 하나를 적어보세요.',
        '정한 날이 왔는데 답이 없다면, 더 기다릴까요, 계획의 범위를 바꿀까요?',
        '답할 담당자와 다음 확인 날짜가 새로 정해졌다면 그때까지 유지할 최소 범위를 정합니다. 기다리는 동안 포기하는 다른 일정도 함께 확인합니다.',
        '날짜만 반복해서 미뤄지고 새 정보가 없다면 기대한 답을 확정 조건에서 빼고 현재 가능한 범위로 계획을 다시 잡습니다. 기다림을 끝내는 것과 관계를 끊는 것을 같은 선택으로 묶지 않습니다.',
        '사주의 구간 변화만으로 상대의 답이나 결과를 예상하지 않습니다. 확인된 일정과 조건이 없으면 실행 시점을 확정하지 않습니다.'),
    'eunbyeol': Method(
        '충분히 설명했는데, 원하는 답도 물었나요?',
        '내 사정은 길게 말했는데 상대가 무엇에 답해야 하는지는 남겨두지 않은 대화를 떠올려보세요.',
        '이해받고 싶은 마음과 상대에게 요청할 행동을 두 문장으로 나눕니다.',
        '“{finish}”에 대해 상대가 예·아니오 또는 가능한 범위로 답할 수 있는 질문 하나를 써보세요.',
        '분명히 물었는데 답이 흐리다면, 설명을 더할까요, 답할 범위를 좁힐까요?',
        '상대가 질문의 뜻을 다르게 이해했다면 최근 장면 하나로 뜻을 맞추고 원하는 답을 다시 묻습니다. 과거 사례를 전부 꺼내 대화를 길게 만들지는 않습니다.',
        '질문의 뜻은 알지만 답할 수 없다고 한다면 가능한 범위와 답할 시점을 묻습니다. 더 설득하면 동의할 것이라는 기대 대신 지금 확인된 답으로 선택합니다.',
        '거절을 들었거나 대화를 원하지 않는다는 뜻이 확인되면 같은 요청을 다른 표현으로 반복하지 않습니다.'),
    'jeokhyeol': Method(
        '내가 책임질 일인데, 결정할 권한도 있나요?',
        '결과는 내가 책임져야 하지만 바꿀 수 있는 범위는 다른 사람이 정하는 장면입니다.',
        '혼자 더 잘하는 것으로 해결할 일과 권한을 함께 조정할 일을 나눕니다.',
        '“{finish}”에서 내가 바로 바꿀 한 가지와 다른 사람의 동의가 필요한 한 가지를 구분해보세요.',
        '책임을 줄일 수 없다면, 권한을 요청할까요, 약속할 결과를 줄일까요?',
        '결정할 사람이 있고 권한을 조정할 여지가 있다면 필요한 결정 하나와 그 답이 필요한 시점을 제시합니다. 답을 기다리는 동안 전체 결과를 먼저 보장하지 않습니다.',
        '권한 조정이 어렵다는 답을 받았다면 내 권한으로 지킬 수 있는 결과만 다시 약속합니다. 범위를 줄여 생길 지연이나 불편을 상대와 함께 확인합니다.',
        '내가 통제할 수 없는 부분까지 보장해야만 가능한 안이라면, 책임을 맡기 전에 조건을 다시 협의합니다.'),
    'monghwa': Method(
        '내가 바라는 조건을 상대도 알고 있나요?',
        '속으로는 중요한 기준이 있는데 겉으로는 괜찮다고 답해, 기대와 약속이 달라지는 장면입니다.',
        '혼자 기대한 내용은 함께 정한 약속과 구분해야 합니다.',
        '“{finish}”에서 직접 말한 내용과 알아주길 바랐던 내용을 나란히 적어보세요.',
        '기대를 말한 뒤에도 다르다면, 조정할 차이일까요, 받아들이기 어려운 차이일까요?',
        '상대가 처음 알았다고 하고 조정 가능한 범위를 제안하면, 서로 지킬 행동 하나로 바꿔 확인합니다. 말 한 번으로 과거의 서운함까지 모두 해결될 것으로 기대하지 않습니다.',
        '중요한 기준을 알면서도 서로 다른 선택을 원한다면, 더 잘 설명할 문제와 실제로 양립하지 않는 조건을 나눕니다. 상대의 동의를 얻는 것을 유일한 성공으로 두지 않습니다.',
        '동의하지 않은 기대를 이미 지켜야 할 의무로 계산하지 않습니다. 상대의 거절을 숨은 마음의 반대로 해석하지 않습니다.'),
    'seoyeok': Method(
        '혼자 준비한 것과 함께 움직일 조건이 이어져 있나요?',
        '내 몫은 준비했지만 다음 단계에 필요한 사람이나 전달 과정이 정해지지 않아 멈추는 장면입니다.',
        '혼자 더 준비하기 전에 다음 단계로 넘길 연결을 확인합니다.',
        '“{start}” 다음에 “{finish}”까지 이어줄 사람·자료·확인 중 빠진 하나를 찾아보세요.',
        '내 몫을 마쳤는데 다음 단계가 멈추면, 직접 맡을까요, 연결 방식을 바꿀까요?',
        '전달 내용이 부족해서 멈췄다면 받을 사람과 필요한 자료를 맞추고 다시 넘깁니다. 상대의 일을 전부 대신 맡기 전에 내 전달에서 고칠 부분을 확인합니다.',
        '자료는 전달됐지만 담당이나 권한이 없다면, 넘길 경로와 맡을 범위를 다시 합의합니다. 급하다는 이유로 임시 지원이 계속 내 일이 되는 비용을 함께 봅니다.',
        '다음 단계의 동의나 담당이 확인되지 않으면 연결이 끝난 것으로 기록하지 않습니다.'),
    'paeseon': Method(
        '좋아 보이는 총액에서 내게 남는 몫은 얼마인가요?',
        '얻는 것만 보고 선택했는데 유지하는 데 드는 시간과 비용이 뒤늦게 붙는 장면입니다.',
        '받는 것과 계속 내야 할 것을 같은 범위에서 비교합니다.',
        '{finish_object} 얻는 동안 새로 들어갈 시간·비용과 이미 부담하던 것을 나눠보세요.',
        '기대보다 남는 몫이 줄었다면, 조건을 바꿀까요, 맡는 범위를 줄일까요?',
        '처음 계산에서 빠진 항목이 확인되면 그 비용을 포함해 같은 기간으로 다시 비교합니다. 아직 줄이지 못한 비용을 이미 절감한 것처럼 계산하지 않습니다.',
        '비용을 알고도 상대와 약속한 범위 때문에 부담이 커진다면, 유지할 부분과 줄일 부분을 나눠 제안합니다. 범위를 줄여 잃는 이익도 함께 적습니다.',
        '필요한 생활 여유를 빼야만 성립하는 안이라면 기대한 이익만으로 진행을 정하지 않습니다.'),
    'myeonsang': Method(
        '좋다는 말과 실제로 확인한 행동이 같은가요?',
        '설명은 충분히 들었지만 실제로 지켜진 한 번을 확인하지 못한 채 다음 약속을 정하는 장면입니다.',
        '좋은 표현보다 그 말이 행동으로 이어진 조건을 봅니다.',
        '“{finish}”에 관해 들은 말 한 가지와 직접 확인한 사실 한 가지를 분리해보세요.',
        '말과 행동이 다를 때, 한 번 더 확인할까요, 다음 약속을 줄일까요?',
        '아직 실행할 기회 자체가 없었다면 확인할 작은 한 번과 관찰할 항목을 정합니다. 검증되지 않은 설명을 거짓이라고 단정하지 않습니다.',
        '같은 약속을 실행할 기회가 있었는데도 반복해서 지켜지지 않았다면 다음 약속의 크기를 줄이고 달라질 조건을 묻습니다. 더 좋은 설명만으로 신뢰를 원상복구하지 않습니다.',
        '직접 본 사실과 추측한 의도를 섞지 않습니다. 한 장면을 상대의 성격 전체로 확대하지 않습니다.'),
    'wolha': Method(
        '가까운 사이니까 따로 말하지 않아도 될까요?',
        '서로 배려한다고 생각하지만 편한 시간과 지킬 약속을 다르게 이해해 부담이 쌓이는 장면입니다.',
        '가까움의 정도보다 둘 다 지킬 수 있는 생활 약속을 확인합니다.',
        '“{finish}”에서 내가 편한 방식과 상대에게 실제로 물어본 방식을 비교해보세요.',
        '서로 원하는 방식이 다르면, 번갈아 맞출까요, 각자의 범위를 남길까요?',
        '둘 다 가능한 방식이 있고 부담도 비슷하다면 한 번씩 적용해 실제로 편했는지 확인합니다. 번갈아 했다는 형식만으로 부담이 같다고 결론내리지 않습니다.',
        '한쪽의 생활을 계속 무너뜨려야 가능한 방식이라면 함께할 부분과 각자 지킬 부분을 나눕니다. 가까운 사이를 유지하려면 모든 시간을 같게 써야 한다고 전제하지 않습니다.',
        '상대가 원하지 않는 방식은 합의가 아닙니다. 한쪽의 침묵을 동의로 대신 기록하지 않습니다.'),
    'hongmae': Method(
        '같이 하기로 했는데 부담도 같이 나누었나요?',
        '함께 원한 선택인데 일정 조정이나 비용은 한 사람이 계속 먼저 내는 장면입니다.',
        '같은 목표에 동의한 것과 각자의 몫에 동의한 것은 다릅니다.',
        '{finish_object} 위해 각자 낼 시간·비용·수고를 따로 적고 서로 확인해보세요.',
        '함께할 마음은 있지만 부담이 다르면, 몫을 바꿀까요, 계획을 줄일까요?',
        '한쪽이 낼 수 있는 시간과 다른 쪽이 맡을 수 있는 일이 다르면 금액만 같게 나누지 말고 서로 수락할 역할로 조정합니다. 보이지 않는 준비도 부담에 포함합니다.',
        '역할을 바꿔도 한쪽이 계속 감당하기 어렵다면 함께할 계획의 크기부터 줄입니다. 애정이나 의지를 증명하려고 가능한 범위를 넘기지 않습니다.',
        '서로 확인하지 않은 분담은 합의가 아닙니다. 이미 대신 낸 비용을 앞으로도 내겠다는 동의로 보지 않습니다.'),
    'yeondam': Method(
        '함께 정했다는 선택에 각자의 답이 있나요?',
        '한 사람은 제안했고 다른 사람은 반대하지 않았다는 이유로 모두 동의했다고 여기는 장면입니다.',
        '반대가 없었다는 것과 실제로 맡겠다는 답은 구분합니다.',
        '“{finish}”에 관해 각자가 직접 동의한 부분과 아직 답하지 않은 부분을 나눠보세요.',
        '한 사람의 답이 남아 있다면, 계획을 먼저 잡을까요, 결정 범위를 나눌까요?',
        '아직 답할 정보가 부족하다면 필요한 조건과 답할 시점을 확인합니다. 확인되지 않은 동의를 전제로 다른 사람과 새 약속을 만들지 않습니다.',
        '같은 정보를 보고도 다른 선택을 원한다면 공동 결정이 필요한 부분과 각자 정할 부분을 나눕니다. 모두 같아질 때까지 기다리는 데 드는 비용도 봅니다.',
        '침묵이나 마지못한 수락을 적극적인 동의로 해석하지 않습니다. 거절한 부분은 공동 약속에서 제외합니다.'),
    'hwagyeong': Method(
        '같은 문제가 반복될 때, 어디에서 다시 시작되나요?',
        '매번 마무리에서 다투지만 그보다 앞선 요청과 응답이 같은 순서로 되풀이되는 장면입니다.',
        '마지막 반응만 고치기 전에 반복을 시작하는 첫 장면을 찾습니다.',
        '“{finish}”이 어긋난 최근 한 번을 요청·내 답·그다음 행동 세 칸으로 적어보세요.',
        '반복의 시작을 바꿨는데도 같다면, 내 응답을 바꿀까요, 약속 구조를 바꿀까요?',
        '같은 요청에 습관적으로 같은 답을 했다면 답하기 전 확인할 질문 하나를 둡니다. 상대를 바꾸려 하기 전에 내가 실제로 바꿀 수 있는 지점을 시험합니다.',
        '응답은 달라졌지만 기존 역할이나 일정 때문에 같은 결과가 나왔다면 약속 구조를 다시 정합니다. 말투만 고치면 해결된다고 혼자 책임지지 않습니다.',
        '반복되는 사실이 확인되지 않으면 한 번의 갈등을 고정된 패턴으로 부르지 않습니다.'),
    'haengsu': Method(
        '더 잘해주기 전에, 어디까지 끝내면 되나요?',
        '완료 기준 없이 잘해주려다 수정과 추가 요청이 끝나지 않는 장면입니다.',
        '노력의 양을 늘리기 전에 완료로 확인할 결과를 정합니다.',
        '“{finish}”에서 이번에 포함할 것 하나와 다음 합의로 남길 것 하나를 써보세요.',
        '마쳤다고 생각한 뒤 요청이 더 오면, 보완할까요, 새 범위로 나눌까요?',
        '처음 약속한 기준에 아직 못 미친 부분이라면 그 부분을 보완하고 완료를 다시 확인합니다. 모든 수정을 새 요청으로 부르지는 않습니다.',
        '처음 기준에는 없던 결과를 원한다면 새 범위와 일정으로 나눠 제안합니다. 추가 요청을 받으면 다른 일정에서 무엇이 밀리는지도 함께 말합니다.',
        '처음 합의가 모호했다면 어느 쪽 잘못부터 정하지 말고 서로 이해한 범위를 먼저 확인합니다.'),
    'hunjang': Method(
        '알고 있는 것과 혼자 해볼 수 있는 것이 같나요?',
        '설명을 들으면 이해되지만 도움 없이 시작하면 첫 단계에서 멈추는 장면입니다.',
        '전체를 다시 배우기 전에 혼자 멈춘 한 단계부터 찾습니다.',
        '“{finish}”에 필요한 일을 작게 해보고, 도움 없이 시작한 부분과 막힌 부분을 표시해보세요.',
        '혼자 해보니 막혔다면, 더 배울까요, 연습할 조건을 바꿀까요?',
        '어느 단계에서 무엇을 모르는지 확인됐다면 그 부분의 설명이나 피드백만 구한 뒤 다른 작은 예로 다시 해봅니다. 같은 답을 외운 것을 재현 능력과 혼동하지 않습니다.',
        '방법은 설명할 수 있는데 시간이나 도구 때문에 실행하지 못했다면 자료를 늘리기보다 연습할 조건을 조정합니다. 준비 부족과 실행 기회 부족에 같은 처방을 쓰지 않습니다.',
        '한 번의 결과로 능력 전체를 판정하지 않습니다. 도움을 받았던 조건이 다르면 결과를 같은 기준으로 비교하지 않습니다.'),
    'yakcho': Method(
        '계획에 쉴 시간을 넣었는데, 실제로 비어 있나요?',
        '겉으로는 쉬는 시간이지만 연락과 작은 의무가 계속 들어와 시간을 쓰지 못하는 장면입니다.',
        '쉬는 방법을 더하기 전에 쉬는 시간에 남겨 둔 의무를 나눕니다.',
        '{finish_object} 챙기는 동안 미뤄진 휴식 하나와 그 시간에 들어온 일을 적어보세요.',
        '시간을 비웠는데 다시 채워지면, 내 계획을 줄일까요, 요청을 나눌까요?',
        '스스로 넣은 일을 계속 처리하고 있다면 지금 끝낼 필요가 있는 일과 나중으로 옮길 일을 구분합니다. 빈 시간을 모두 효율적으로 써야 한다는 새 과제를 붙이지 않습니다.',
        '다른 사람의 요청 때문에 시간이 사라진다면 응답할 시간과 맡을 범위를 조정합니다. 당장 넘길 수 없는 일은 대신 맡을 사람이나 줄일 범위를 함께 찾습니다.',
        '이는 일정과 의무에 관한 비교입니다. 몸의 상태를 설명하거나 필요한 진료를 대신하는 기준으로 쓰지 않습니다.'),
    'ilgwan': Method(
        '좋은 날을 고르기 전에 함께 가능한 날인가요?',
        '마음에 드는 날짜는 골랐지만 함께할 사람의 일정과 준비 기한은 맞추지 못한 장면입니다.',
        '날짜의 의미와 실제로 함께 지킬 수 있는 일정을 나눕니다.',
        '“{finish}”에 필요한 날짜를 정할 때 꼭 필요한 사람과 준비 마감부터 표시해보세요.',
        '원하는 날짜와 가능한 일정이 다르면, 날짜를 옮길까요, 준비 범위를 줄일까요?',
        '핵심 준비가 늦어지지만 옮길 수 있는 일정이라면 변경에 필요한 동의와 비용을 먼저 확인합니다. 날짜만 바꾸면 모든 조건이 해결된다고 보지 않습니다.',
        '날짜를 바꾸기 어렵다면 꼭 필요한 준비와 나중에 할 일을 나눕니다. 필요한 조건을 빼야만 맞출 수 있는 날짜라면 진행 자체를 다시 검토합니다.',
        '사주에서 고른 시기가 실제 준비나 동의를 대신하지 않습니다. 날짜만으로 결과를 보장하지 않습니다.'),
    'nopa': Method(
        '한 번 할 수 있는 일과 계속 맡을 일이 같나요?',
        '이번 한 번은 버틸 수 있어서 수락했는데 같은 부탁이 다음에도 이어지는 장면입니다.',
        '가능한 최대치보다 반복해도 지킬 수 있는 범위로 약속합니다.',
        '{finish_object} 위해 이번에만 쓴 여유와 다음에도 남길 수 있는 여유를 나눠보세요.',
        '한 번 해냈다는 이유로 또 맡게 된다면, 횟수를 줄일까요, 지원을 요청할까요?',
        '지원이 있으면 유지할 수 있는 일이라면 필요한 도움과 확인할 시점을 함께 제안합니다. 아직 받지 못한 지원을 이미 확보한 여유로 계산하지 않습니다.',
        '지원이 있어도 반복할 수 없다면 횟수나 범위를 줄여 다시 약속합니다. 지난번 해냈다는 사실을 계속 가능하다는 증거로 두지 않습니다.',
        '내 생활의 필수 일정까지 반복해서 밀려야 가능한 약속이라면 의지의 문제가 아니라 범위를 다시 정할 신호로 봅니다.'),
    'dongja': Method(
        '큰 결정을 하기 전에 무엇 하나를 해볼 수 있나요?',
        '처음부터 잘할 방법을 찾느라 작게 확인할 기회까지 미루는 장면입니다.',
        '전체 선택의 정답보다 부담 없이 확인할 한 번을 먼저 정합니다.',
        '“{finish}”에 대해 새 약속을 크게 만들지 않고 확인할 작은 한 번을 골라보세요.',
        '작게 해본 뒤에는, 같은 크기로 반복할까요, 범위를 넓힐까요?',
        '무엇이 도움이 됐는지 아직 모르겠다면 같은 크기로 한 번 더 해보고 조건 하나만 비교합니다. 첫 결과가 좋았다는 이유로 바로 규모를 늘리지 않습니다.',
        '도움이 된 조건과 필요한 부담을 설명할 수 있다면 그 조건을 유지할 수 있는 만큼만 넓힙니다. 늘린 뒤 부담이 커지면 이전 크기로 돌아갈 수 있게 합니다.',
        '작은 시도라도 되돌리기 어려운 비용이나 다른 사람의 동의가 필요하면 먼저 그 조건을 확인합니다.'),
}

CHOICES = {
    'baegun': ('선택을 바꿀 정보만 더 확인하기', '반복 확인을 멈추고 작게 시도하기'),
    'cheongam': ('익숙한 방법에서 빠진 단계 보완하기', '달라진 조건에 맞춰 범위 바꾸기'),
    'sigye': ('새 확인 날짜까지 유지할 최소 범위', '답 없는 약속을 빼고 계획 다시 잡기'),
    'eunbyeol': ('다르게 이해한 질문의 뜻 맞추기', '이해했지만 답할 수 없는 범위 확인하기'),
    'jeokhyeol': ('필요한 결정권과 응답 시점 요청하기', '내 권한으로 지킬 결과만 약속하기'),
    'monghwa': ('처음 알린 기대를 함께 지킬 행동으로 바꾸기', '설명해도 양립하지 않는 조건 구분하기'),
    'seoyeok': ('넘길 자료와 받을 사람 맞추기', '비어 있는 담당과 맡을 범위 다시 정하기'),
    'paeseon': ('빠진 비용을 포함해 같은 기간으로 비교하기', '유지할 부분과 줄일 부분 나누기'),
    'myeonsang': ('아직 확인할 기회가 없었던 말 검증하기', '반복해서 어긴 약속의 크기 줄이기'),
    'wolha': ('둘 다 가능한 방식을 번갈아 확인하기', '함께할 부분과 각자 지킬 부분 나누기'),
    'hongmae': ('시간·비용·준비를 서로 가능한 몫으로 바꾸기', '분담해도 벅찬 공동 계획 줄이기'),
    'yeondam': ('답하는 데 필요한 정보와 시점 확인하기', '공동 결정과 각자 결정할 범위 나누기'),
    'hwagyeong': ('같은 요청에 답하기 전 질문 하나 두기', '응답을 바꿔도 반복되는 역할 조정하기'),
    'haengsu': ('처음 약속에 못 미친 부분 보완하기', '새 요청의 범위와 일정 따로 합의하기'),
    'hunjang': ('혼자 막힌 단계만 배우고 다시 해보기', '방법을 알지만 연습 못 하는 조건 바꾸기'),
    'yakcho': ('쉬는 시간에 스스로 넣은 일 옮기기', '타인의 요청과 응답할 시간 나누기'),
    'ilgwan': ('날짜 변경에 필요한 동의와 비용 확인하기', '날짜를 못 바꿀 때 필수 준비 구분하기'),
    'nopa': ('반복에 필요한 지원과 확인 시점 요청하기', '지원해도 벅찬 약속의 횟수 줄이기'),
    'dongja': ('같은 크기로 한 번 더 확인하기', '유지할 조건 안에서만 범위 넓히기'),
}


def select(p):
    from . import rule_reading as rules
    if rules.boundary_action(p):
        return None
    method = METHODS.get(p.packet['character']['id'])
    if method is None:
        return None
    from .rule_consultation import frame
    from .rule_perspective import observation
    from .personal_decision_route import build as decision_route
    f = frame(p)
    _, finding, meaning = observation(p, p.packet['character']['axes'][0])
    route=decision_route(p)
    return dict(question=method.question, scene=route['scene'], method_scene=method.scene, answer=method.answer,
                context=route['disclosure'] or route['placement'],route=route,
                action=method.action.format(**vars(f),finish_object=rules.particle(f.finish,('을','를'))), basis=finding+' '+meaning,
                next_question=method.next_question, a=method.a, b=method.b, stop=method.stop,
                choices=CHOICES[p.packet['character']['id']])


def free(p):
    from . import rule_reading as rules
    from .paid_natal_depth import placement
    item = select(p)
    if not item:
        return ''
    return ('<section class="free-decision-brief" data-free-decision-brief="complete" data-counselor-focus="'+escape(p.packet['character']['id'])+'">'
            + '<h2>'+escape(item['question'])+'</h2><p>'+escape(item['answer'])+'</p>'
            + rules.section(item['route']['scene_title']+' · 비교해 볼 예시', item['scene'])
            + rules.section('이 사주에서 달라지는 확인 순서', item['route']['placement'])
            + (rules.section('직접 알려준 현재 상황을 먼저 반영합니다',item['route']['disclosure']) if item['route']['disclosure'] else '')
            + rules.section(item['route']['title'],item['route']['first_check'])
            + rules.section('이 상담자의 관점으로 확인할 한 가지', item['action'])
            + '<details class="reading-evidence"><summary>이 관점을 고른 근거와 적용 범위</summary>'
            + rules.section('사주에서 비교한 조건', item['basis'],placement(p,p.lens_group),
                '상담자의 관점으로 제안하는 질문입니다. 실제로 겪은 일이나 마음을 확인한 결과는 아닙니다. 해당하는 장면이 없다면 적용하지 않습니다.')
            + '</details></section>')


def worked_session(p):
    from . import rule_reading as rules
    session = SESSIONS.get(p.packet['character']['id'], {}).get(p.packet['concern'])
    if not session or rules.boundary_action(p):
        return ''
    from .natal_consultation import reading
    from .personal_decision_route import build
    n=reading(p)
    route=build(p)
    comparison=rules.section('이번 선택의 확인 순서',route['disclosure'] or route['placement'],route['first_check']) if route else ''
    pair=route.get('pair') if route else None
    review=rules.section(pair['reversal'],pair['check']) if pair else rules.section('실제 대답과 비교하기',n['check'])
    return ('<section data-worked-session="1">'+rules.section('이번 판단을 뒤집을 증거',n['basis'])
            +rules.section('내가 판단을 서두르기 쉬운 대목','이번에 점검할 행동: '+n['risk']+'.')
            +comparison+review
            +'<details><summary>상담자가 보여주는 분야별 대화 예시</summary>'
            +rules.section(session['opening'],session['scene'],session['line'],session['fork'],session['review'])
            +'</details></section>')


def paid(p):
    from . import rule_reading as rules
    item = select(p)
    if not item:
        return ''
    route=item['route'];case=route['case'];pair=route['pair']
    body='<section data-counselor-comparison="'+escape(p.packet['character']['id'])+'" data-personal-route="'+route['route']+'">'
    body+='<h3>'+escape(item['next_question'])+'</h3>'
    body+='<p data-counselor-paid-preview>'+escape(route['preview'])+'</p>'
    if pair:
        remaining = pair['decision'].removeprefix(route['preview']).strip()
        if remaining:
            body+=rules.section('이 조합에서 바꿀 선택과 감수할 것',remaining)
        body+=rules.section('같은 조언도 배치에 따라 적용 순서가 달라집니다',pair['placement'])
    body+=rules.section(case.question,case.scene)
    body+=rules.section('먼저 읽을 순서 · '+route['title'],route['disclosure'] or route['reason'])
    from .paid_natal_depth import placement
    group=p.lens_group
    body+=('<details class="reading-evidence"><summary>이 상담자가 내 사주에서 짚은 자리</summary>'
           +rules.section(item['question'],item['basis'],placement(p,group))
           +rules.section('내가 입력한 출생 정보로 확인한 범위',rules.scope(p))+'</details>')
    body+=rules.section('선택 A · 적용할 조건과 감수할 비용',case.a_when,case.a_cost)
    body+=rules.section('선택 B · 바꿀 조건과 감수할 비용',case.b_when,case.b_cost)
    body+=rules.section('실행한 뒤 판단을 바꿀 신호',case.result)
    from .paid_followup_cases import followup,disclosed_context
    body+=followup(p,route['key'])+disclosed_context(p,route['key'])
    body+=rules.section('이 상담자의 두 기준으로 다시 비교하기',item['method_scene'])
    body+=rules.section(item['choices'][0],item['a'])+rules.section(item['choices'][1],item['b'])
    body+=rules.section('이번 한 건에서 남길 비교 자료',case.record)
    body+=rules.section('이 비교를 멈추고 다시 확인할 때',item['stop'])
    return body+'</section>'
