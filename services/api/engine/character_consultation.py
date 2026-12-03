# -*- coding: utf-8 -*-
"""Twenty distinct, controlled-choice consultation interviews.

The first three questions describe the concern.  These two questions describe
how the selected specialist looks at that same event.  Answers are deliberately
closed choices: the report can become specific without collecting names,
messages, diagnoses, or other sensitive free text.
"""
from copy import deepcopy
from html import escape
from .consultation_decisions import decide

VERSION = 'answer-decisions-v5-concern'


def _options(*labels):
    return [{"id": chr(97 + i), "label": label} for i, label in enumerate(labels)]


def _legacy_answers(topic):
    return all(topic.get('choice'+str(n)) in ('a','b','c','d','e') for n in (4,5))


# axis, question 4, choices, question 5, choices, sharp reading, next action, close
INTERVIEWS = {
    "pungun": ("버티는 힘과 도움의 경계",
        "지금 가장 무거운 몫은 누가 떠안고 있습니까?", _options("거의 나 혼자", "내가 조금 더", "비슷하게 나눔", "상대·환경이 더 큼"),
        "이대로 한 달 더 가면 먼저 무너질 것은 무엇입니까?", _options("체력과 수면", "감정과 관계", "돈과 생활", "일의 품질", "아직 버틸 만함"),
        "견딜 수 있다는 사실과 계속 견뎌야 한다는 결론을 분리합니다.", "도움을 청할 사람·시간·정보 중 하나를 정하고 요청 시한을 잡으십시오.",
        "오래 버틴 사람에게 필요한 것은 더 센 마음이 아니라, 혼자 들지 않아도 된다는 허락일 때가 있습니다."),
    "baegun": ("나를 소모시키는 조건",
        "문제가 가장 심해지는 조건은 무엇입니까?", _options("시간이 촉박할 때", "상대 요구가 많을 때", "정보가 부족할 때", "혼자 결정 못 할 때", "예측 없이 바뀔 때"),
        "급하게 답하게 만드는 힘은 어디서 옵니까?", _options("기회를 놓칠까 봐", "실망시킬까 봐", "갈등이 싫어서", "빨리 끝내고 싶어서", "내 기준이 없어서"),
        "성격보다 먼저, 같은 반응을 반복시키는 환경 조건을 찾습니다.", "잘 풀린 날과 막힌 날의 조건을 하나씩 비교하고 바꿀 조건 하나만 고르십시오.",
        "당신이 약해서 흔들린 것이 아니라, 숨 돌릴 틈 없는 조건에서 오래 애쓴 것일 수 있습니다."),
    "cheongam": ("결정을 미루는 진짜 이유",
        "지금 결정을 바꿀 만큼 빠진 정보가 실제로 있습니까?", _options("결정적 정보가 빠짐", "조금 더 알면 좋음", "정보는 충분함", "무엇이 필요한지 모름"),
        "선택 뒤 가장 두려운 책임은 무엇입니까?", _options("실패를 인정하는 것", "돈·시간 손실", "누군가를 실망시킴", "되돌리기 어려움", "내 선택을 후회함"),
        "정보 부족과 책임 회피를 갈라, 더 알아볼 일인지 이미 고를 일인지 판정합니다.", "선택을 바꿀 사실 하나와 포기 못 할 기준 하나만 적고 나머지는 조정 대상으로 두십시오.",
        "오래 고민한 시간이 헛된 것은 아닙니다. 이제 그 시간이 당신 대신 결정하게 두지만 않으면 됩니다."),
    "sigye": ("예전과 달라진 조건",
        "예전과 비교해 가장 크게 달라진 것은 무엇입니까?", _options("맡은 역할", "쓸 수 있는 시간", "돈과 책임", "관계의 거리", "내가 원하는 것"),
        "언제까지 무엇을 확인해야 합니까?", _options("며칠 안에 행동", "한 달 안에 변화", "석 달은 지켜봄", "기한부터 정해야 함", "지금 결정할 일 아님"),
        "과거에 통했던 방식과 현재 조건을 분리하고, 기다림에도 확인 시점을 둡니다.", "지난때와 지금의 조건을 나란히 쓰고 다음 확인 날짜와 관찰할 변화 하나를 정하십시오.",
        "때가 달라졌는데 예전의 자신처럼 해내지 못한다고 자책할 이유는 없습니다. 지금의 시간에 맞는 방식이 따로 있습니다."),
    "eunbyeol": ("익숙한 반응과 숨은 반대편",
        "막히는 순간 가장 먼저 하는 반응은 무엇입니까?", _options("더 설명함", "더 준비함", "혼자 버팀", "상대를 맞춤", "연락·행동을 끊음"),
        "그 반응이 실제로 만든 결과는 무엇입니까?", _options("문제가 풀림", "잠깐 조용해짐", "내 몫만 늘어남", "상대가 멀어짐", "아무 변화 없음"),
        "장점으로 굳어진 자동 반응이 지금도 도움이 되는지, 반대 행동이 필요한지 봅니다.", "늘 하던 첫 반응 대신 정반대의 작은 행동 하나를 시험하고 결과를 비교하십시오.",
        "잘해온 방식이 당신을 여기까지 데려왔습니다. 이제 다른 방식 하나를 배운다고 과거의 당신이 틀린 것은 아닙니다."),
    "jeokhyeol": ("끌림과 감당 가능한 약속",
        "이 관계에서 가장 강한 것은 무엇입니까?", _options("보고 싶은 마음", "신체적·감정적 끌림", "외로움이 줄어듦", "함께할 미래 기대", "잃을까 하는 불안"),
        "상대가 선을 그었을 때 실제로 어떻게 됩니까?", _options("서로 존중함", "설득이 길어짐", "잠수·차단함", "시험하거나 밀어냄", "선을 말한 적 없음"),
        "감정의 크기보다 거절과 경계를 다루는 방식을 보아 오래 갈 약속인지 가릅니다.", "좋은 날이 아니라 거절당한 날에도 지킬 수 있는 약속의 범위를 말하십시오.",
        "뜨거운 마음을 부끄러워하지 마십시오. 다만 그 불꽃 속에서도 당신의 존엄과 상대의 경계가 함께 살아 있어야 합니다."),
    "monghwa": ("원하는 곳과 벗어나고 싶은 곳",
        "새 선택이 끌리는 가장 큰 이유는 무엇입니까?", _options("새 경험 자체", "현재에서 탈출", "누군가의 인정", "막연한 운명 느낌", "아직 이유를 모름"),
        "그곳에서 보낼 평범한 하루가 그려집니까?", _options("구체적으로 그려짐", "좋은 장면만 보임", "현재 불편만 사라짐", "정보가 거의 없음"),
        "향하는 욕망과 도망치는 욕망을 나누어, 환상이 빠진 뒤에도 남는 선택인지 봅니다.", "새 선택이 주는 하루와 현재 불편 하나를 줄인 하루를 각각 그려 비교하십시오.",
        "새로운 곳을 꿈꾸는 마음은 가벼운 변덕이 아닐 수 있습니다. 평범한 날까지 사랑할 수 있는 꿈이라면 더 단단해집니다."),
    "seoyeok": ("남의 답과 내 조건의 차이",
        "지금 판단에 가장 크게 들어온 기준은 누구의 것입니까?", _options("가족·배우자", "친구·동료", "전문가·콘텐츠", "사회적 성공 기준", "내 직접 경험"),
        "그 사람과 내 조건이 가장 다른 부분은 무엇입니까?", _options("시간과 여유", "돈과 안전망", "책임질 사람", "능력·경험", "크게 다르지 않음"),
        "좋다는 평가와 나에게 맞는 근거를 분리해, 빌려온 확신을 걸러냅니다.", "조언자의 조건과 내 조건이 다른 한 지점을 적고 작은 현실 시험으로 확인하십시오.",
        "남의 지도를 참고해도 길을 걷는 발은 당신의 것입니다. 내 조건에 맞게 다시 그린 지도는 모방이 아니라 판단입니다."),
    "paeseon": ("더하기 전에 비울 것",
        "지금 동시에 붙잡은 큰일은 몇 개입니까?", _options("한두 개", "세네 개", "다섯 개 이상", "셀 수 없이 얽힘"),
        "새로 시작하려면 무엇을 줄일 수 있습니까?", _options("일정 하나", "기대 수준", "타인의 부탁", "돈 쓰는 범위", "아무것도 못 줄임"),
        "기회 부족인지 과부하인지부터 가르고, 좋은 계획이 새 짐이 되는 순간을 봅니다.", "하나를 더할 때 하나를 빼는 교환표를 만들고 뺄 수 없다면 새 일의 크기를 절반으로 줄이십시오.",
        "모든 패를 쥐고 있어야 안전한 것은 아닙니다. 내려놓은 손에야 다음 패를 고를 여지가 생깁니다."),
    "myeonsang": ("감정이 생긴 곳과 향한 곳",
        "날카로운 감정은 원래 어디에서 시작됐습니까?", _options("가족·연인", "직장·학교", "돈과 생활", "내 몸과 피로", "정확히 모름"),
        "그 감정을 실제로 받은 사람은 누구입니까?", _options("원인을 만든 사람", "가장 가까운 사람", "나 자신", "여러 사람", "아무에게도 안 말함"),
        "감정의 발생지와 배출지를 갈라, 가까운 사람이 뒷정리를 맡고 있는지 봅니다.", "감정이 생긴 곳을 한 문장으로 밝히고 대화를 미룰 시간과 다시 말할 시간을 함께 정하십시오.",
        "가까운 사람에게 무너졌다는 것은 그만큼 안전하다는 뜻일 수도 있습니다. 그 안전함을 상처 낼 권리로 바꾸지만 않으면 됩니다."),
    "wolha": ("말하지 않은 기대와 지켜지지 않은 약속",
        "원하는 행동을 상대에게 얼마나 구체적으로 말했습니까?", _options("행동까지 분명히 말함", "서운함만 말함", "눈치채길 바람", "말하면 부담일까 숨김"),
        "말한 뒤 상대의 반응은 어땠습니까?", _options("듣고 바꾸려 함", "미안하지만 반복됨", "대수롭지 않게 넘김", "화를 내거나 회피", "아직 말하지 않음"),
        "표현 부족과 반복된 무시를 분리해, 내가 더 설명할 일인지 경계를 세울 일인지 봅니다.", "성격 평가 대신 다음번에 원하는 행동 하나와 지켜지지 않을 때 내가 할 선택을 말하십시오.",
        "사랑받고 싶어 부탁하는 것은 초라한 일이 아닙니다. 다만 사랑을 증명하느라 계속 참는 사람이 당신일 필요도 없습니다."),
    "hongmae": ("사랑과 생활의 공정한 약속",
        "반복해서 한쪽에 몰리는 몫은 무엇입니까?", _options("돈과 지출", "집안일·돌봄", "시간과 이동", "감정 달래기", "가족·주변 조율"),
        "그 몫을 다시 협의할 수 있습니까?", _options("편하게 협의 가능", "말하면 잠깐 바뀜", "다툼이 커짐", "당연한 내 몫 취급", "아직 꺼내지 않음"),
        "다정함 뒤에 가려진 노동과 비용을 드러내, 차이가 합의인지 강요인지 판정합니다.", "각자의 몫과 공동의 몫을 써서 한 가지부터 다시 합의하고 재협의 날짜를 정하십시오.",
        "함께 살고 싶다는 마음은 조건을 묻지 않는 마음이 아닙니다. 오래 함께하고 싶기에 더 공정하게 말할 수 있습니다."),
    "yeondam": ("연락의 목적과 상대의 경계",
        "다시 연락하려는 진짜 목적은 무엇입니까?", _options("내 마음 전달", "상대 마음 확인", "사과·정리", "재회를 설득", "외로움을 견디기 어려움"),
        "상대가 마지막으로 보인 경계는 무엇입니까?", _options("대화에 동의", "시간이 필요하다 함", "연락을 원치 않음", "답이 없음", "차단·분명한 거절"),
        "전달과 확인 욕구를 나누고, 내 희망보다 상대가 실제로 보인 경계를 먼저 봅니다.", "답이 없어도 지킬 일상과 추가 연락을 멈출 기준을 먼저 정한 뒤 보내거나 보내지 마십시오.",
        "그 사람을 놓는 일이 사랑을 부정하는 것은 아닙니다. 답 없는 자리에서 당신의 하루를 다시 데려오는 것도 사랑의 한 방식입니다."),
    "hwagyeong": ("의도와 실제 행동의 간격",
        "이번 갈등에서 확인 가능한 사실은 무엇입니까?", _options("한 말·메시지", "반복된 행동", "지켜지지 않은 약속", "제3자의 전달", "추측만 많음"),
        "상대가 눈으로 확인할 수 있는 변화는 무엇입니까?", _options("말투·연락 방식", "시간 약속", "돈·일의 분담", "사과와 보상", "아직 행동을 못 정함"),
        "누가 옳은지보다 의도와 관찰 가능한 행동의 간격을 비춰 봅니다.", "설명을 한 문장으로 끝내고 다음번에 상대가 확인할 수 있는 행동 하나를 약속하십시오.",
        "이해받고 싶은 마음도 진짜이고, 상처받은 상대의 경험도 진짜일 수 있습니다. 둘 중 하나를 지워야만 화해되는 것은 아닙니다."),
    "haengsu": ("움직인 만큼 실제로 남은 것",
        "최근 가장 큰 돈 문제의 성격은 무엇입니까?", _options("수입이 부족함", "지출이 샘", "빚·고정비 부담", "일한 만큼 못 받음", "큰 결정을 앞둠"),
        "그 일에서 비용과 시간을 빼고 무엇이 남습니까?", _options("분명한 이익", "경험·다음 기회", "본전 정도", "손해와 피로", "아직 계산 안 함"),
        "매출과 내 몫, 기대와 확정 수입을 갈라 숫자 뒤에 숨은 노동까지 셉니다.", "받은 돈·직접 비용·쓴 시간·추가 요구를 한 줄씩 적고 다음 거래의 범위와 대가를 먼저 말하십시오.",
        "열심히 움직였는데 남은 것이 적다고 당신의 값까지 낮은 것은 아닙니다. 이제는 애쓴 양이 아니라 남는 구조를 만들 차례입니다."),
    "hunjang": ("준비 부족과 평가 두려움",
        "아직 시작하지 못한 가장 큰 이유는 무엇입니까?", _options("필수 지식 부족", "시간·환경 부족", "완벽하지 않아서", "평가받기 두려움", "목표가 너무 큼"),
        "지금 가진 것으로 끝낼 수 있는 최소 결과는 무엇입니까?", _options("한 페이지·한 문제", "초안·샘플", "짧은 발표·시험", "누군가에게 검토 요청", "아직 나눌 수 없음"),
        "더 배워야 하는 부분과 내놓기 무서운 부분을 분리해, 공부가 회피가 되는 지점을 짚습니다.", "새 공부를 더하기 전에 지금 아는 것으로 최소 결과 하나를 완성해 실제 의견을 받으십시오.",
        "준비가 덜 된 채 내놓는 용기는 무모함이 아닙니다. 고칠 수 있는 사람이 되기 위해 처음 보여주는 순간입니다."),
    "yakcho": ("쉼을 막는 생활의 매듭",
        "쉬려고 할 때 가장 먼저 올라오는 것은 무엇입니까?", _options("못 끝낸 일 생각", "돈·생계 불안", "가족·돌봄 책임", "죄책감과 초조함", "통증·불편·불면"),
        "지금 불편함 때문에 일상이 얼마나 막힙니까?", _options("가끔 신경 쓰임", "수면·집중이 흔들림", "일상 수행이 어려움", "빠르게 악화·위급함", "판단하기 어려움"),
        "의지 문제가 아니라 쉼을 계속 깨우는 책임과 신호를 찾습니다. 심하거나 빠르게 악화되는 불편은 사주 해석보다 의료 도움을 먼저 권합니다.", "오늘 끝낼 기준과 내일 다시 볼 시간을 적고, 일상을 막는 불편은 적절한 의료기관에 상담하십시오.",
        "몸이 멈추라고 보낸 신호 앞에서 쉬는 것은 포기가 아닙니다. 당신을 오래 데리고 가기 위한 가장 현실적인 돌봄입니다."),
    "ilgwan": ("확실한 사실과 비워 둘 부분",
        "이번 판단에서 확실히 확인한 정보는 어느 정도입니까?", _options("핵심 사실 모두 확인", "중요한 하나가 빠짐", "전해 들은 말이 많음", "추정이 대부분", "무엇이 핵심인지 모름"),
        "이 선택은 얼마나 되돌릴 수 있습니까?", _options("쉽게 시험 가능", "일부 비용 후 변경", "되돌리기 어려움", "기한이 지나면 불가", "아직 모름"),
        "계산이 주는 정확한 숫자와 현실에서 아직 모르는 조건을 갈라 확신의 범위를 정합니다.", "확인한 사실·모르는 사실·달라지면 판단을 바꿀 조건을 각각 한 줄로 적으십시오.",
        "모르는 것을 비워 두는 태도는 약한 확신이 아닙니다. 틀린 확신으로 자신을 몰지 않는 단단한 정직입니다."),
    "nopa": ("처음의 이유와 지금의 대가",
        "이 선택을 처음 시작한 이유는 무엇이었습니까?", _options("살아남기 위해", "사랑·의리 때문에", "성장과 기회", "주변 기대", "그때는 다른 길이 없었음"),
        "지금 계속할 때 가장 크게 치르는 대가는 무엇입니까?", _options("시간과 기회", "돈과 생활", "자존감과 감정", "관계와 신뢰", "대가보다 얻는 게 큼"),
        "과거에 나를 살린 선택이 지금도 필요한지, 감사와 의무를 분리해 봅니다.", "처음 얻은 것과 지금 치르는 대가를 나란히 쓰고 줄이거나 끝낼 첫 경계를 정하십시오.",
        "그때의 당신은 할 수 있는 최선을 골랐습니다. 이제 다른 선택을 한다고 그때의 자신을 배신하는 것은 아닙니다."),
    "dongja": ("오늘 감당할 수 있는 한 걸음",
        "지금 답을 얼마나 받아들일 여유가 있습니까?", _options("구체적 행동까지 가능", "한 가지 조언만 가능", "위로가 먼저 필요", "결정 없이 쉬고 싶음"),
        "오늘 끝내고 싶은 가장 작은 일은 무엇입니까?", _options("한 통의 연락", "10분 정리", "하나 거절하기", "잠·식사 챙기기", "아무것도 안 해도 됨"),
        "답을 많이 주기보다 지금 감당 가능한 양을 먼저 보고, 상담 자체가 새 짐이 되지 않게 합니다.", "고른 한 걸음만 하고 오늘은 더 해석을 모으지 마십시오. 쉬기를 골랐다면 그것도 완료로 세십시오.",
        "오늘의 당신에게 큰 결론이 없다고 삶이 멈춘 것은 아닙니다. 아주 작은 돌봄 하나도 내 편으로 돌아오는 길입니다."),
}


class CharacterConsultationError(ValueError):
    pass


def enrich_spec(base, lens_id, concern):
    spec = deepcopy(base)
    row = INTERVIEWS.get(lens_id)
    if not row:
        return spec
    from .concern_reading import questions
    spec.update(questions(lens_id,concern))
    from .character_speech import render
    for key in ('q','q2','q3','q4','q5','title','intro'):
        if isinstance(spec.get(key),str):spec[key]=render(spec[key],lens_id,concern)
    spec['speech_version']='character-easy-v1'
    return spec


def _picked(row, topic, number):
    options = row[2] if number == 4 else row[4]
    value = (topic or {}).get("choice%d" % number)
    match = next((item for item in options if item["id"] == value), None)
    if not match:
        raise CharacterConsultationError("이 상담자의 세부 질문을 모두 골라주시오.")
    return match["label"]


def render(lens_id, topic, *, name="이 상담자"):
    row = INTERVIEWS.get(lens_id)
    if row and topic and 'choice4' in topic and 'choice5' in topic:
        for number, modern in ((4,('ready','unclear','shared','overloaded')),(5,('check','ask','compare','pause'))):
            value=topic['choice'+str(number)]
            if value not in modern:
                _picked(row,topic,number)
    if not row or not topic or not _legacy_answers(topic):
        return ""
    fourth, fifth = _picked(row, topic, 4), _picked(row, topic, 5)
    decision = decide(lens_id, topic['choice4'], topic['choice5'])
    return (f'<div class="character-case"><h3>{escape(name)}과 함께 자세히 볼 내용</h3>'
            f'<p class="note">전문 관점 · {escape(row[0])}</p>'
            f'<p><strong>당신이 짚은 현실</strong> · {escape(fourth)} / {escape(fifth)}</p>'
            f'<p class="note">직접 고른 상황을 바탕으로 한 해석이오. 사주로 확인한 사실과는 구분하시오.</p>'
            f'<h4>그대의 답에서 알 수 있는 것</h4><p>{escape(decision["reading"])}</p>'
            f'<h4>지금 할 한 가지</h4><p>{escape(decision["action"])}</p>'
            f'<h4>다시 확인할 기준</h4><p>{escape(decision["review"])}</p>'
            f'<blockquote>{escape(row[7])}</blockquote></div>')


def brief(lens_id, topic, *, name="이 상담자"):
    row = INTERVIEWS.get(lens_id)
    if not row or not topic or not _legacy_answers(topic):
        return None
    fourth, fifth = _picked(row, topic, 4), _picked(row, topic, 5)
    decision = decide(lens_id, topic['choice4'], topic['choice5'])
    return {"title": f"{name}이 먼저 가른 핵심", "axis": row[0],
            "html": (f'<p>말씀하신 장면은 <strong>{escape(fourth)}</strong>, '
                     f'그리고 <strong>{escape(fifth)}</strong> 쪽이오.</p>'
                     f'<p>{escape(decision["reading"])}</p>'
                     f'<p>{escape(decision["action"])}</p>'), "close": row[7],
            "action": decision['action'], "review": decision['review']}


def enrich_practice(practice, lens_id, topic, *, name="이 상담자"):
    """Attach the selected specialist's concrete judgement to today's action.

    These are intentionally separate fields: clients can make the sharp verdict
    prominent while folding generic workbook material away, avoiding twenty
    characters that all feel like the same checklist.
    """
    row = INTERVIEWS.get(lens_id)
    if not practice or not row or not topic or not _legacy_answers(topic):
        return practice
    fourth, fifth = _picked(row, topic, 4), _picked(row, topic, 5)
    decision = decide(lens_id, topic['choice4'], topic['choice5'])
    enriched = deepcopy(practice)
    enriched.update({
        "id": f"{practice.get('id', 'practice')}:{lens_id}",
        "version": max(4, int(practice.get("version", 1))),
        "specialist_name": name,
        "specialist_axis": row[0],
        "case_summary": f"{fourth} / {fifth}",
        "specialist_verdict": decision['reading'],
        "specialist_action": decision['action'],
        "specialist_close": row[7],
        "specialist_review": decision['review'],
        "source": "직접 고른 두 상황에 따른 실천 제안 · 사주 계산으로 확인한 사실이 아니오",
        "steps": [f'먼저 답을 확인하시오. {fourth} / {fifth}. 상황이 달라졌다면 답을 고쳐도 되오.',
                  decision['action'], decision['review']],
        "decision": decision['reading'],
        "scene": decision['reading'],
        "action": decision['action'],
        "source_kind": "selected_answers",
        "review": decision['review'],
        # Generic concern exercises can contradict the selected specialist
        # (e.g. no contact, rest first). Do not mix them into this action.
        "focus": row[0], "example": decision['action'], "trap": decision['review'],
    })
    return enriched
