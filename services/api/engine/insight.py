"""
꿰뚫는 풀이 — 셈에서 바로 나오는 **단정**과, 다음 장을 부르는 **물음**.

★ 왜 따로 두는가 (2026-12-05)

  첫풀이와 유료 풀이가 모두 바깥 글쓰기 서버(SAJU_AUTHOR_MODEL)에 매여
  있었고, 배포본에는 그 설정이 없어 첫 화면부터 503 이 나갔습니다.
  그리고 그 글쓰기 지시문은 성격 단정·시기를 금하고 「어느 쪽인지 직접
  가려 보시오」로 손님에게 판단을 돌려주었습니다 — 사주 집이 「당신은
  이렇소」를 말하지 않으니 꿰뚫는 맛이 없고, 잠긴 장은 맛보기가 빈칸
  (teaser="", chars=0)이라 남는 궁금증도 없었습니다.

  여기서는 손님이 실제로 묻는 것을 **센 값으로** 답합니다.
    · 나는 어떤 사람인가 — 일간 · 가장 많은 기운 · 강약 · 없는 기운
    · 나는 왜 그런 사람에게 끌리나, 맞는 사람은 누구인가 — 연인 자리 · 배우자 자리
    · 돈은 어떻게 들어오고 어디로 새나 — 재성 · 식상 · 비겁 · 강약
    · 어떤 일이 맞나 — 가장 많은 기운 · 상관과 정관
    · 언제 켜지나 — 세운 열 해를 실제로 세어 해와 나이로
    · 언제 힘이 붙나 — 대운에서 용신이 드는 10년

★ 지키는 선 (CLAUDE.md 절대 규칙)
  · 사건을 말하지 않습니다. 「켜지는 해」는 그 칸에 힘이 실리는 해이지
    일이 생기는 해가 아닙니다 — 매번 그렇게 적습니다.
  · 질병·수명·이혼 단정·투자 시점·재회 판정 없음. 사고팔 때를 정하지 않음.
  · 시각 미상이면 시주를 셈에서 뺍니다. 「없다」는 **보이는 글자**로 셉니다.
  · 뱅크는 하오체 한 벌 · 호칭 「그대」 한 벌. 말투는 voice 층이 가릅니다.
"""
from __future__ import annotations

import hashlib
import re
from collections import Counter
from html import escape

from .constants import (CHUNG, HAP, ELEMENT_OF_GAN, ELEMENT_OF_JI, GAN, GAN_SOUND, HIDDEN,
                        JI, JI_SOUND, TEN_GOD_GROUP, ten_god)
from .bank import josa

VERSION = "insight-v1"
GROUPS = ("비겁", "식상", "재성", "관성", "인성")
GW = {"비겁": "나와 같은 기운", "식상": "내보내는 기운", "재성": "쥐고 굴리는 기운",
      "관성": "책임과 틀의 기운", "인성": "받아들이고 기대는 기운"}
NUM = {0: "하나도", 1: "한", 2: "두", 3: "세", 4: "네", 5: "다섯", 6: "여섯", 7: "일곱", 8: "여덟"}
CONCERN_NAME = {"money": "돈", "work": "일", "love": "연애", "people": "사람",
                "dir": "갈 길", "health": "몸과 마음의 리듬", "real_estate": "집과 문서"}


def year_gz(y: int) -> str:
    return GAN[(y - 4) % 10] + JI[(y - 4) % 12]


def _g(tg: str) -> str:
    return TEN_GOD_GROUP[tg]


def _ji_tg(ji: str, day_gan: str) -> str:
    return ten_god(HIDDEN[ji][0][0], day_gan)


def _bold(text: str) -> str:
    # 「그대 일간」 처럼 이름씨 앞의 호칭은 「그대의」 로 적어 둡니다 — 호칭을
    # 「너」 로 갈면 「너 일간」 이 되기 때문이오 (「너의 일간」 은 바르오).
    text = re.sub(r"그대 (?=[가-힣0-9*{])", "그대의 ", text)
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", escape(text))


def _io(word: str) -> str:
    """하오체 「…이오/…요」 — 받침을 봅니다. 「화이오」 가 아니라 「화요」."""
    ch = word[-1]
    batchim = "가" <= ch <= "힣" and (ord(ch) - 0xAC00) % 28 != 0
    return word + ("이오" if batchim else "요")


# ══════════════════════════════════════════════════════════
# 표 — 일간 열 가지
# ══════════════════════════════════════════════════════════
DAY = {
 "甲": dict(tag="굽히지 않고 곧게 가는 사람", img="큰 나무",
   core="그대는 한번 옳다고 정한 길을 손해를 봐도 곧게 가는 사람이오. 굽히는 일이 남보다 몇 배 힘들고, 누가 등 떠밀면 오히려 버티오.",
   inner="겉으로는 대범해 보여도, 체면이 깎인 일 하나를 오래 곱씹소. 인정받지 못한 기억이 그대를 가장 오래 붙잡소.",
   misread="남들은 고집이라 하지만, 실은 한번 꺼낸 말을 무르는 것을 그대가 스스로 용납하지 못하는 것이오.",
   stress="일이 꼬이면 더 세게 밀어붙이오. 물러서는 것을 지는 것으로 여기기 때문이오. 그러다 혼자 다 떠안고 한꺼번에 지치오."),
 "乙": dict(tag="돌아가서 결국 닿는 사람", img="덩굴과 꽃",
   core="그대는 정면으로 부딪치지 않고 돌아가서 결국 원하는 데 닿는 사람이오. 부드러워 보이지만 끈질기기로는 누구에게도 안 지오.",
   inner="순해 보이지만 속으로는 누가 내 편이고 누가 아닌지 정확히 가려 두오. 한번 선을 그은 사람에게는 다시 마음을 잘 주지 않소.",
   misread="남들은 우유부단하다 하지만, 실은 판이 어느 쪽으로 기우는지 끝까지 지켜보는 중이오.",
   stress="일이 꼬이면 기댈 사람부터 찾소. 붙잡을 데가 있어야 다시 일어서는 결이라, 곁에 사람이 없을 때 가장 크게 흔들리오."),
 "丙": dict(tag="있는 자리를 환하게 만드는 사람", img="한낮의 해",
   core="그대는 있는 자리를 환하게 만드는 사람이오. 분위기가 가라앉으면 먼저 말을 꺼내고, 감정을 숨기는 데 서툴러 얼굴에 다 드러나오.",
   inner="사람들 앞에서 다 퍼주고 나서, 혼자 남으면 텅 빈 기분이 드는 날이 많소. 그대가 비춰 준 만큼 그대를 비춰 주는 사람은 드물다고 느끼기 쉬운 결이오.",
   misread="남들은 가볍다 하지만, 실은 남의 기분을 누구보다 빨리 읽고 먼저 움직이는 것이오.",
   stress="일이 꼬이면 화가 확 올랐다가 금방 식소. 다만 그 짧은 순간에 한 말이 오래 남소."),
 "丁": dict(tag="한 가지에 오래 타는 사람", img="등불",
   core="그대는 한 사람, 한 가지에 깊게 불을 켜는 사람이오. 겉은 조용해도 마음먹은 일에는 남보다 오래 타오.",
   inner="서운한 일을 말하지 않고 쌓아 두다가, 어느 날 조용히 마음을 거두오. 상대는 그날이 와서야 무슨 일이 있었는지 묻소.",
   misread="남들은 차갑다 하지만, 실은 아무에게나 마음을 열지 않는 것뿐이오. 연 사람에게는 누구보다 뜨겁소.",
   stress="일이 꼬이면 밖으로 터뜨리지 않고 안에서 태우오. 같은 장면을 머릿속에서 되감는 밤이 그 신호요."),
 "戊": dict(tag="흔들리지 않아 기대게 되는 사람", img="큰 산",
   core="그대는 흔들리지 않는 것이 무기인 사람이오. 남들이 우왕좌왕할 때 자리를 지키고, 그래서 사람들이 그대에게 기대오.",
   inner="다들 기대기만 하니, 정작 그대 짐을 내려놓을 데가 없소. 힘들다는 말을 꺼내는 데 남보다 오래 걸리오.",
   misread="남들은 느리고 무덤덤하다 하지만, 실은 다 보고 다 따진 뒤에야 움직이는 것이오.",
   stress="일이 꼬이면 입을 닫고 버티오. 버티는 힘이 큰 만큼, 놓아야 할 것까지 오래 쥐고 있게 되오."),
 "己": dict(tag="사람과 일을 길러 내는 사람", img="기름진 밭",
   core="그대는 사람과 일을 길러 내는 사람이오. 챙기고 맞춰 주는 데 능하고, 남의 사정을 제 일처럼 끌어안소.",
   inner="챙겨 준 만큼 돌아오지 않을 때 속으로 크게 서운해하면서도 티를 안 내오. 그 서운함이 쌓이는 곳이 그대 마음의 가장 무거운 칸이오.",
   misread="남들은 속을 모르겠다 하지만, 실은 상대에 맞춰 보여 줄 면을 고르는 것이오.",
   stress="일이 꼬이면 걱정이 걱정을 낳소. 아직 오지 않은 일까지 미리 끌어와 혼자 지치오."),
 "庚": dict(tag="옳고 그름이 분명한 사람", img="무쇠",
   core="그대는 옳고 그름이 분명한 사람이오. 결단이 빠르고, 아닌 건 아니라고 말해서 적도 생기오.",
   inner="한번 내 사람이라 여기면 끝까지 의리를 지키오. 그래서 그 의리가 배신당할 때 남보다 몇 배 크게 무너지오.",
   misread="남들은 독하다 하지만, 실은 미적대는 것을 못 견디는 것이오. 그대 안에는 의외로 여린 데가 많소.",
   stress="일이 꼬이면 단칼에 자르려 드오. 빨리 정리하는 힘이 있지만, 자르지 말아야 할 것까지 같이 잘리는 때가 있소."),
 "辛": dict(tag="기준이 높고 섬세한 사람", img="다듬은 보석",
   core="그대는 자기 기준이 높고 섬세한 사람이오. 남이 못 보는 흠을 먼저 보고, 대충 넘어가는 것을 못 참소.",
   inner="자존심이 다칠 일은 미리 피해 가서, 정말 원하는 것을 먼저 달라고 하지 못하오. 그래서 남이 먼저 알아주기를 기다리오.",
   misread="남들은 까다롭다 하지만, 실은 그대가 가장 까다롭게 구는 상대는 그대 자신이오.",
   stress="일이 꼬이면 말이 날카로워지오. 한마디로 상대를 베고 나서, 뒤에서 그 말을 혼자 오래 후회하오."),
 "壬": dict(tag="생각의 판이 큰 사람", img="큰 강",
   core="그대는 생각의 판이 큰 사람이오. 한곳에 묶이는 것을 답답해하고, 머릿속은 늘 다음 일로 흘러가 있소.",
   inner="겉으로는 태평해 보여도 머릿속 계산이 멈추지 않소. 남에게 다 말하지 않은 계획이 늘 두세 개는 있소.",
   misread="남들은 속을 알 수 없다 하지만, 실은 아직 다 정하지 않은 것을 입에 올리지 않는 것뿐이오.",
   stress="일이 꼬이면 판을 통째로 바꾸고 싶어지오. 새 길로 빠지는 속도가 빨라, 마무리 짓지 못한 일이 뒤에 남소."),
 "癸": dict(tag="말하지 않아도 먼저 알아채는 사람", img="스며드는 빗물",
   core="그대는 말하지 않아도 분위기를 먼저 알아채는 사람이오. 스며들듯 맞춰 움직이고, 그 눈치가 그대의 가장 큰 무기요.",
   inner="남의 감정까지 다 받아 와서, 혼자 지치는 날이 많소. 그대 기분이 어떤지는 정작 아무도 묻지 않는다고 느끼기 쉽소.",
   misread="남들은 소극적이라 하지만, 실은 판을 다 읽은 다음에야 움직이는 것이오.",
   stress="일이 꼬이면 혼자 숨어서 생각이 끝없이 깊어지오. 바깥에서 보면 아무 일 없어 보여 도움이 늦게 오오."),
}

TOP = {
 "비겁": "남이 시키는 대로 움직이는 것을 몸이 먼저 거부하오. 내 방식으로 할 때 힘이 몇 배로 나는 사람이오.",
 "식상": "생각한 것을 말하고 만들어야 직성이 풀리오. 하고 싶은 말을 못 하는 자리에서 가장 빨리 시드오.",
 "재성": "무엇을 보든 쓸모와 손익이 먼저 보이고, 현실 감각이 남보다 반 박자 빠르오.",
 "관성": "맡으면 해내야 하고, 남의 눈에 내가 어떻게 보이는지를 늘 의식하오. 인정받을 때 가장 크게 일하는 사람이오.",
 "인성": "움직이기 전에 충분히 알아야 하고, 납득이 안 되면 한 발도 안 나가오.",
}
STRENGTH = {
 "신강": "기운이 센 쪽이오. 남이 말려도 결국 제 뜻대로 하고, 그 힘이 일을 밀어붙이오. 다만 확신이 설 때 듣는 귀가 닫히오.",
 "신약": "기운이 여린 쪽이오. 혼자 다 떠안으면 금방 바닥이 나지만, 곁에 둘 사람과 자리를 잘 고르면 몇 배로 크는 사람이오.",
 "중화": "기운이 어느 한쪽으로 크게 기울지 않았소. 상황 따라 모양을 바꿀 줄 알아서, 도리어 「진짜 너는 어떤 사람이냐」는 말을 듣소.",
}
MISSING = {
 "비겁": "부탁을 거절하는 것이 유난히 힘들고, 내 편이 없다고 느끼는 때가 많소.",
 "식상": "하고 싶은 말을 삼키고, 나중에 혼자 「그때 그 말을 할걸」 하는 사람이오.",
 "재성": "내 몫을 먼저 말하는 것이 어색해서, 챙길 것을 늘 한 박자 늦게 챙기오.",
 "관성": "정해진 규칙보다 내 감을 믿고, 누가 위에서 누르면 숨이 막히오.",
 "인성": "힘들어도 도와 달라는 말을 못 하고, 무엇이든 혼자 해결하려 드오.",
}
FIX = {
 "비겁": "도움을 받는 것을 지는 것으로 여기지 마시오. 그대가 혼자 해낸 일의 절반은 둘이 했으면 반나절이면 끝났을 일이오.",
 "식상": "시작한 일 하나를 끝낸 다음에 새 일을 여시오. 그대에게 모자란 것은 생각이 아니라 마침표요.",
 "재성": "셈이 안 맞는 사람도 곁에 하나 두시오. 손익으로만 고른 자리에서는 그대가 가장 먼저 외로워지오.",
 "관성": "거절을 한 번 해 보시오. 그 한 번으로 그대 평판은 무너지지 않고, 그대 시간은 돌아오오.",
 "인성": "칠 할만 알면 움직이시오. 나머지 삼 할은 해 보면서 알게 되는 것이오.",
}
SPOUSE_DO = {
 "비겁": "그대에게 맞는 관계의 시험은 「이 사람 앞에서 내 방식대로 해도 되는가」요. 처음 석 달 안에 그것을 보시오.",
 "식상": "상대를 고치고 싶어질 때가 고비라 했소. 그 말이 목까지 차오르면, 바라는 것 하나만 골라 부탁의 꼴로 말하시오.",
 "재성": "설렘보다 생활을 보시오. 약속 시간, 돈 쓰는 법, 계획 세우는 법 — 이 셋이 맞는 사람 곁에서 그대는 오래 웃소.",
 "관성": "기준을 버리라는 말이 아니오. 다만 기준 셋 가운데 하나는 지워 두시오. 다 맞는 사람을 기다리면 기다림만 남소.",
 "인성": "그대를 다그치는 사람이 아니라 기다려 주는 사람을 고르시오. 그대가 말을 꺼내기까지 걸리는 시간을 참아 주는 사람이 답이오.",
}
WORK_DO = {
 "비겁": "지금 자리에서 「내 이름이 붙는 일」 하나를 만드시오. 작아도 그대 구역이 생기면 버티는 힘이 달라지오.",
 "식상": "결과물을 남기시오. 그대 실력은 말보다 만든 것에서 보이오 — 만든 것 한 장이 회의 열 번보다 낫소.",
 "재성": "성과를 숫자로 적어 두시오. 숫자가 쌓이면 그대 값을 다시 부를 수 있소.",
 "관성": "맡은 일의 범위를 글로 정해 두시오. 그대는 맡으면 다 하는 사람이라, 범위가 없으면 남의 일이 그대 일이 되오.",
 "인성": "자격 하나를 끝까지 따시오. 그대는 종이로 증명될 때 자리가 열리는 사람이오. 다만 둘째 자격은 첫째를 써 본 뒤에 시작하시오.",
}
PEOPLE_DO = {
 "신강": "곁에 그대에게 「아니」라고 말해 줄 사람 하나를 두시오. 그 사람이 그대의 가장 큰 귀인이오.",
 "신약": "부탁을 받으면 그 자리에서 답하지 말고 하루를 두시오. 그 하루가 그대를 지키오.",
 "중화": "모두에게 맞추지 말고, 그대가 먼저 연락하고 싶은 사람 셋만 꼽아 두시오. 그 셋이 그대 사람이오.",
}
DECADE_DO = {
 "비겁": "이 10년에는 홀로 서는 연습을 하시오. 내 이름으로 된 것 하나가 다음 칸의 밑천이오.",
 "식상": "이 10년에는 만들어 내보내시오. 쌓아 두면 흩어지고, 내보낸 것만 남는 칸이오.",
 "재성": "이 10년에는 돈의 길을 정리하시오. 들어오는 길과 나가는 길을 장부로 보는 사람이 이 칸을 이기오.",
 "관성": "이 10년에는 자리를 잡으시오. 직함·약속·관계를 정식으로 하는 일이 이 칸의 일이오.",
 "인성": "이 10년에는 배우고 쌓으시오. 문서와 자격, 돕는 사람을 모으는 칸이오.",
}
KIND = {"관성": "자리·평가 쪽", "식상": "내 것을 시작하는 쪽", "재성": "버는 길 쪽", "인성": "문서·배움 쪽", "비겁": "사람·경쟁 쪽"}
KEY_Q = {"love": "나와 오래 맞는 사람은 어떤 사람인가?", "money": "내 돈은 어디로 새고 있나?",
         "work": "지금 나를 지치게 하는 진짜 까닭은 무엇인가?", "people": "나를 지치게 하는 사람은 누구인가?",
         "dir": "나에게 힘이 붙는 10년은 언제 오나?", "health": "모자란 기운을 무엇으로 채우나?",
         "real_estate": "내가 재산을 쥐는 힘은 어느 정도인가?"}
SPOUSE = {
 "비겁": "배우자 자리에 **나와 같은 기운**이 앉아 있소. 친구 같은 사이를 원하고, 상대가 그대를 가르치려 드는 순간 마음이 식소.",
 "식상": "배우자 자리에 **내보내는 기운**이 앉아 있소. 가까워질수록 바라는 것이 많아져, 상대를 고치려 드는 순간이 관계의 고비가 되오.",
 "재성": "배우자 자리에 **쥐고 굴리는 기운**이 앉아 있소. 사랑도 생활이 받쳐 줘야 안심하는 사람이라, 계획 없는 상대 곁에서는 오래 못 버티오.",
 "관성": "배우자 자리에 **책임과 틀의 기운**이 앉아 있소. 설렘보다 「이 사람과 살 수 있나」를 먼저 재고, 상대에게 거는 기준이 높소.",
 "인성": "배우자 자리에 **받아들이고 기대는 기운**이 앉아 있소. 그대를 이해해 주고 품어 주는 사람이 필요하고, 다그치는 사람 앞에서는 입을 닫소.",
}
FIT = {"목": "앞으로 가자고 등을 밀어 주는 사람", "화": "표현이 따뜻하고 잘 웃는 사람",
       "토": "한결같고 쉽게 흔들리지 않는 사람", "금": "맺고 끊는 것이 분명한 사람",
       "수": "조용히 들어 주고 깊게 생각하는 사람"}
WORK = {
 "비겁": "남 밑보다 내 이름을 걸 때 힘이 나오. 조직에 있어도 「내 구역」이 있어야 버티오.",
 "식상": "기술·말·글·기획처럼 내 손에서 무언가 나오는 일이 맞소. 결재만 기다리는 자리에서는 시드오.",
 "재성": "숫자와 결과가 바로 보이는 일 — 영업·장사·운영이 맞소. 성과가 안 보이는 일은 금방 지루해하오.",
 "관성": "체계가 있는 조직, 직함과 책임이 분명한 자리가 맞소. 인정받을 때 가장 크게 일하오.",
 "인성": "배우고 쌓아서 자격과 전문성으로 서는 일이 맞소. 가르치거나 조언하는 자리에서 빛나오.",
}
DECADE = {
 "비겁": "내 힘으로 서는 10년 — 독립과 경쟁",
 "식상": "내보내는 10년 — 재능·표현·새로 시작함",
 "재성": "벌고 굴리는 10년 — 돈과 현실",
 "관성": "자리와 책임의 10년 — 직함·평가·관계를 정식으로 함",
 "인성": "배우고 쌓는 10년 — 공부·문서·돕는 손",
}
YEAR = {
 "비겁": "내 힘을 시험받는 해요. 동료와 경쟁자가 같이 늘고, 돈이 사람 따라 나가기 쉽소.",
 "식상": "하고 싶은 것이 터져 나오는 해요. 시작·표현·움직임이 커지는 만큼 말이 앞서기도 쉽소.",
 "재성": "돈과 현실이 앞에 서는 해요. 버는 일도 쓰는 일도 함께 커지오.",
 "관성": "자리와 책임이 들어오는 해요. 직책·평가·관계를 정식으로 하는 일에 힘이 실리오.",
 "인성": "배우고 준비하는 해요. 문서·공부·돕는 손이 들어오는 대신 움직임은 느려지오.",
}
OVER = {
 "목": "멈추지 못하고 계속 뻗는 결이오. 일을 줄이는 것보다 **멈추는 시각**을 정하는 것이 먼저요.",
 "화": "열이 위로 몰리는 결이오. 늦게 자고 몰아서 하는 생활이 그대 리듬을 가장 크게 흔드오.",
 "토": "쌓아 두고 안 움직이는 결이오. 생각과 짐이 같이 무거워지니, 몸을 먼저 움직여야 마음이 따라오오.",
 "금": "긴장을 놓지 못하는 결이오. 쉬는 날에도 어깨에 힘이 들어가 있으니, 힘을 빼는 법을 따로 익혀야 하오.",
 "수": "생각이 많아 쉬어도 쉰 것 같지 않은 결이오. 머리를 끄는 시간을 하루에 한 번 따로 두시오.",
}
LACK = {
 "목": "모자란 것은 **목**(뻗는 기운)이오. 아침 햇빛과 걷기, 새로 배우는 것 하나가 그대를 채우오.",
 "화": "모자란 것은 **화**(데우는 기운)요. 사람을 만나 웃는 시간, 몸을 데우는 일이 그대를 채우오.",
 "토": "모자란 것은 **토**(붙잡아 주는 기운)요. 같은 시각에 먹고 자는 규칙이 그대를 가장 크게 채우오.",
 "금": "모자란 것은 **금**(끊고 정리하는 기운)이오. 버리고 정리하는 날, 하루를 끊는 마침표가 그대를 채우오.",
 "수": "모자란 것은 **수**(식히고 쉬게 하는 기운)요. 충분한 잠과 혼자 있는 시간이 그대를 채우오.",
}


# ══════════════════════════════════════════════════════════
# 셈
# ══════════════════════════════════════════════════════════
class Facts:
    def __init__(self, f):
        self.f = f
        self.pills = [p for p in f.pillars if p.get("gz") and (f.hour_known or p["label"] != "시주")]
        self.n_chars = len(self.pills) * 2
        slots = []
        for p in self.pills:
            if p["label"] != "일주":
                slots.append((p["label"], p["gan"], ten_god(p["gan"], f.day_gan)))
            slots.append((p["label"], p["ji"], _ji_tg(p["ji"], f.day_gan)))
        self.slots = slots
        self.tg = Counter(t for *_, t in slots)
        self.grp = {g: sum(n for t, n in self.tg.items() if _g(t) == g) for g in GROUPS}
        self.el = Counter()
        for p in self.pills:
            self.el[ELEMENT_OF_GAN[p["gan"]]] += 1
            self.el[ELEMENT_OF_JI[p["ji"]]] += 1
        order = sorted(GROUPS, key=lambda g: (-self.grp[g], -sum(f.ten_gods.get(t, 0) for t in TEN_GOD_GROUP if _g(t) == g)))
        self.top = order[0]
        self.top_tied = self.grp[order[0]] == self.grp[order[1]]
        self.missing = [g for g in GROUPS if self.grp[g] == 0]
        self.partner = "관성" if f.sex == "F" else "재성"
        self.spouse = _g(_ji_tg(f.day_ji, f.day_gan))
        self.chars_word = NUM.get(self.n_chars, str(self.n_chars))

    def n(self, *tgs):
        return sum(self.tg[t] for t in tgs)

    def where(self, group):
        return [f"{lab} {ch}" for lab, ch, t in self.slots if _g(t) == group]

    # 세운 열 해
    def years(self, groups, span=10):
        f = self.f
        out = []
        for y in range(f.year_num, f.year_num + span):
            gz = year_gz(y)
            sg, jg = _g(ten_god(gz[0], f.day_gan)), _g(_ji_tg(gz[1], f.day_gan))
            score = (2 if sg in groups else 0) + (1 if jg in groups else 0)
            if score:
                out.append(dict(year=y, age=y - f.birth_year, gz=gz, score=score, kind=sg if sg in groups else jg,
                                clash=CHUNG.get(f.day_ji) == gz[1], hap=HAP.get(f.day_ji) == gz[1]))
        return out

    def decades(self):
        f = self.f
        rows = []
        for i, d in enumerate(f.daeun):
            y = f.birth_year + d["start_age"]
            yong = ELEMENT_OF_GAN[d["gan"]] == f.yongsin or ELEMENT_OF_JI[d["ji"]] == f.yongsin
            rows.append(dict(i=i, gz=d["gz"], age=d["start_age"], year=y, end=y + 9,
                             group=_g(d["ten_god"]), tg=d["ten_god"], yong=yong,
                             now=f.daeun_started and i == f.daeun_now))
        return rows

    def now_decade(self):
        return next((d for d in self.decades() if d["now"]), None)

    def next_strong(self):
        """모자란 기운이 드는 10년 — 지금이거나 다음."""
        now = self.now_decade()
        start = now["i"] if now else 0
        return next((d for d in self.decades() if d["i"] >= start and d["yong"]), None)


DOMAIN = {"love": None, "money": ("재성",), "work": ("관성", "식상"), "people": ("비겁", "인성"),
          "dir": None, "health": None, "real_estate": ("인성", "재성")}


def domain_groups(x: Facts, concern: str):
    if concern == "love":
        return (x.partner,)
    if concern in ("dir", "health"):
        return (x.top,) if concern == "dir" else ("인성",)
    return DOMAIN[concern]


# ══════════════════════════════════════════════════════════
# 장
# ══════════════════════════════════════════════════════════
def ch_self(x: Facts):
    f, d = x.f, DAY[x.f.day_gan]
    top_n = x.grp[x.top]
    lead = "가장 많은 것 가운데 하나" if x.top_tied else "가장 많은 것"
    ps = [
        f"그대 일간은 **{f.day_gan}**({GAN_SOUND[f.day_gan]}), {_io(d['img'])}. " + d["core"],
        f"그대 {x.chars_word} 글자 가운데 {lead}은 **{GW[x.top]}**({top_n}자)이오. " + TOP[x.top],
        STRENGTH[f.strength],
        "속을 들여다보면 이렇소. " + d["inner"],
        d["misread"],
    ]
    if x.missing:
        g = x.missing[0]
        ps.append(f"그리고 그대 글자 어디에도 **{GW[g]}이 하나도 없소**. " + MISSING[g])
    src = (f"근거 · 일간 {f.day_gan} · {GW[x.top]}({x.top}) {top_n}자 · "
           f"강약 {f.strength}(태어난 달이 {'받쳐 줌' if f.deuk_ryeong else '안 받쳐 줌'}, 발밑이 {'받쳐 줌' if f.deuk_ji else '안 받쳐 줌'})"
           + (f" · 없는 기운 {', '.join(x.missing)}" if x.missing else "")
           + ("" if f.hour_known else " · 태어난 시를 몰라 여섯 글자로 셈"))
    return dict(id="self", title="나라는 사람 — 겉과 속", paragraphs=ps, source=src,
                question="남들이 모르는 내 진짜 성격은 무엇인가?")


def ch_shadow(x: Facts):
    f, d = x.f, DAY[x.f.day_gan]
    ps = ["무너질 때의 그대부터 말하겠소. " + d["stress"]]
    if f.strength == "신강":
        ps.append("기운이 센 사람의 함정은 **혼자 해도 된다는 확신**이오. 그 확신이 맞을 때가 많아서, 틀릴 때도 멈추지 못하오.")
    elif f.strength == "신약":
        ps.append("기운이 여린 사람의 함정은 **다 받아 주는 것**이오. 거절 한 번을 미룬 값이 쌓여, 어느 날 한꺼번에 지치오.")
    else:
        ps.append("기운이 고른 사람의 함정은 **모두에게 맞추는 것**이오. 다 맞춰 주다 보면 그대가 원하는 것이 무엇이었는지 흐려지오.")
    for g in x.missing[1:3]:
        ps.append(f"**{GW[g]}**도 글자에 없소. " + MISSING[g])
    over = max(GROUPS, key=lambda g: x.grp[g])
    if x.grp[over] >= 3:
        ps.append(f"**{GW[over]}**이 {x.grp[over]}자로 넘치는 것도 그림자요. 넘치는 기운은 장점이 지나쳐 단점이 되는 자리이오.")
    ps.append("그대가 바꿀 한 가지만 꼽겠소. " + FIX[x.top])
    return dict(id="shadow", title="내가 모르는 나 — 무너지는 순간과 바꿀 한 가지", paragraphs=ps,
                source=f"근거 · 일간 {f.day_gan} · 강약 {f.strength} · 가장 많은 기운 {x.top} {x.grp[x.top]}자"
                       + (f" · 없는 기운 {', '.join(x.missing)}" if x.missing else ""),
                question="일이 꼬일 때 나는 왜 늘 같은 실수를 하나?")


def ch_love(x: Facts):
    f = x.f
    p = x.grp[x.partner]
    jeong, pyeon = (x.n("정관"), x.n("편관")) if x.partner == "관성" else (x.n("정재"), x.n("편재"))
    ps = []
    if p == 0:
        ps.append(f"그대 {x.chars_word} 글자 어디에도 **연인 자리의 글자가 없소**. 사랑이 없다는 뜻이 아니오. 연애가 삶의 한가운데 칸에 앉아 있지 않아서, 사람이 들어와도 내 일과 내 생활보다 앞에 두지 못하오. 그래서 상대 쪽이 먼저 「나는 늘 뒷순위」라고 느끼기 쉽소.")
    elif p >= 3:
        ps.append(f"연인 자리의 글자가 **{p}자**나 되오. 사람이 끊이지 않는 결이지만, 그만큼 고르기가 어렵소. 이 사람이다 싶다가도 다른 쪽이 눈에 들어오는 순간이 오오.")
    else:
        ps.append(f"연인 자리의 글자가 **{p}자**요. 아무나 만나지 않지만, 한번 마음이 가면 그 사람이 생활 전체로 번지는 결이오.")
    if pyeon > jeong:
        ps.append("그대가 끌리는 쪽은 **편**(偏)이오 — 예측이 안 되고 그대를 흔드는 사람. 안정적인 사람을 만나면 편하긴 한데 설레지 않아 오래 못 가오. 설렘과 편안함이 한 사람에게서 나오지 않는 것, 그것이 그대 연애가 되풀이되는 자리요.")
    elif jeong > pyeon:
        ps.append("그대가 끌리는 쪽은 **정**(正)이오 — 말과 행동이 같은 사람, 믿을 수 있는 사람. 대신 확신이 설 때까지 오래 재서, 좋은 사람을 놓치고 나서야 제 마음을 아는 때가 있소.")
    elif p:
        ps.append("끌림에 **정**(正)과 **편**(偏)이 같은 수로 섞여 있소. 머리는 안정적인 사람을 고르는데 마음은 흔드는 사람에게 가서, 둘 사이를 오가는 결이오.")
    ps.append(SPOUSE[x.spouse])
    key = len(ps)
    ps.append(f"그러면 맞는 사람은 누구인가. 그대를 살리는 기운(용신)은 **{_io(f.yongsin)}**. 그대 곁에 오래 남는 사람은 **{FIT[f.yongsin]}**이오. 끌리는 사람과 맞는 사람이 같다면 다행이고, 다르다면 그 차이가 그대 연애의 숙제요.")
    ps.append(SPOUSE_DO[x.spouse])
    if f.ilji_chung:
        ps.append("그리고 배우자 자리가 다른 글자와 **부딪치고 있소**. 가까울수록 사소한 일로 크게 부딪히고, 거리를 두어야 다시 애틋해지는 결이오. 함께 지내는 거리를 어떻게 두느냐가 이 자리를 푸는 열쇠요.")
    doh = next((s for s in f.sinsal if s.get("key") == "dohwa"), None)
    if doh:
        ps.append(f"**도화**(사람을 끄는 별)가 {', '.join(doh['at'])}에 있소. 그대는 모르는 사이에 사람들이 먼저 다가오는 일이 잦소.")
    src = (f"근거 · 연인 자리({x.partner}) {p}자 — 정 {jeong} · 편 {pyeon} · 배우자 자리 일지 {f.day_ji} = {x.spouse} · "
           f"용신 {f.yongsin}" + (" · 일지 충" if f.ilji_chung else "") + (" · 도화" if doh else ""))
    return dict(id="love", title="내가 끌리는 사람과 실제로 맞는 사람", paragraphs=ps, source=src, key=key, key_q=KEY_Q["love"],
                question="나는 왜 늘 비슷한 사람에게 끌리고, 진짜 맞는 사람은 누구인가?")


def ch_money(x: Facts):
    f = x.f
    jae, sik, bi, inn, gwan = (x.grp[g] for g in ("재성", "식상", "비겁", "인성", "관성"))
    ps = []
    if sik and jae:
        ps.append(f"버는 방식부터 말하겠소. 그대는 **만들어서 버는 사람**이오 — 내보내는 기운 {sik}자가 쥐는 기운 {jae}자로 이어지오. 손·말·기술이 밖으로 나가야 돈이 들어오고, 남의 돈을 지키기만 하는 자리에서는 오래 못 버티오.")
    elif jae:
        ps.append(f"버는 방식부터 말하겠소. 그대는 **굴려서 버는 사람**이오 — 쥐는 기운이 {jae}자인데 내보내는 기운은 글자에 없소. 남이 만든 판에서 셈을 맡을 때 돈이 붙고, 맨손으로 내 것을 만들 때는 오래 걸리오.")
    elif sik:
        ps.append(f"그대 글자에 쥐는 기운은 없는데 내보내는 기운이 {sik}자요. 돈을 좇으면 힘이 안 나고, **좋아하는 것을 하다 보니 돈이 따라오는 길**이 그대 길이오.")
    else:
        ps.append("그대 글자에는 버는 기운도 쥐는 기운도 겉에 없소. 돈이 들어오는 길이 그대 손이 아니라 **자리와 사람**에 있소 — 좋은 조직, 좋은 윗사람 아래서 돈이 붙는 결이오.")
    if x.n("정재") > x.n("편재"):
        ps.append("들어오는 돈의 결은 **정재** — 꼬박꼬박 들어오는 돈이오. 한 번에 크게 버는 돈은 그대 돈이 아니고, 쌓는 돈이 그대 돈이오.")
    elif x.n("편재") and x.n("편재") == x.n("정재"):
        ps.append("들어오는 돈의 결에 **정재**(꼬박꼬박 들어오는 돈)와 **편재**(크게 굴리는 돈)가 같은 수로 있소. 월급 같은 돈에 기대면서도 늘 한 번에 굴릴 판을 곁눈질하는 사람이오.")
    elif x.n("편재"):
        ps.append("들어오는 돈의 결은 **편재** — 크게 굴리는 돈이오. 판을 보는 감이 있지만, 들어온 만큼 크게 나가는 것도 같은 결이오.")
    if jae and bi >= jae + 2:
        leak = f"**돈이 새는 구멍은 사람이오.** 나와 같은 기운이 {bi}자, 돈 글자가 {jae}자라 돈이 들어오면 사람이 먼저 알고 찾아오오. 빌려주고 못 받은 돈, 그대가 낸 밥값을 한 달만 세어 보시오."
    elif f.strength == "신약" and jae >= 3:
        leak = f"**돈 그릇이 버거운 짜임이오.** 돈 글자가 {jae}자로 많은데 감당할 기운이 여리오. 크게 벌려 할수록 몸과 마음이 먼저 닳으니, 그대는 버는 것보다 **지키는 것**에서 남는 사람이오."
    elif inn >= 3 and jae <= 1:
        leak = f"**돈이 새는 구멍은 준비요.** 받아들이는 기운이 {inn}자라, 확실히 알기 전에는 움직이지 않소. 그 사이 기회가 지나가고, 공부와 자격에 쓰는 돈이 버는 돈보다 앞서기 쉽소."
    elif sik >= 3:
        leak = f"**돈이 새는 구멍은 벌이는 것이오.** 내보내는 기운이 {sik}자라 시작하는 일은 많은데 끝까지 거둬들이는 일이 적소. 벌여 놓은 일의 수를 세어 보시오."
    elif gwan >= 3:
        leak = f"**돈이 새는 구멍은 체면이오.** 책임과 틀의 기운이 {gwan}자라, 남 보기에 해야 할 지출을 끊지 못하오. 경조사·선물·한턱이 그대 지출의 큰 칸이오."
    elif not jae:
        leak = "**돈이 새는 구멍은 값을 안 매기는 것이오.** 내 일의 값을 먼저 말하지 않으니, 받을 만큼 못 받소."
    elif x.n("편재") >= x.n("정재"):
        leak = f"**돈이 새는 구멍은 큰 판이오.** 편재가 {x.n('편재')}자라 한 번에 굴리려는 마음이 크오. 잘 풀릴 때 판을 키우다가, 들어온 것보다 크게 내보내는 때가 오오."
    elif not sik:
        leak = "**돈이 새는 구멍은 한 군데 몰아 두는 것이오.** 쥐는 힘은 있는데 새로 만들어 내는 통로가 글자에 없어, 들어오는 길이 하나 막히면 한꺼번에 마르오."
    else:
        leak = f"**돈이 새는 구멍은 기분이오.** 글자에서 {f.strong_el} 기운이 가장 세서({x.el.get(f.strong_el, 0)}자), 마음이 크게 움직일 때 지갑도 같이 열리오."
    key = len(ps)
    ps.append(leak)
    if f.strength == "신강":
        ps.append("그릇은 작지 않소. 기운이 세서 들어온 돈을 감당할 힘이 있소. 그대에게 돈은 그릇이 아니라 **때**의 문제요." if jae
                  else "기운은 센데 쥘 것이 글자에 없어, 힘이 돈이 아닌 데로 새기 쉽소. 힘을 돈으로 바꾸는 통로 하나를 정하는 것이 먼저요.")
    elif f.strength == "신약":
        ps.append("기운이 여린 쪽이라, 혼자 버는 것보다 **함께 버는 판**에서 몫이 커지오.")
    else:
        ps.append("어느 한쪽으로 기울지 않아, 큰 한 방보다 꾸준함이 그대 그릇을 키우오.")
    src = f"근거 · 쥐는 기운(재성) {jae}자(정재 {x.n('정재')} · 편재 {x.n('편재')}) · 내보내는 기운(식상) {sik}자 · 나와 같은 기운(비겁) {bi}자 · 강약 {f.strength}"
    ps.append("들어온 날 바로 떼어 두는 칸 하나를 만드시오. 그대 결에서는 의지보다 **칸**이 돈을 지키오.")
    return dict(id="money", title="돈이 들어오는 길과 새는 구멍", paragraphs=ps, source=src, key=key, key_q=KEY_Q["money"],
                question="나는 돈을 어떻게 버는 사람이고, 돈은 어디로 새고 있나?")


def ch_work(x: Facts):
    f = x.f
    ps = [f"그대에게 맞는 일의 모양은 가장 많은 기운이 정하오 — **{GW[x.top]}**({x.grp[x.top]}자). " + WORK[x.top]]
    if x.n("상관") and x.n("정관"):
        ps.append("그대 글자에는 **상관**(틀린 것을 못 참는 기운)과 **정관**(윗사람·규칙)이 함께 있소. 옳은 말을 하고도 윗사람 눈 밖에 나는 자리에 서기 쉬운 짜임이오. 그대가 조직에서 지치는 까닭은 일이 아니라 이 부딪침이오.")
    gwan = x.grp["관성"]
    if gwan == 0:
        ps.append("**책임과 틀의 기운이 글자에 없소.** 직장이 그대를 묶는다고 느끼는 순간 숨이 막히고, 「언젠가 내 일」을 자주 떠올리는 사람이오.")
    elif gwan >= 3:
        ps.append(f"책임과 틀의 기운이 **{gwan}자**요. 일을 맡으면 거절을 못 해서, 그대 자리에는 늘 남의 일까지 얹혀 있소.")
    if x.n("편관") >= 2:
        ps.append(f"**편관**이 {x.n('편관')}자요. 압박이 센 자리에서 오히려 실력이 나오는 사람이지만, 그 압박이 끝나지 않는 자리에 오래 있으면 쉬어도 쉰 것 같지 않소.")
    if x.grp["인성"] == 0 and x.grp["식상"]:
        ps.append("받아들이는 기운이 없고 내보내는 기운이 있어, 배우고 나서 하는 사람이 아니라 **하면서 배우는 사람**이오. 교육만 길게 받는 자리에서 그대 장점이 묻히오.")
    mc = next((s for s in f.sinsal if s.get("key") == "munchang"), None)
    if mc:
        ps.append(f"**문창귀인**이 {', '.join(mc['at'])}에 있소 — 글·말·배움으로 길이 열리는 별이오.")
    ps.append(STRENGTH_WORK[f.strength])
    ps.append(WORK_DO[x.top])
    src = f"근거 · 가장 많은 기운 {x.top} {x.grp[x.top]}자 · 관성 {gwan}자(정관 {x.n('정관')} · 편관 {x.n('편관')}) · 상관 {x.n('상관')}자 · 강약 {f.strength}" + (" · 문창귀인" if mc else "")
    return dict(id="work", title="내게 맞는 일과 나를 지치게 하는 자리", paragraphs=ps, source=src, key=1, key_q=KEY_Q["work"],
                question="나는 어떤 일을 해야 힘이 나고, 왜 지금 자리에서 지치나?")


STRENGTH_WORK = {
    "신강": "기운이 센 쪽이라, 판을 맡겨 주면 끝까지 끌고 가오. 반대로 결정권 없이 시키는 일만 하는 자리에서는 힘이 엉뚱한 데로 새오.",
    "신약": "기운이 여린 쪽이라, 혼자 다 책임지는 자리보다 **좋은 팀 안의 한 칸**에서 실력이 몇 배로 나오오.",
    "중화": "기운이 고른 쪽이라, 어느 자리에서든 적응은 하오. 그래서 도리어 「여기가 내 자리인가」를 오래 묻게 되오.",
}


def ch_people(x: Facts):
    f = x.f
    bi, inn, gwan = x.grp["비겁"], x.grp["인성"], x.grp["관성"]
    ps = []
    if bi >= 3:
        ps.append(f"그대 곁에는 사람이 많소 — 나와 같은 기운이 **{bi}자**요. 그런데 그 사람들이 곧 경쟁자이기도 하오. 가장 가까운 사람과 같은 것을 두고 겨루게 되는 장면이 그대가 관계에서 넘는 고비요.")
    elif bi == 0:
        ps.append("나와 같은 기운이 글자에 **하나도 없소**. " + MISSING["비겁"] + " 그대 편을 들어 줄 사람을 일부러 만들어야 하는 사람이오.")
    else:
        ps.append(f"나와 같은 기운이 {bi}자요. 사람을 넓게 두기보다 몇 사람을 깊게 두는 결이오.")
    if inn >= 2:
        ps.append(f"받아들이고 기대는 기운이 **{inn}자**라, 그대를 끌어 주는 윗사람이 곁에 생기는 결이오. 다만 기대는 쪽에 오래 머물면 내 결정까지 남에게 넘기게 되오.")
    elif inn == 0:
        ps.append("기대는 기운이 없어 무엇이든 혼자 해결하오. 그래서 사람들은 그대가 도움이 필요 없는 줄 아오 — 그대가 먼저 말하지 않으면 아무도 손을 내밀지 않소.")
    key = len(ps)
    if gwan >= 3:
        ps.append(f"책임의 기운이 {gwan}자라, 그대를 평가하고 요구하는 사람이 늘 곁에 있소. 그대를 지치게 하는 사람은 대개 이 **요구하는 사람**이오.")
    elif f.strength == "신강":
        ps.append("그대를 지치게 하는 사람은 **그대만큼 고집 센 사람**이오. 둘 다 물러서지 않으니 작은 일이 큰 싸움이 되오.")
    else:
        ps.append("그대를 지치게 하는 사람은 **기대기만 하는 사람**이오. 받아 주는 그대가 먼저 바닥나오.")
    for h in (f.helpers or [])[:2]:
        ps.append(f"**{h['sinsal']}**(돕는 별)이 {h['pillar']}에 있소. {h['who']} 쪽 자리라, 그 자리의 사람들에게서 돕는 손이 오는 결이오.")
    if f.ilji_chung:
        ps.append("배우자 자리가 다른 글자와 부딪치고 있어, **가까운 사람일수록** 부딪치기 쉽소. 멀리 있는 사람에게 너그럽고 가까운 사람에게 날카로운 그대를, 그대도 알고 있을 것이오.")
    src = f"근거 · 비겁 {bi}자 · 인성 {inn}자 · 관성 {gwan}자 · 강약 {f.strength}" + (f" · 귀인 {', '.join(h['sinsal'] for h in (f.helpers or [])[:2])}" if f.helpers else "")
    ps.append(PEOPLE_DO[f.strength])
    return dict(id="people", title="내 곁의 사람 — 돕는 사람과 지치게 하는 사람", paragraphs=ps, source=src, key=key, key_q=KEY_Q["people"],
                question="누가 나를 돕고, 누가 나를 지치게 하나?")


def ch_rhythm(x: Facts):
    f = x.f
    ps = [f"그대 글자에서 가장 센 기운은 **{_io(f.strong_el)}**. " + OVER[f.strong_el], LACK[f.weak_el]]
    if x.el.get(f.weak_el, 0) == 0:
        ps.append(f"{f.weak_el} 기운은 그대 {x.chars_word} 글자 겉에 **한 자도 없소**. 그래서 이 기운은 타고난 것으로 채워지지 않고, 생활로 들여야 들어오오.")
    ps.append(f"지칠 때의 그대는 이렇소. {DAY[f.day_gan]['stress']}")
    ps.append("이 풀이는 몸의 병을 말하지 않소. 몸이 보내는 신호는 의사에게 보이시오. 여기서 말하는 것은 **리듬** — 언제 무너지고 무엇으로 채우는가요.")
    src = f"근거 · 기운 셈(가중치) 목 {f.elements['목']} · 화 {f.elements['화']} · 토 {f.elements['토']} · 금 {f.elements['금']} · 수 {f.elements['수']} · 가장 센 기운 {f.strong_el} · 가장 얇은 기운 {f.weak_el}"
    return dict(id="rhythm", title="내가 무너지는 리듬과 채우는 법", paragraphs=ps, source=src, key=1, key_q=KEY_Q["health"],
                question="나는 왜 쉬어도 피곤하고, 무엇으로 채워야 하나?")


def ch_estate(x: Facts):
    f = x.f
    inn, jae = x.grp["인성"], x.grp["재성"]
    ps = []
    if inn >= 2:
        ps.append(f"문서와 터의 기운(인성)이 **{inn}자**로 두텁소. 집·계약·자격 같은 종이가 그대 삶에서 큰 자리를 차지하고, 문서를 쥐어야 마음이 놓이는 사람이오.")
    elif inn == 0:
        ps.append("문서의 기운(인성)이 글자에 **없소**. 집 문제를 서류보다 사람 말로 정하기 쉬운 결이라, 계약서의 한 줄을 끝까지 읽는 것이 그대에게 가장 큰 일이오.")
    else:
        ps.append("문서의 기운(인성)이 한 자요. 문서를 가볍게 보지는 않지만, 마음이 급할 때 확인을 건너뛰는 결이오.")
    ps.append(f"재산을 쥐는 기운(재성)은 {jae}자요. " + ("쥐는 힘이 있어 한번 쥔 것은 오래 지키오." if jae >= 2 else "쥐는 힘이 얇아, 큰 것을 한 번에 쥐기보다 작게 나눠 쌓는 것이 그대 결이오."))
    ps.append("이 풀이는 사고팔 때를 정해 주지 않소. 그것은 숫자와 계약서가 정할 일이오. 여기서 세는 것은 **문서의 기운이 움직이는 해** — 그대 마음이 집과 터로 기우는 때요.")
    return dict(id="estate", title="집과 문서 — 내가 터를 다루는 방식", paragraphs=ps, key=1, key_q=KEY_Q["real_estate"],
                source=f"근거 · 인성 {inn}자 · 재성 {jae}자 · 강약 {f.strength}",
                question="나는 집과 계약을 어떻게 다루는 사람인가?")


def ch_dir(x: Facts):
    f = x.f
    ps = [f"그대가 갈 길의 모양은 가장 많은 기운이 정하오 — **{GW[x.top]}**. " + WORK[x.top]]
    now, nxt = x.now_decade(), x.next_strong()
    if now:
        ps.append(f"지금 그대는 **{now['age']}살에 들어온 10년**({now['year']}~{now['end']}년, {now['gz']}) 안에 있소. 이 10년은 {DECADE[now['group']]}이오.")
    key = len(ps)
    if nxt and now and nxt["i"] == now["i"]:
        ps.append(f"그리고 지금 이 10년이 그대를 살리는 **{f.yongsin}** 기운이 드는 구간이오. 힘이 붙어 있는 때라, 미뤄 둔 것을 꺼낼 자리가 바로 여기요.")
    elif nxt:
        ps.append(f"그대를 살리는 **{f.yongsin}** 기운이 드는 10년은 **{nxt['age']}살({nxt['year']}년)**에 시작하오. 지금은 그 문 앞까지 걸어가는 시간이오.")
    else:
        ps.append(f"앞으로의 10년 단위 흐름에서 그대를 살리는 **{f.yongsin}** 기운이 크게 드는 구간은 보이지 않소. 그래서 그대는 흐름을 기다리는 사람이 아니라 **스스로 그 기운을 들이는 사람**이오.")
    if now:
        ps.append(DECADE_DO[now["group"]])
    return dict(id="dir", title="내가 갈 길의 모양과 힘이 붙는 때", paragraphs=ps, key=key, key_q=KEY_Q["dir"],
                source=f"근거 · 가장 많은 기운 {x.top} · 용신 {f.yongsin} · 대운 " + " ".join(d["gz"] for d in x.decades()[:6]),
                question="나는 어디로 가야 하고, 언제 풀리나?")


CORE = {"love": ch_love, "money": ch_money, "work": ch_work, "people": ch_people,
        "dir": ch_dir, "health": ch_rhythm, "real_estate": ch_estate}

SCORE_WORD = {3: "가장 세게 켜지는 해 — 하늘 글자와 땅 글자가 모두 그 칸이오",
              2: "겉으로 드러나는 해 — 하늘 글자가 그 칸이오",
              1: "속에서 움직이는 해 — 땅 글자가 그 칸이라 마음과 사정이 먼저 바뀌오"}
WHEN_WHAT = {"love": "연애", "money": "돈", "work": "일", "people": "사람", "dir": "그대 기운",
             "health": "쉬고 채우는 기운", "real_estate": "문서"}


def ch_when(x: Facts, concern: str):
    f = x.f
    groups = domain_groups(x, concern)
    hits = x.years(groups)
    what = WHEN_WHAT[concern]
    ps = []
    if hits:
        best = max(hits, key=lambda h: (h["score"], -h["year"]))
        ps.append(f"앞으로 열 해({f.year_num}~{f.year_num + 9}년) 가운데 **{what} 칸이 켜지는 해는 {len(hits)}번**이오.")
        ps.append(f"그중 가장 센 해는 **{best['year']}년({best['age']}살)**이오.")
        for h in hits:
            line = f"**{h['year']}년 · {h['age']}살 · {h['gz']}** — {SCORE_WORD[h['score']]}."
            if len(groups) > 1:
                line += f" 켜지는 쪽은 {KIND[h['kind']]}이오."
            if h["clash"]:
                line += " 이해는 배우자 자리를 흔드는 글자도 함께 오오."
            elif h.get("hap") and concern == "love":
                line += " 이해는 배우자 자리와 **합**이 드는 해라, 관계를 묶고 정식으로 하는 쪽에 힘이 실리오."
            ps.append(line)
    else:
        ps.append(f"앞으로 열 해 안에는 {what} 칸이 세운으로 켜지는 해가 없소. 그대 {josa(what, '은', '는')} 해마다 오는 바람이 아니라 10년 단위의 흐름으로 움직이오.")
    now = x.now_decade()
    if now and now["group"] in groups:
        ps.append(f"그리고 지금 지나는 10년({now['year']}~{now['end']}년) 자체가 그 칸이 켜진 구간이오. 해마다의 켜짐이 그 위에 한 겹 더 얹히오.")
    if hits:
        ps.append(f"이 표를 쓰는 법은 하나요. 다른 해에는 준비하고, 가장 센 **{best['year']}년**에 미뤄 둔 것을 꺼내시오.")
    ps.append("켜진다는 것은 그 일이 생긴다는 말이 아니오. 그 자리에 **힘이 실리는 해**라는 뜻이오 — 그해에 움직이면 힘을 받고, 비켜 가면 조용히 지나가오.")
    return dict(id="when", title=f"{CONCERN_NAME[concern]} 칸이 켜지는 해 — 앞으로 열 해", paragraphs=ps,
                source=f"근거 · 세운 {f.year_num}~{f.year_num + 9}년을 일간 {f.day_gan} 기준 십신으로 셈 · 본 칸 {', '.join(groups)}",
                question=f"앞으로 {CONCERN_NAME[concern]} 문제가 움직이는 해는 언제인가?", hits=hits)


def ch_map(x: Facts):
    f = x.f
    rows = x.decades()
    ps = []
    nxt = x.next_strong()
    now = x.now_decade()
    if now:
        ps.append(f"그대는 지금 **{now['age']}살에 들어온 10년**({now['year']}~{now['end']}년) 안에 있소. 이 칸은 {DECADE[now['group']]}이오.")
    past = [d for d in rows if d["yong"] and d["end"] < f.year_num]
    ahead = [d for d in rows if d["yong"] and d["end"] >= f.year_num]
    if ahead:
        ages = ", ".join(f"{d['age']}살({d['year']}년)" for d in ahead[:3])
        ps.append(f"그대를 살리는 **{f.yongsin}** 기운이 드는 10년, 곧 **힘이 붙는 구간**은 앞으로 **{ages}**에 시작하오."
                  + (f" 지나온 {', '.join(str(d['age']) + '살' for d in past)} 구간도 그런 칸이었소." if past else ""))
    elif past:
        ps.append(f"그대를 살리는 {f.yongsin} 기운이 드는 10년은 {', '.join(str(d['age']) + '살' for d in past)}에 이미 지나왔소. 앞으로는 흐름보다 생활로 그 기운을 들이는 사람이오.")
    else:
        ps.append(f"그대 평생의 10년 단위 흐름에는 그대를 살리는 {f.yongsin} 기운이 크게 드는 구간이 드물소. 흐름을 기다리기보다 생활로 그 기운을 들이는 것이 그대 길이오.")
    items = []
    for d in rows:
        mark = (" ★ 힘이 붙는 10년" if d["yong"] else "") + (" ← 지금" if d["now"] else "")
        items.append(f"**{d['age']}~{d['age'] + 9}살 · {d['year']}~{d['end']}년 · {d['gz']}** — {DECADE[d['group']]}{mark}")
    if now:
        left = now["end"] - f.year_num + 1
        ps.append(DECADE_DO[now["group"]])
        ps.append(f"지금 10년은 {left}해 남았소. " + ("다음 10년이 힘이 붙는 구간이니, 지금은 그 문을 열 준비를 하는 때요." if nxt and nxt["i"] == now["i"] + 1 else
                                                     "지금 10년이 힘이 붙는 구간이니, 미뤄 둔 것을 꺼낼 때요." if nxt and nxt["i"] == now["i"] else
                                                     "이 10년에 쌓은 것이 다음 칸의 바탕이 되오."))
    return dict(id="map", title="평생 지도 — 10년마다 바뀌는 칸과 힘이 붙는 때", paragraphs=ps, items=items,
                source=f"근거 · 대운 {'순행' if f.forward else '역행'} · 첫 대운 {rows[0]['age'] if rows else '-'}살 · 용신 {f.yongsin}",
                question="내 인생은 언제 풀리고, 지금은 어디쯤인가?")


def ch_year(x: Facts):
    f = x.f
    ps = []
    for y in (f.year_num, f.year_num + 1):
        gz = year_gz(y)
        g = _g(ten_god(gz[0], f.day_gan))
        line = f"**{y}년 · {gz} · {y - f.birth_year}살** — " + YEAR[g]
        if CHUNG.get(f.day_ji) == gz[1]:
            line += " 이해는 배우자 자리(일지)를 흔드는 글자가 들어오니, 가까운 관계와 사는 자리에 움직임이 생기기 쉽소."
        ps.append(line)
    g_next = _g(ten_god(year_gz(f.year_num + 1)[0], f.day_gan))
    ps.append(f"내년에 쓸 한 가지 — " + {"비겁": "같이 하자는 제안은 돈과 몫부터 글로 정하고 시작하시오.",
        "식상": "시작은 하나만 하시오. 둘을 벌이면 둘 다 반쪽이 되는 해요.",
        "재성": "들어오는 만큼 나가는 길도 커지니, 큰 지출은 한 달을 묵혀서 정하시오.",
        "관성": "맡는 일의 범위를 먼저 정하고 맡으시오. 이름이 오르는 만큼 짐도 오르는 해요.",
        "인성": "배우는 것 하나를 정해 끝까지 하시오. 다만 준비만 하다 해를 넘기지는 마시오."}[g_next])
    ps.append("해마다의 기운은 바람이고, 10년의 기운은 계절이오. 바람만 보고 옷을 바꾸지 말고, 계절 안에서 바람을 읽으시오.")
    return dict(id="year", title=f"{f.year_num}년과 {f.year_num + 1}년 — 올해와 내년의 바람", paragraphs=ps,
                source=f"근거 · 세운 {year_gz(f.year_num)} · {year_gz(f.year_num + 1)} · 일간 {f.day_gan} · 일지 {f.day_ji}",
                question="올해와 내년, 나에게 무엇이 들어오나?")


def ch_move(x: Facts):
    """움직이는 해 — 일지(내 자리·가까운 관계)와 월지(일터·사는 터)를 치는 해."""
    f = x.f
    month = next((p for p in x.pills if p["label"] == "월주"), None)
    ps = []
    rows = []
    for y in range(f.year_num, f.year_num + 10):
        gz = year_gz(y)
        hits = []
        if CHUNG.get(f.day_ji) == gz[1]:
            hits.append("일지(내 자리·가까운 관계)")
        if month and CHUNG.get(month["ji"]) == gz[1]:
            hits.append("월지(일터·사는 터)")
        if hits:
            rows.append((y, y - f.birth_year, gz, hits))
    yeokma = next((s for s in f.sinsal if s.get("key") == "yeokma"), None)
    if yeokma:
        ps.append(f"그대 글자에는 **역마**(움직이는 별)가 {', '.join(yeokma['at'])}에 있소. 한자리에 오래 묶이면 답답해지고, 움직일 때 길이 열리는 사람이오.")
    else:
        ps.append("그대 글자에는 역마(움직이는 별)가 없소. 스스로 판을 옮기기보다 한자리에서 뿌리를 내릴 때 힘이 나는 사람이라, 움직임은 대개 **바깥에서 먼저** 오오.")
    if rows:
        ps.append(f"앞으로 열 해 가운데 그대 자리를 흔드는 글자가 드는 해는 **{len(rows)}번**이오.")
        for y, a, gz, hits in rows:
            ps.append(f"**{y}년 · {a}살 · {gz}** — {' · '.join(hits)}를 치는 해요. 이사·이직·관계의 거리처럼 **있던 자리가 움직이기 쉬운 해**이오.")
    else:
        ps.append("앞으로 열 해 안에는 그대 자리를 정면으로 치는 해가 없소. 큰 움직임은 그대가 정할 때 오는 결이오.")
    ps.append("흔든다는 것은 나빠진다는 말이 아니오. 굳은 것이 풀리는 해라, 바꾸고 싶던 것이 있다면 그해가 문이 되오.")
    return dict(id="move", title="자리가 움직이는 해 — 이사·이직·관계의 거리", paragraphs=ps,
                source=f"근거 · 일지 {f.day_ji}" + (f" · 월지 {month['ji']}" if month else "") + f" · 세운 {f.year_num}~{f.year_num + 9}년 충(沖)을 셈" + (" · 역마" if yeokma else ""),
                question="나는 언제 이사·이직처럼 자리가 바뀌나?", rows=rows)


# 캐릭터마다 먼저 펴는 장
LENS_FIRST = {
 "pungun": "work", "baegun": "rhythm", "cheongam": "move", "sigye": "map", "eunbyeol": "people",
 "jeokhyeol": "love", "monghwa": "people", "seoyeok": "dir", "paeseon": "year", "myeonsang": "shadow",
 "wolha": "love", "hongmae": "love", "yeondam": "love", "hwagyeong": "love", "haengsu": "money",
 "hunjang": "work", "yakcho": "rhythm", "ilgwan": "when", "nopa": "dir", "dongja": "year",
}


def chapters(f, lens_id: str, concern: str) -> list:
    """차례 — 무료(self · 핵심) 다음에 잠기는 장."""
    x = Facts(f)
    core = CORE[concern](x)
    rest = {c["id"]: c for c in (ch_shadow(x), ch_when(x, concern), ch_map(x), ch_year(x),
                                 ch_love(x), ch_money(x), ch_work(x), ch_people(x), ch_rhythm(x), ch_dir(x), ch_move(x))
            if c["id"] != core["id"]}
    first = LENS_FIRST.get(lens_id)
    order = ["when"] + ([first] if first and first in rest and first != "when" else [])
    order += [k for k in ("map", "shadow", "love", "money", "work", "people", "year", "move", "rhythm", "dir") if k in rest and k not in order]
    return [ch_self(x), core] + [rest[k] for k in order], x


# ══════════════════════════════════════════════════════════
# 남는 물음 — 잠긴 장의 **앞머리만** 셈으로 엽니다
# ══════════════════════════════════════════════════════════
def hint(ch: dict, x: Facts, concern: str) -> str:
    f = x.f
    cid = ch["id"]
    if cid == "when":
        hits = ch.get("hits") or []
        if hits:
            rest = len(hits) - 1
            return (f"앞으로 열 해 안에 {WHEN_WHAT[concern]} 칸이 켜지는 해가 **{len(hits)}번** 있소. 첫 번째는 **{hits[0]['year']}년({hits[0]['age']}살)**이오."
                    + (f" 나머지 {rest}번과, 그중 가장 세게 켜지는 해는 아직 말하지 않았소." if rest else " 그해가 겉으로 켜지는지 속으로 켜지는지는 아직 말하지 않았소."))
        return f"앞으로 열 해 안에 {WHEN_WHAT[concern]} 칸이 해마다 켜지지 않는 까닭과, 대신 그 칸을 움직이는 10년이 언제인지는 아직 말하지 않았소."
    if cid == "map":
        nxt, now = x.next_strong(), x.now_decade()
        if nxt and now and nxt["i"] == now["i"]:
            return f"지금 지나는 10년이 그대에게 힘이 붙는 구간이오. 그 구간이 **{now['end']}년**에 닫히기 전에 무엇을 꺼내야 하는지는 아직이오."
        if nxt:
            return f"그대에게 힘이 붙는 10년은 지금부터 **{max(1, nxt['year'] - f.year_num)}년 뒤**에 시작하오. 그 10년에 무엇이 바뀌는지는 아직이오."
        return "그대 평생 지도에서 힘이 붙는 구간이 왜 드문지, 그 대신 무엇으로 기운을 들여야 하는지는 아직이오."
    if cid == "shadow":
        return f"일이 꼬일 때 그대가 하는 **첫 행동**이 일을 더 꼬이게 하오. 그 행동이 무엇인지, 무엇으로 바꾸면 되는지는 아직이오."
    if cid == "love":
        return f"그대가 끌리는 사람과 오래 남는 사람은 다르오. 오래 남는 쪽은 **{f.yongsin}** 기운을 가진 사람인데, 그게 어떤 사람인지는 아직이오."
    if cid == "money":
        return "그대 글자에는 **돈이 새는 구멍이 한 곳** 보이오. 그 구멍이 어디인지는 아직이오."
    if cid == "work":
        return f"그대에게 맞는 일은 **{GW[x.top]}**({x.grp[x.top]}자)이 정하오. 그 일의 모양과, 그대를 지치게 하는 자리가 어떤 자리인지는 아직이오."
    if cid == "people":
        return "그대를 지치게 하는 사람의 꼴이 글자에 한 가지 보이오. 그게 누구인지는 아직이오."
    if cid == "year":
        g = _g(ten_god(year_gz(f.year_num + 1)[0], f.day_gan))
        return f"내년 {f.year_num + 1}년은 그대에게 **{GW[g]}**이 들어오는 해요. 그것이 그대 일·돈·관계에 무엇을 뜻하는지는 아직이오."
    if cid == "rhythm":
        return f"그대에게 모자란 것은 **{f.weak_el}** 기운이오. 그것을 무엇으로 채우는지는 아직이오."
    if cid == "dir":
        return "그대가 갈 길의 모양과, 그 길에 힘이 붙는 나이는 아직이오."
    if cid == "move":
        rows = ch.get("rows") or []
        if rows:
            return f"앞으로 열 해 안에 그대 자리를 흔드는 해가 **{len(rows)}번** 있소. 그게 몇 년인지, 무엇을 흔드는지는 아직이오."
        return "그대 자리가 움직이는 때가 해마다 오지 않는 까닭과, 대신 무엇이 그대를 움직이게 하는지는 아직이오."
    if cid == "estate":
        return "그대가 집과 계약을 다루는 방식에서 조심할 한 줄은 아직이오."
    return ch["question"]


# ══════════════════════════════════════════════════════════
# 그리기
# ══════════════════════════════════════════════════════════
def _voice(html: str, lens_id: str, you: str) -> str:
    from . import lens as lens_mod, voice as voice_mod
    from .guard import enforce
    v = lens_mod.view(lens_id).get("voice") if lens_id else None
    return enforce(voice_mod.speak(voice_mod.address(html, you), v))


def render(ch: dict, lens_id: str, you: str, *, limit: int | None = None) -> str:
    ps = ch["paragraphs"][:limit] if limit else ch["paragraphs"]
    html = "".join(f"<p>{_bold(p)}</p>" for p in ps)
    if ch.get("items") and not limit:
        html += '<ul class="insight-list">' + "".join(f"<li>{_bold(i)}</li>" for i in ch["items"]) + "</ul>"
    return _voice(html, lens_id, you)


def plain(html: str) -> str:
    return re.sub(r"<[^>]+>", "", html)


def sid(*parts) -> str:
    return VERSION + ":" + hashlib.sha256("|".join(map(str, parts)).encode()).hexdigest()[:20]


def hook(f, lens_id: str, concern: str, you: str = "그대", misses: int = 0) -> list:
    """첫풀이 네 마디 — 그대라는 사람 · 고민의 핵심 · 켜지는 해 · 아직 안 꺼낸 이야기."""
    chs, x = chapters(f, lens_id, concern)
    me, core = chs[0], chs[1]
    when = next(c for c in chs if c["id"] == "when")
    segs = []
    d = DAY[f.day_gan]
    me_html = _voice("".join(f"<p>{_bold(p)}</p>" for p in (me["paragraphs"][0], me["paragraphs"][1], d["misread"])), lens_id, you)
    segs.append(dict(stage="portrait", label="한눈에 보는 나", html=me_html, source=escape(me["source"]), source_below=True,
                     question="이 모습, 그대 얘기 같소?", yes=_voice("<p>그렇다면 이제 그대가 물은 자리로 들어가겠소.</p>", lens_id, you),
                     no=_voice("<p>겉으로 보이는 그대와 속의 그대는 다를 수 있소. 다음 마디에서 속을 보겠소.</p>", lens_id, you),
                     statement_id=sid("portrait", f.day_gan, x.top, f.strength, lens_id)))
    mcore = masked(core)
    core_ps = mcore["paragraphs"][:4] if misses < 2 else mcore["paragraphs"][2:6] or mcore["paragraphs"][:4]
    segs.append(dict(stage="0", label=core["title"], html=_voice("".join(f"<p>{_bold(p)}</p>" for p in core_ps), lens_id, you),
                     source=escape(core["source"]), source_below=True,
                     question="이 대목이 꽂히오?", yes=_voice("<p>그 자리가 언제 움직이는지 세어 보겠소.</p>", lens_id, you),
                     no=_voice("<p>안 맞는 대목은 버리시오. 셈은 같아도 사는 모양은 사람마다 다르오.</p>", lens_id, you),
                     statement_id=sid("core", concern, core["source"], misses >= 2, lens_id)))
    hits = when.get("hits") or []
    if hits:
        h = hits[0]
        what, n, y0, a0 = WHEN_WHAT[concern], len(hits), h["year"], h["age"]
        lines = (f"앞으로 열 해 안에 그대 {what} 칸이 켜지는 해는 **{n}번**이오.",
                 f"첫 번째는 **{y0}년, {a0}살**이오.",
                 "나머지 해와, 그중 가장 세게 켜지는 해는 풀이에서 하나씩 짚겠소." if n > 1 else
                 "그해가 겉으로 켜지는지 속으로 켜지는지는 풀이에서 짚겠소.")
        when_html = "".join(f"<p>{_bold(t)}</p>" for t in lines)
    else:
        what = WHEN_WHAT[concern]
        when_html = f"<p>{_bold(f'앞으로 열 해 안에는 그대 {what} 칸이 해마다 켜지는 해가 없소. 이 칸은 10년 단위로 움직이는 칸이오.')}</p>"
    segs.append(dict(stage="2", label=f"{CONCERN_NAME[concern]} 칸이 켜지는 해", html=_voice(when_html, lens_id, you),
                     source=escape(when["source"]), source_below=True,
                     question="그 해, 짚이는 데가 있소?", yes=_voice("<p>그렇다면 남은 해도 볼 만하오.</p>", lens_id, you),
                     no=_voice("<p>켜진다는 건 일이 생긴다는 말이 아니라 힘이 실린다는 말이오. 지나 보면 보이오.</p>", lens_id, you),
                     statement_id=sid("when", concern, [h["year"] for h in hits], lens_id)))
    cliffs = [c for c in chs[2:] if c["id"] != "when"][:3]
    items = [hint(when, x, concern)] + [hint(c, x, concern) for c in cliffs]
    cliff_html = ("<p>여기까지가 첫 마디요. 아직 꺼내지 않은 이야기가 남았소.</p><ul class=\"insight-cliff\">"
                  + "".join(f"<li>{_bold(i)}</li>" for i in items) + "</ul>")
    segs.append(dict(stage="next", label="아직 꺼내지 않은 이야기", html=_voice(cliff_html, lens_id, you), source=None,
                     response_kind="continue", question="", yes="", no="",
                     statement_id=sid("cliff", concern, items, lens_id)))
    for s in segs:
        s["reader_html"] = s["html"]
    return segs


LOCK_LINE = "🔒 「{q}」 — 이 대목은 상세 풀이에서 열리오."


def masked(ch: dict) -> dict:
    """무료에서는 그 장의 **핵심 한 줄**을 가립니다 — 가렸다는 것과 무엇을 가렸는지는 보입니다."""
    k = ch.get("key")
    if k is None or k >= len(ch["paragraphs"]):
        return ch
    ps = list(ch["paragraphs"])
    ps[k] = LOCK_LINE.format(q=ch["key_q"])
    return {**ch, "paragraphs": ps}


def _lines(paragraphs, lens_id: str, you: str):
    out, bolds = [], []
    for p in paragraphs:
        h = _voice(f"<p>{_bold(p)}</p>", lens_id, you)
        bolds += re.findall(r"<b>(.*?)</b>", h)
        out.append(plain(h))
    return out, bolds


def _when_lines(when: dict, concern: str):
    hits = when.get("hits") or []
    what = WHEN_WHAT[concern]
    if not hits:
        return [f"앞으로 열 해 안에는 그대 {what} 칸이 해마다 켜지는 해가 없소. 이 칸은 10년 단위로 움직이는 칸이오."]
    n, y0, a0 = len(hits), hits[0]["year"], hits[0]["age"]
    return [f"앞으로 열 해 안에 그대 {what} 칸이 켜지는 해는 **{n}번**이오.",
            f"첫 번째는 **{y0}년, {a0}살**이오.",
            "나머지 해와, 그중 가장 세게 켜지는 해는 상세 풀이에서 하나씩 짚겠소." if n > 1 else
            "그해가 겉으로 켜지는지 속으로 켜지는지는 상세 풀이에서 짚겠소."]


def first_portrait(f, lens_id: str, concern: str, you: str = "그대") -> dict:
    """첫 화면(LongPortrait) — 그대라는 사람 · 고민의 핵심(한 줄 가림) · 켜지는 해 · 남는 물음 · 값을 치르면 열리는 것."""
    from . import lens as lens_mod
    chs, x = chapters(f, lens_id, concern)
    me, core = chs[0], masked(chs[1])
    when = next(c for c in chs if c["id"] == "when")
    locked = chs[2:]
    out = []
    p, b = _lines(me["paragraphs"], lens_id, you)
    out.append(dict(section="한눈에 보는 나", title=DAY[f.day_gan]["tag"], paragraphs=p, highlight=b[0] if b else ""))
    p, b = _lines(core["paragraphs"], lens_id, you)
    out.append(dict(section=CONCERN_NAME[concern], title=core["title"], paragraphs=p,
                    highlight=b[0] if b else "", question=core.get("key_q") or core["question"]))
    p, b = _lines(_when_lines(when, concern), lens_id, you)
    out.append(dict(section="켜지는 해", title=f"{CONCERN_NAME[concern]} 칸이 켜지는 해", paragraphs=p,
                    highlight=b[0] if b else "", question=when["question"]))
    name = lens_mod.public(lens_id)["name"]
    result = plain(_voice(_bold(f"{name}의 상세 풀이는 {len(chs) - 1}장이오. 위에서 가려 둔 한 줄과 아래 물음에, 그대의 글자로 답하오. 잠긴 물음마다 앞머리는 이미 셈해 두었소."), lens_id, you))
    offer = dict(result=result, questions=[dict(question=core.get("key_q") or core["question"], answer=plain(_voice(_bold("위에서 가려 둔 그 한 줄이오."), lens_id, you)))]
                 + [dict(question=c["question"], answer=plain(_voice(_bold(hint(c, x, concern)), lens_id, you))) for c in locked][:7])
    return dict(state="ready", progress=1, chapters=out, question=core.get("key_q") or core["question"],
                chars=sum(len(t) for c in out for t in c["paragraphs"]), offer=offer, engine=VERSION)


def paid_portrait(f, lens_id: str, concern: str, you: str = "그대") -> dict:
    chs, _ = chapters(f, lens_id, concern)
    out = []
    for c in chs:
        p, b = _lines(c["paragraphs"] + list(c.get("items") or []), lens_id, you)
        out.append(dict(title=c["question"], paragraphs=p + ["명식 근거 · " + c["source"]], highlight=b[0] if b else ""))
    return dict(state="ready", progress=1, chapters=out, question="", promised=[dict(question=c["title"]) for c in out],
                chars=sum(len(t) for c in out for t in c["paragraphs"]), engine=VERSION)


def report(f, chart_id: str, lens_id: str, tier: str, concern: str, you: str = "그대") -> dict:
    """리포트 — 무료는 그대라는 사람 · 고민의 핵심, 나머지는 잠그고 **실제 첫 문장**과 남는 물음을 냅니다."""
    from . import lens as lens_mod
    from .report import report_id
    from .rule_chapters import chart as chart_table
    chs, x = chapters(f, lens_id, concern)
    price = lens_mod.public(lens_id).get("price") or 0
    open_all = tier != "free" or not price
    cuts = [dict(id="chart", title="계산한 사주", reader_title="계산한 사주", html=chart_table(f), reader_html=chart_table(f),
                 source=" · ".join(p["gz"] for p in x.pills), fold=False, statement_id=sid("chart", chart_id))]
    locked = []
    for i, ch in enumerate(chs):
        html = render(ch, lens_id, you)
        if not open_all and i == 1:
            html = render(masked(ch), lens_id, you)
        if open_all or i < 2:
            cuts.append(dict(id=ch["id"], title=ch["title"], reader_title=ch["title"], html=html, reader_html=html,
                             source=escape(ch["source"]), fold=False, statement_id=sid(ch["id"], html)))
            continue
        first = plain(render(ch, lens_id, you, limit=1))
        first = first if len(first) <= 120 else first[:118].rsplit(" ", 1)[0] + " …"
        locked.append(dict(id=ch["id"], title=ch["title"], reader_title=ch["title"], reader_question=ch["question"],
                           source=escape(ch["source"]), teaser=first, reader_teaser=first,
                           reader_deliverable=plain(_voice(_bold(hint(ch, x, concern)), lens_id, you)),
                           chars=len(plain(html)), included_in_subscription=True,
                           need_tier="one"))
    return dict(report_id=report_id(chart_id, lens_id, tier, concern), chart_id=chart_id, lens=lens_mod.public(lens_id),
                tier=tier, concern=concern, cuts=cuts, locked=locked, sells=bool(price), extra_error=None,
                engine=VERSION, inline_after=None if open_all else chs[1]["id"])
