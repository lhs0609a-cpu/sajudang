# -*- coding: utf-8 -*-
"""
키워드 발굴 — 읽을거리가 겨눌 낱말을 **검색창에서** 캡니다.

    python tools/keyword_mine.py mine            # 씨앗을 자동완성에 물어 raw.jsonl 에 쌓음 (이어 하기 됨)
    python tools/keyword_mine.py mine --depth 2  # 캔 낱말을 다시 씨앗으로
    python tools/keyword_mine.py build           # raw.jsonl → keywords.tsv · README 숫자
    python tools/keyword_mine.py seeds           # 씨앗만 세어 봄 (요청 없음)

왜 이렇게 캐는가
    work/dream-keywords 의 첫 1만 줄은 명사 1,084 × 틀 10 이었습니다. 그건
    **우리가 지은 낱말**이지 사람이 치는 낱말이 아니고, 한 명사에 틀만 바꾼
    열 줄은 글로 옮기면 유사문서입니다 (docs/44 §2 규칙 5 — 한 장은 한 물음).
    여기서는 ① 네이버·구글 자동완성이 **실제로 내놓은 말**만 담고
    ② 「뱀 꿈 / 뱀 꿈해몽 / 뱀 꿈 뜻」 처럼 같은 물음은 **한 묶음**으로 접습니다.
    세는 단위는 줄이 아니라 묶음(=글 한 편)입니다.

지키는 것
    · 바깥에 보내는 것은 씨앗 낱말뿐입니다. 손님 자료·계정 정보는 안 실립니다.
    · 자동완성에 없으면 **안 담습니다.** 지어서 채우지 않습니다.
    · 가드에 걸릴 낱말(복권 번호·병·이별 단정)은 버리지 않고 guard 칸에 표시합니다 —
      쓸지 말지는 docs/11 을 보고 사람이 정합니다.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import threading
import time
import urllib.parse
import urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "work" / "keywords"
RAW = OUT / "raw.jsonl"
TSV = OUT / "keywords.tsv"
NOUNS = ROOT / "work" / "dream-keywords" / "nouns.txt"
UA = "Mozilla/5.0 (keyword-research)"
PLAN_N = 10000

# ───────────────────────── 씨앗 ─────────────────────────

GAN = "갑을병정무기경신임계"
JI = "자축인묘진사오미신유술해"
GANJI = [GAN[i % 10] + JI[i % 12] for i in range(60)]
TTI = ["쥐", "소", "호랑이", "토끼", "용", "뱀", "말", "양", "원숭이", "닭", "개", "돼지"]

DREAM_HEADS_EXTRA = """돌아가신 아버지|돌아가신 어머니|돌아가신 엄마|돌아가신 아빠|돌아가신 할머니|돌아가신 할아버지|
돌아가신 분|죽은 사람|전 남자친구|전 여자친구|전남친|전여친|전남편|전부인|헤어진 연인|짝사랑|좋아하는 사람|
모르는 사람|모르는 남자|모르는 여자|연예인|직장 상사|직장 동료|옛 친구|첫사랑|아기|갓난아기|쌍둥이|
이빨|앞니|어금니|똥|대변|소변|오줌|화장실|변기|귀신|저승사자|좀비|도둑|강도|살인|칼|총|전쟁|
로또|복권|돈|지폐|동전|금|금반지|보석|다이아몬드|집|새집|아파트|이사|불|화재|물|홍수|바다|강|비|눈|
머리카락|흰머리|대머리|피|시체|장례식|결혼식|임신|출산|유산|시험|합격|면접|회사|퇴사|지각|
비행기|자동차|교통사고|엘리베이터|계단|다리|터널|산|절벽|지진|태풍|번개|무지개|해|달|별"""

DREAM_ACTS = """죽는 꿈|죽이는 꿈|쫓기는 꿈|도망치는 꿈|떨어지는 꿈|하늘을 나는 꿈|우는 꿈|웃는 꿈|싸우는 꿈|맞는 꿈|
때리는 꿈|물리는 꿈|찔리는 꿈|피 흘리는 꿈|이빨 빠지는 꿈|이가 부러지는 꿈|머리 자르는 꿈|머리 빠지는 꿈|
머리 감는 꿈|목욕하는 꿈|씻는 꿈|옷 벗는 꿈|알몸 꿈|옷 사는 꿈|신발 잃어버리는 꿈|신발 사는 꿈|지갑 잃어버리는 꿈|
돈 줍는 꿈|돈 받는 꿈|돈 주는 꿈|돈 잃어버리는 꿈|돈 빌려주는 꿈|도둑 맞는 꿈|도둑질하는 꿈|복권 당첨되는 꿈|
집에 불나는 꿈|불 끄는 꿈|물에 빠지는 꿈|수영하는 꿈|집이 무너지는 꿈|이사하는 꿈|집 사는 꿈|집 짓는 꿈|청소하는 꿈|
결혼하는 꿈|이혼하는 꿈|헤어지는 꿈|바람피는 꿈|고백받는 꿈|키스하는 꿈|안기는 꿈|손잡는 꿈|임신하는 꿈|
아기 낳는 꿈|아기 안는 꿈|유산하는 꿈|시험 보는 꿈|시험 떨어지는 꿈|합격하는 꿈|지각하는 꿈|길 잃는 꿈|
운전하는 꿈|차 사고 나는 꿈|비행기 타는 꿈|비행기 추락하는 꿈|기차 타는 꿈|버스 놓치는 꿈|배 타는 꿈|
산에 오르는 꿈|절벽에서 떨어지는 꿈|밥 먹는 꿈|고기 먹는 꿈|술 마시는 꿈|요리하는 꿈|토하는 꿈|똥 싸는 꿈|
똥 밟는 꿈|오줌 싸는 꿈|아픈 꿈|수술하는 꿈|병원 가는 꿈|장례식 가는 꿈|절하는 꿈|제사 지내는 꿈|귀신 보는 꿈|
가위 눌리는 꿈|전쟁 나는 꿈|총 맞는 꿈|칼에 찔리는 꿈|감옥 가는 꿈|경찰에 잡히는 꿈|숨는 꿈|갇히는 꿈|
노래하는 꿈|춤추는 꿈|여행 가는 꿈|낚시하는 꿈|물고기 잡는 꿈|꽃 받는 꿈|선물 받는 꿈|편지 받는 꿈|전화 오는 꿈|
이름 부르는 꿈|화내는 꿈|혼나는 꿈|사과하는 꿈|용서하는 꿈|취직하는 꿈|퇴사하는 꿈|해고당하는 꿈|승진하는 꿈|
상 받는 꿈|대통령 만나는 꿈|연예인 만나는 꿈|조상 꿈|반복되는 꿈|같은 꿈 계속|예지몽|자각몽|악몽|흉몽|길몽|
꿈 안꾸는|꿈 많이 꾸는 이유|꿈 기억|꿈 색깔|꿈 일기|꿈해몽|꿈해몽 풀이|무료 꿈해몽|꿈 풀이|태몽|태몽 종류|
아들 태몽|딸 태몽|태몽 성별|태몽 대신|과일 태몽|동물 태몽|꽃 태몽|보석 태몽|태몽 없는|쌍둥이 태몽"""

SINSAL = """도화살 역마살 화개살 백호살 백호대살 괴강살 양인살 원진살 귀문관살 홍염살 현침살 천라지망 고란살 과숙살
고신살 상문살 조객살 겁살 재살 천살 지살 년살 월살 망신살 장성살 반안살 육해살 급각살 탕화살 낙정관살 효신살
평두살 음양차착살 격각살 단교관살 수옥살 혈인살 비인살 곡각살 천을귀인 문창귀인 천덕귀인 월덕귀인 태극귀인
복성귀인 천주귀인 학당귀인 문곡귀인 천복귀인 천관귀인 금여록 암록 건록 천의성 천문성 공망 삼재 아홉수 삼살방
대장군방 들삼재 눌삼재 날삼재 복삼재 십이신살 신살 귀인 살풀이""".split()

UNSEONG = "장생 목욕 관대 건록 제왕 쇠 병 사 묘 절 태 양".split()

HAPCHUNG = """천간합 갑기합 을경합 병신합 정임합 무계합 천간충 갑경충 을신충 병임충 정계충 지지합 육합 자축합 인해합
묘술합 진유합 사신합 오미합 삼합 인오술 사유축 신자진 해묘미 방합 인묘진 사오미 신유술 해자축 반합 암합
지지충 자오충 축미충 인신충 묘유충 진술충 사해충 삼형살 인사신 축술미 자묘형 자형살 진진형 오오형 유유형 해해형
육파 육해 원진 자미원진 축오원진 인유원진 묘신원진 진해원진 사술원진 귀문 합충형파해 일지충 월지충 충 사주
합 사주 형살 쟁합 투합 합화 명암합 천극지충 천합지합""".split("\n")
HAPCHUNG = [w for line in HAPCHUNG for w in re.split(r"\s+(?!사주)", line) if w]

GYEOK = """정관격 편관격 칠살격 정재격 편재격 식신격 상관격 정인격 편인격 건록격 양인격 월겁격 종격 종재격 종살격
종아격 종왕격 종강격 화격 가종격 식신생재 상관생재 재생관 관인상생 살인상생 식신제살 상관견관 군겁쟁재 재다신약
관살혼잡 인다신약 식상과다 비겁과다 무재사주 무관사주 무인성 무식상 무비겁 재성혼잡 관다신약 상관패인 식신대살
탐재괴인 재극인 제살태과 신왕재왕 신강사주 신약사주 중화사주 극신강 극신약 조후 한습 조열 금수쌍청 목화통명
수화기제 토다매금 금다수탁 수다목부 목다화식 화다토조 격국 격국 용신 내격 외격 특수격""".split("\n")
GYEOK = [w for line in GYEOK for w in re.split(r"\s+(?!용신)", line) if w]

BASICS = """사주|사주팔자|사주 보는법|사주풀이|사주 해석|사주 용어|사주 공부|사주 명리학|명리학|명리학 공부|만세력|
만세력 보는법|사주 원국|사주 오행|사주 음양|사주 천간|사주 지지|천간 지지|지장간|통근|투출|사주 뿌리|
십신|십성|육친|사주 육친|십이운성|십이신살|사주 신살|용신|희신|기신|용신 찾는법|용신 뜻|조후용신|억부용신|
통관용신|용신 색깔|용신 직업|용신 방향|용신 운|기신 운|대운|대운 보는법|대운수|대운 바뀌는 시기|대운 뜻|
대운 들어올때|대운 징조|교운기|세운|세운 보는법|월운|일운|일진|일진 보는법|년주|월주|일주|시주|일간|월지|일지|
사주 시간|태어난 시간 모를때 사주|사주 시간 모를때|야자시|조자시|자시 사주|진태양시|서머타임 사주|
절기 사주|입춘 사주|24절기|절입시간|음력 사주|양력 사주|윤달 사주|쌍둥이 사주|같은 사주|사주 틀리는 이유|
사주 믿어도 되나|사주 안맞는 이유|사주 과학|사주 통계|사주 유파|사주 좋은 사주|나쁜 사주|귀한 사주|드문 사주|
사주 팔자 고치는|팔자|팔자 뜻|사주 간명|사주 상담|사주 질문|사주 볼때|사주 처음|사주 나이|사주 몇살부터|
60갑자|육십갑자|간지|천간|지지|갑자|일주론|일주 뜻|일주 찾는법|일주 계산|일주별 성격|일주 동물|일주 궁합|
월주 뜻|시주 뜻|년주 뜻|근묘화실|궁위|사주 궁|배우자궁|자식궁|부모궁|사주 계절|사주 겨울생|사주 여름생|
사주 봄생|사주 가을생|사주 물상|사주 그림|사주 형충회합|사주 강약|신강 신약|신강 신약 구분|득령|득지|득세"""

CONCERNS = """사주 재물운|재물운|금전운|횡재수|사주 돈|사주 부자|부자 사주|사주 재물복|재복|사주 재테크|사주 투자|
사주 주식|사주 사업|사업운|사업 사주|창업 사주|장사 사주|사주 직업|직업운|직업 사주|사주 적성|사주 진로|
사주 전공|사주 학업|학업운|시험운|합격운|공무원 사주|전문직 사주|의사 사주|교사 사주|예체능 사주|연예인 사주|
프리랜서 사주|직장운|이직운|이직 사주|퇴사 사주|승진운|취업운|취업 사주|사주 백수|사주 일복|관운|명예운|
연애운|사주 연애|애정운|결혼운|사주 결혼|사주 결혼 시기|결혼 늦게 하는 사주|결혼 못하는 사주|결혼 두번 사주|
사주 배우자|배우자 사주|배우자복|배우자운|남편복|처복|남편 사주|아내 사주|사주 이상형|사주 인연|인연 사주|
사주 이혼|이혼수|재혼 사주|사주 재회|재회운|사주 짝사랑|사주 바람|사주 외도|사주 고독|독신 사주|
자식운|자식복|자식 사주|사주 임신|사주 출산|부모복|부모 사주|형제복|인복|사주 인복|귀인운|사주 귀인|
사주 인간관계|사주 친구|사주 구설수|구설수|관재수|사주 소송|사주 사기|사주 배신|사주 동업|
이사운|이사 사주|문서운|매매운|부동산 사주|사주 부동산|사주 집|사주 내집마련|사주 방향|사주 풍수|
건강운|사주 건강|사주 수술|사주 우울|사주 스트레스|사주 다이어트|사주 수면|
사주 성격|사주 외모|사주 인기|사주 매력|사주 말년|말년운|초년운|중년운|사주 초년|사주 중년|사주 노후|
해외운|사주 해외|유학 사주|이민 사주|사주 역마|사주 여행|사주 이름|사주 개명|사주 색깔|사주 숫자|
사주 음식|사주 운동|사주 취미|사주 반려동물|사주 mbti|사주 혈액형|사주 별자리"""

UNSE = """오늘의 운세|오늘 운세|내일 운세|이번주 운세|주간 운세|이번달 운세|월간 운세|월별 운세|올해 운세|내년 운세|
신년운세|2027년 운세|2027 신년운세|2027년 삼재|2027년 띠별 운세|2026년 운세|2028년 운세|정미년|정미년 운세|
병오년|병오년 운세|무신년|붉은 말띠|붉은 양띠|토정비결|2027 토정비결|토정비결 보는법|띠별 운세|띠별 궁합|
띠별 성격|띠 계산|띠 순서|띠 나이|띠 동물|십이지신|십이지|띠 궁합|삼재|삼재띠|삼재 뜻|삼재 풀이|아홉수|
아홉수 뜻|운세 보는법|운세 뜻|대박 운세|로또 운세|재물 운세|연애 운세|금전 운세|직장 운세|건강 운세|
생일 운세|생년월일 운세|나이별 운세|1월 운세|2월 운세|3월 운세|4월 운세|5월 운세|6월 운세|7월 운세|
8월 운세|9월 운세|10월 운세|11월 운세|12월 운세|입춘 운세|설날 운세|동지 운세|정월대보름 운세"""

TAEGIL = """택일|택일 뜻|이사 택일|결혼 택일|개업 택일|출산 택일|제왕절개 택일|계약 택일|차량 구입 택일|수술 택일|
손없는날|2027 손없는날|손없는날 뜻|이사날짜|이사 방향|이사 좋은날|결혼 좋은날|개업 좋은날|길일|흉일|
황도일|천덕일|월덕일|생기복덕|이사 삼살방|대장군 방위|이사 손없는날|입주 날짜|혼인 날짜|결혼식 날짜 사주|
사주 날짜|좋은 날 잡는법|고사 날짜|이장 날짜|윤달 이사|윤달 결혼|윤달 뜻|백중|동지|입춘|입춘대길|
24절기 날짜|절기 뜻|소한|대한|우수|경칩|춘분|청명|곡우|입하|소만|망종|하지|소서|대서|입추|처서|백로|
추분|한로|상강|입동|소설 절기|대설|동지 팥죽"""

NEIGHBOR = """궁합|사주 궁합|궁합 보는법|속궁합|겉궁합|결혼 궁합|연애 궁합|이름 궁합|일주 궁합|띠 궁합|오행 궁합|
생년월일 궁합|궁합 안좋은|궁합 좋은|원진 궁합|상극 궁합|부부 궁합|친구 궁합|직장 궁합|부모 자식 궁합|
동업 궁합|궁합 점수|궁합 나쁜데 결혼|작명|작명 사주|개명|개명 사주|이름 풀이|성명학|이름 사주|아기 이름 사주|
상호 작명|관상|관상 보는법|손금|손금 보는법|타로|타로 사주|별자리 운세|별자리 궁합|자미두수|자미두수 보는법|
풍수|풍수지리|풍수 인테리어|현관 풍수|침대 방향|부적|부적 효과|신점|사주 신점 차이|주역|주역점|육효|
기문둔갑|수비학|점성술|점성술 사주|서양 점성술|사주 타로 차이|사주 관상|사주카페|사주 보는곳|사주 가격|
철학관|역술인|사주 어플|무료 사주|무료 운세|무료 궁합|무료 토정비결"""

# ── 2026-12-09 넓힘: 이 앱에 도움 될 고민·점·꿈 씨앗 (사주 낱말이 없어도 담는 갈래 = life) ──
LIFE = {
    "삶/학업": """시험운|시험 잘 보는 법|시험 전날|시험 불안|시험 망쳤을때|수능 운세|수능 전날|수능 기도|수능 선물|합격 기원|
합격 부적|공부운|공부 집중|공부 안될때|공부 의욕|공부 슬럼프|공부 잘하는 사주|재수 고민|편입 고민|자퇴 고민|대학 합격운|
수시 합격운|면접 잘 보는 법|면접운|공무원 시험운|공시생 고민|임용 시험운|자격증 시험운|유학 고민|진로 고민|진로 찾기|
적성 찾기|적성 검사|전공 선택|문과 이과 선택|학과 선택|대학원 고민|학업 스트레스|성적 고민|학업운""",
    "삶/일": """이직 고민|이직 시기|이직 타이밍|퇴사 고민|퇴사 시기|퇴사 타이밍|취업 고민|취업 안될때|취준 고민|직장 스트레스|
직장 상사 스트레스|회사 가기 싫을때|번아웃|승진운|승진 누락|연봉 협상|창업 고민|사업 시작 시기|동업 고민|프리랜서 고민|
직업 고민|천직 찾기|회사 인간관계|직장 내 따돌림|부업 고민|일복|일이 안 풀릴때""",
    "삶/연애": """연애 고민|짝사랑 고민|짝사랑 끝내는 법|썸 고민|고백 타이밍|고백 성공|연애 시작 시기|언제 연애|소개팅 운|권태기|
권태기 극복|이별 고민|이별 극복|이별 후|전 애인 연락|바람 의심|결혼 고민|결혼 시기|결혼 상대|결혼 안하는 이유|결혼 적령기|
부부 싸움|배우자 고민|연애 안될때|모태솔로|인연 만나는 시기|운명의 상대|첫눈에 반하는|연애 성향|연애 스타일""",
    "삶/사람": """인간관계 고민|인간관계 스트레스|친구 고민|친구 손절|손절 타이밍|시댁 스트레스|고부 갈등|시어머니 갈등|장모 사위 갈등|
부모님 갈등|형제 갈등|가족 갈등|자녀 고민|사춘기 자녀|육아 스트레스|아이 성격|아이 진로|뒷담화|배신감|질투|외로움|대인관계 고민|
사람 보는 눈|나랑 맞는 사람|귀인 만나는 법""",
    "삶/돈": """돈 모으는 법|돈이 안 모일때|재테크 고민|빚 고민|빚 갚는 법|월급 관리|금전운 높이는 법|재물운 높이는 법|부자 되는 법|
부자 습관|돈복|돈 들어오는 징조|돈이 새는 이유|지갑 색깔|재물운 좋은 날|내집마련 시기|전세 고민|청약운|집 살 때|부동산 고민|
횡재수|대박 징조|금전운""",
    "삶/로또": """로또 운세|로또 사는 날|로또 명당|로또 당첨 징조|로또 당첨 운|로또 당첨자 사주|복권 운|복권 사는 날|연금복권 운|
로또 잘 맞는 날|로또 당첨 기운|재물 횡재""",
    "삶/마음": """불안할때|마음이 힘들때|무기력할때|자존감|번아웃 극복|스트레스 해소|잠이 안 올때|악몽 자주 꾸는 이유|가위 눌림 이유|
마음 다스리기|새해 다짐|운 좋아지는 법|운 트이는 법|운 나쁠때|되는 일이 없을때|힘든 시기 버티기|인생 전환점|인생 고민|삶의 방향|
나를 아는 법|내 성격 알기|성격 장단점|나랑 맞는 직업|개운법|운을 바꾸는 법|운이 좋은 사람 특징""",
    "삶/집": """이사 시기|이사 고민|이사 가면 좋은 방향|이사 후 운|좋은 집 고르는 법|원룸 풍수|침실 풍수|거실 풍수|책상 방향|
공부방 풍수|현관 거울|돈 들어오는 집|집 터 기운|새집 입주 전""",
    "삶/가족": """결혼 날짜 잡기|상견례 날짜|아기 이름 짓기|아기 태어난 시간|출산 시기|태교|아기 사주|아이 사주|자녀운|
쌍둥이 사주|띠 맞춰 출산|아이 적성 사주""",
}
TAROT_MAJOR = "바보 마법사 여사제 여황제 황제 교황 연인 전차 힘 은둔자 운명의수레바퀴 정의 매달린사람 죽음 절제 악마 탑 별 달 태양 심판 세계".split()
TAROT_SUIT = ["완드", "컵", "소드", "펜타클"]
TAROT_RANK = "에이스 2 3 4 5 6 7 8 9 10 페이지 나이트 퀸 킹".split()
TAROT_GEN = """타로 카드 뜻|타로 스프레드|타로 연애운|타로 재회운|타로 오늘의 운세|타로 정방향 역방향|타로 예스 노|원카드 타로|
쓰리카드 타로|켈틱 크로스|타로 메이저 아르카나|타로 마이너 아르카나|타로 보는법|타로 질문|타로 속마음|타로 시기"""
BLOOD = ["A형", "B형", "O형", "AB형"]
MBTI = "INTJ INTP ENTJ ENTP INFJ INFP ENFJ ENFP ISTJ ISFJ ESTJ ESFJ ISTP ISFP ESTP ESFP".split()
PALM = "생명선 감정선 두뇌선 운명선 결혼선 재물선 태양선 손금 막쥔손금".split()
FACE = "이마 관상|코 관상|입술 관상|눈썹 관상|귀 관상|눈 관상|턱 관상|얼굴 점 위치|복점|관상 좋은 얼굴".split("|")
DREAM_MORE = ["남동생","여동생","조카","담임선생님","교수님","사장님","직장상사","전남친","전여친","남사친","여사친","짝사랑","아이돌","신부님","목사님","스마트폰","노트북","키보드","이어폰","카톡","택배","편의점","택시","주유소","에스컬레이터","아파트","빌라","원룸","지하주차장","공중화장실","성적표","수능","훈련소","월급","신용카드","현금","수표","금괴","명품가방","손목시계","팔찌","안경","렌즈","화장품","립스틱","향수","이빨","구토","응급실","구급차","장례식","결혼식","돌잔치","케이크","꽃다발","반려견","놀이공원","롤러코스터","수영장","눈사람","별똥별","일식","월식","보름달","초승달","태양","산불","정전","단수","엘리베이터고장","비행기추락","배침몰","전쟁","좀비","산신령","부처님","예수님","성모마리아","조상님","돌아가신분","신생아","초음파","임신테스트기","젖병","기저귀","유모차","돌잡이","로또","잭팟","금두꺼비","황금돼지","돈다발","금반지","금목걸이","보석함","비취","옥","은반지"]
DREAM_ACTS_MORE = """시험 망치는 꿈|늦잠 자는 꿈|발표하는 꿈|고백하는 꿈|전화가 안 되는 꿈|문이 안 잠기는 꿈|엘리베이터 추락 꿈|
화장실 못 찾는 꿈|옷 안 입고 나가는 꿈|이가 흔들리는 꿈|임신 테스트기 꿈|결혼식에 늦는 꿈|물속에서 숨쉬는 꿈|뱀이 몸을 감는 꿈|
시체 보는 꿈|피 토하는 꿈|똥 만지는 꿈|돈 세는 꿈|금 줍는 꿈|로또 당첨되는 꿈|복권 사는 꿈|로또 번호 꿈|돼지 안는 꿈|
조상이 돈 주는 꿈|길 잃고 헤매는 꿈|높은 곳에서 떨어지는 꿈|날아다니는 꿈|누군가 쫓아오는 꿈|시험장 못 찾는 꿈|
군대 다시 가는 꿈|학교 다시 다니는 꿈|전 애인 결혼하는 꿈|연예인과 연애하는 꿈|아기 낳는 꿈|이 빠지고 피나는 꿈|
집에 물 차는 꿈|차 브레이크 안 되는 꿈|비행기 놓치는 꿈|가방 잃어버리는 꿈|휴대폰 잃어버리는 꿈"""

ZODIAC = "양자리 황소자리 쌍둥이자리 게자리 사자자리 처녀자리 천칭자리 전갈자리 사수자리 염소자리 물병자리 물고기자리".split()


def _split(block: str) -> list:
    return [w.strip() for w in block.replace("\n", "").split("|") if w.strip()]


def seeds() -> list:
    """[(갈래, 큰갈래, 씨앗)] — 큰갈래는 dream | saju."""
    out = []

    def add(group, cat, words):
        for w in words:
            out.append((group, cat, w))

    nouns = [w.strip() for w in NOUNS.read_text(encoding="utf-8").splitlines() if w.strip()]
    heads = list(dict.fromkeys(nouns + _split(DREAM_HEADS_EXTRA)))
    add("꿈/무엇", "dream", ["%s 꿈" % n for n in heads])
    add("꿈/무엇", "dream", ["%s 꿈해몽" % n for n in heads])
    add("꿈/행동", "dream", _split(DREAM_ACTS))

    add("사주/기초", "saju", _split(BASICS))
    add("사주/일주", "saju", ["%s일주" % g for g in GANJI])
    add("사주/일주", "saju", ["%s일주 궁합" % g for g in GANJI])
    gan10 = ["갑목", "을목", "병화", "정화", "무토", "기토", "경금", "신금", "임수", "계수"]
    ji12 = ["자수", "축토", "인목", "묘목", "진토", "사화", "오화", "미토", "신금", "유금", "술토", "해수"]
    for g in gan10:
        add("사주/일간", "saju", [g, "%s 일간" % g, "%s 여자" % g, "%s 남자" % g, "%s 궁합" % g])
    add("사주/지지", "saju", ["%s 사주" % j for j in ji12] + ["%s 일지" % j for j in ji12])
    ten = "비견 겁재 식신 상관 편재 정재 편관 정관 편인 정인 비겁 식상 재성 관성 인성".split()
    for t in ten:
        add("사주/십신", "saju", ["%s 사주" % t, "%s 많은 사주" % t, "%s 없는 사주" % t, "%s 대운" % t,
                                "%s 여자" % t, "%s 남자" % t, "%s 직업" % t])
    for e in "목화토금수":
        add("사주/오행", "saju", ["%s 많은 사주" % e, "%s 없는 사주" % e, "%s 부족 사주" % e,
                                "%s기운" % e, "사주 %s" % e, "%s 용신" % e, "%s 기신" % e])
    add("사주/신살", "saju", SINSAL)
    add("사주/신살", "saju", ["%s 사주" % s for s in SINSAL[:40]])
    add("사주/십이운성", "saju", ["십이운성 %s" % u for u in UNSEONG] + ["%s지 사주" % u for u in UNSEONG])
    add("사주/합충", "saju", HAPCHUNG)
    add("사주/격국", "saju", GYEOK)
    add("사주/고민", "saju", _split(CONCERNS))

    add("운세/때", "saju", _split(UNSE))
    for t in TTI:
        add("운세/띠", "saju", ["%s띠" % t, "%s띠 운세" % t, "%s띠 궁합" % t, "%s띠 성격" % t,
                              "%s띠 삼재" % t, "%s띠 2027년 운세" % t, "%s띠 오늘의 운세" % t,
                              "%s띠 여자" % t, "%s띠 남자" % t, "%s띠 나이" % t])
    for i, a in enumerate(TTI):
        for b in TTI[i:]:
            add("운세/띠궁합", "saju", ["%s띠 %s띠 궁합" % (a, b)])
    for y in range(1950, 2013):
        add("운세/생년", "saju", ["%02d년생 운세" % (y % 100), "%d년생 띠" % y, "%02d년생 사주" % (y % 100)])
    add("운세/택일", "saju", _split(TAEGIL))
    add("이웃/궁합·작명·점", "saju", _split(NEIGHBOR))
    add("이웃/별자리", "saju", ["%s 운세" % z for z in ZODIAC] + ["%s 궁합" % z for z in ZODIAC] + ZODIAC)
    # ── 2026-12-09 넓힘 ──
    for g, block in LIFE.items():
        add(g, "life", _split(block))
    add("꿈/무엇", "dream", ["%s 꿈" % n for n in DREAM_MORE] + ["%s 꿈해몽" % n for n in DREAM_MORE])
    add("꿈/행동", "dream", _split(DREAM_ACTS_MORE))
    add("점/타로", "life", ["타로 %s 카드" % c.replace("수레바퀴", " 수레바퀴").replace("매달린사람", "매달린 사람") for c in TAROT_MAJOR])
    add("점/타로", "life", ["%s %s 타로" % (s, r) for s in TAROT_SUIT for r in TAROT_RANK] + _split(TAROT_GEN))
    add("점/별자리", "life", ["%s %s" % (z, k) for z in ZODIAC for k in ("성격", "남자", "여자", "연애", "특징", "날짜")])
    add("점/혈액형", "life", ["%s %s" % (b, k) for b in BLOOD for k in ("성격", "남자", "여자", "궁합", "연애", "특징")])
    add("점/MBTI", "life", ["%s %s" % (m, k) for m in MBTI for k in ("궁합", "연애", "특징")] + ["mbti 사주", "mbti 궁합"])
    add("점/손금·관상", "life", ["%s 뜻" % p for p in PALM] + ["%s 보는법" % p for p in PALM[:6]] + FACE)

    seen, uniq = set(), []
    for g, c, w in out:
        if w not in seen:
            seen.add(w)
            uniq.append((g, c, w))
    return uniq


# ───────────────────────── 물어보기 ─────────────────────────

def _get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "ko"})
    with urllib.request.urlopen(req, timeout=12) as r:
        return r.read()


def ask_naver(q: str) -> list:
    url = ("https://ac.search.naver.com/nx/ac?st=100&r_format=json&r_enc=UTF-8&q_enc=UTF-8&frm=nv&q="
           + urllib.parse.quote(q))
    data = json.loads(_get(url).decode("utf-8"))
    items = data.get("items") or [[]]
    return [it[0] for it in items[0] if it]


def ask_google(q: str) -> list:
    url = ("https://suggestqueries.google.com/complete/search?client=chrome&hl=ko&gl=kr&ie=utf-8&oe=utf-8&q="
           + urllib.parse.quote(q))
    data = json.loads(_get(url).decode("utf-8"))
    return [s for s in data[1] if isinstance(s, str)]


SOURCES = {"naver": ask_naver, "google": ask_google}


def load_raw() -> list:
    if not RAW.exists():
        return []
    rows = []
    for line in RAW.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


def mine(todo: list, depth: int, pause: float) -> None:
    """todo = [(갈래, 큰갈래, 씨앗, 뿌리씨앗)]. 이미 물은 것은 건너뜁니다."""
    OUT.mkdir(parents=True, exist_ok=True)
    done = {(r["src"], r["q"]) for r in load_raw()}
    jobs = [(src, g, c, q, root) for (g, c, q, root) in todo for src in SOURCES if (src, q) not in done]
    print("to ask: %d (already: %d)" % (len(jobs), len(done)), flush=True)
    lock = threading.Lock()
    gate = {s: threading.Semaphore(3) for s in SOURCES}
    fails = defaultdict(int)
    count = [0]
    fh = RAW.open("a", encoding="utf-8")

    def one(job):
        src, g, c, q, root = job
        if fails[src] > 40:                              # 그 집이 문을 닫았으면 그만 두드린다
            return
        items = None
        for attempt in range(4):
            with gate[src]:
                try:
                    items = SOURCES[src](q)
                    time.sleep(pause)
                    break
                except Exception:
                    time.sleep(2.0 * (attempt + 1))
        with lock:
            if items is None:
                fails[src] += 1
                return
            fails[src] = 0
            fh.write(json.dumps({"src": src, "q": q, "root": root, "group": g, "cat": c,
                                 "depth": depth, "items": items}, ensure_ascii=False) + "\n")
            count[0] += 1
            if count[0] % 200 == 0:
                fh.flush()
                print("  %d / %d" % (count[0], len(jobs)), flush=True)

    with ThreadPoolExecutor(8) as ex:
        list(ex.map(one, jobs))
    fh.close()
    print("asked: %d · failed sources: %s" % (count[0], {k: v for k, v in fails.items() if v}), flush=True)


# ───────────────────────── 접기 ─────────────────────────

COLOR = [("검정", "검은"), ("까만", "검은"), ("하얀", "흰"), ("하양", "흰"), ("파랑", "파란"), ("푸른", "파란"),
         ("노랑", "노란"), ("빨강", "빨간"), ("붉은", "빨간")]
DREAM_OK = re.compile(r"(꿈|해몽|태몽|꿈풀이|꿈뜻|꿈의미|꿈이유|꿈로또|성별|아들|딸)$|꿈해몽|태몽")
# 씨앗 낱말만 든다고 사주 얘기는 아닙니다 — 「정화예술대학교」 「세운상가」 「갑자기」.
# 사주 쪽은 씨앗 낱말 + 아래 말 가운데 하나가 같이 있어야 담습니다.
SAJU_LEX = re.compile(
    r"사주|팔자|일주|일간|일지|월지|시지|년지|월주|년주|시주|운세|궁합|띠|대운|세운|월운|일진|귀인|공망|삼재|아홉수|"
    r"용신|희신|기신|십신|십성|육친|오행|천간|지지|지장간|명리|만세력|토정|택일|손없는|길일|흉일|"
    r"살$|살(뜻|사주|풀이|특징|여자|남자|궁합|일주|해소|없애|종류)|격$|격(뜻|사주|여자|남자|직업|특징|용신|조건)|"
    r"운$|운(뜻|보는|사주|좋은|들어)|합$|합(뜻|화|토|금|수|목|궁합|사주)|충$|충(뜻|궁합|사주|대운)|형$|형살|원진|"
    r"삼합|방합|반합|육합|절기|입춘|방위|풍수|관상|손금|타로|별자리|자리(운세|궁합|성격|특징|여자|남자|날짜|기간)|"
    r"작명|개명|성명학|부적|신점|주역|육효|자미두수|점성|수비학|년생|"
    r"여자|남자|성격|특징|뜻|직업|연예인|배우자|결혼|연애|개운|보충|부족|과다|많은|없는|"
    r"보는법|찾는법|계산|차이|해석|풀이|조견표|외모|재물|부자|건강|자식|남편|아내|시기|발복|징조|나이|색깔|이사|날짜|"
    r"점수|종류|순서|이유|속담|음식|인사말|표$|비견|겁재|식신|상관|편재|정재|편관|정관|편인|정인|비겁|식상|재성|관성|인성|"
    r"갑목|을목|병화|정화|무토|기토|경금|신금|임수|계수|" + "|".join(GAN[i % 10] + JI[i % 12] for i in range(60)))
JUNK = re.compile(r"학교|대학|학원|아파트|자이$|파크|옥션|상가|마켓|횟집|[가-힣]점$(?<!육효점)(?<!주역점)(?<!신점)|채용|항공|"
                  r"특보|마일리지|캠핑|도서관|주가|주식회사|우리사주|관리사|교육원|레이온|센터|병원$|의원$|약국|은행|"
                  r"보험|대출|부동산중개|공인중개|버스|지하철|날씨|뉴스|프로필|인스타|결방|출연|방송|서바이벌|알바|"
                  r"프롬|gpt|ai$|테스트$|퀴즈|초등|중학|고등|수능|한자$|영어$|일본$")
DATED = re.compile(r"20\d\d|\d+월\d+일|\d\d년(?!생)|오늘|내일|이번주|이번달|주간|월간|올해|내년|금주|\d+월운세|운세\d+월")
DREAM_TAIL = re.compile(r"꿈(을|를)?(꿨는데|꾸었어요|꿨어요|꿨다|꾸면|꿨을때|꾸는이유|꾼날|꾸고|을꾸다)$")

NAV = re.compile(r"디시|더쿠|블로그|카페|유튜브|인스타|어플|앱$|사이트|추천|후기|가격|비용|잘보는|pdf|책$|도서|나무위키|"
                 r"영어로|일본어|중국어|가사|노래|드라마|영화|웹툰|소설$|만화|넷플|게임|공략|메이플|로블록스|포켓몬|쿠키런|"
                 r"다운|ost|mp3|악보|코드$|뮤비|애니|유튜버|갤러리|갤$|펨코|인벤|네이버|다음$|카카오|신한|농협|국민은행|"
                 r"무료|이벤트|쿠폰|전화|예약|위치|주소|맛집|호텔|펜션|쇼핑|판매|구매|중고")
GUARD = [("복권·번호", re.compile(r"로또|복권|당첨|번호|토토|주식|코인|비트")),
         ("병·몸", re.compile(r"암$|암에|암걸|수술|병원|질병|아픈|유산|낙태|사망|수명|단명|우울|자살|죽")),
         ("이별·재회", re.compile(r"이혼|재회|헤어|바람|외도|불륜|파혼")),
         ("성별·임신", re.compile(r"성별|아들|딸|임신|태몽"))]


def squeeze(s: str) -> str:
    return re.sub(r"\s+", "", s.strip().lower())


def key_of(kw: str, cat: str) -> str:
    s = squeeze(kw)
    if cat != "dream":
        return s.replace("보는방법", "보는법").replace("의미", "뜻")
    s = re.sub(r"(빨간|빨강|파란|파랑|초록|노란|노랑|검은|검정|하얀|흰|분홍|보라|주황|갈|회|황금|푸른|연두|하늘|붉은|까만)색", r"\1", s)
    for a, b in COLOR:
        s = s.replace(a, b)
    s = DREAM_TAIL.sub("꿈", s)
    s = re.sub(r"꿈(의)?(해몽|풀이|뜻|의미|해석|내용)+(풀이|뜻|의미)?$", "꿈", s)
    s = re.sub(r"(해몽|꿈풀이)$", "꿈", s) if not s.endswith("꿈") else s
    s = s.replace("나오는꿈", "꿈").replace("꾸는꿈", "꿈").replace("꿈꿈", "꿈")
    return s


def tidy(kw: str) -> str:
    return re.sub(r"\s+", " ", kw.strip())


def written_keys() -> dict:
    """이미 쓴 글 — 제목 앞머리를 같은 자로 접어 대 봅니다."""
    out = {}
    for sub in ("journal", "dream"):
        d = ROOT / "apps" / "web" / "content" / sub
        if not d.exists():
            continue
        for p in sorted(d.glob("*.md")):
            if p.name.startswith("_"):
                continue
            m = re.search(r"(?m)^title:\s*(.+?)\s*$", p.read_text(encoding="utf-8-sig"))
            if not m:
                continue
            head = re.split(r"[,—·:?]| 해몽", m.group(1))[0].strip()
            if "꿈" in m.group(1) and not head.endswith("꿈"):
                head += " 꿈"
            out.setdefault(key_of(head, "dream"), "%s/%s" % (sub, p.stem))
    return out


def build() -> dict:
    rows = load_raw()
    SEEDKEYS = {squeeze(w) for _, _, w in seeds()}
    clusters = {}
    for r in rows:
        cat, root = r["cat"], r.get("root") or r["q"]
        need = [squeeze(t) for t in root.split()]
        for rank, item in enumerate([r["q"]] + list(r["items"])):
            kw = tidy(item)
            sq = squeeze(kw)
            if not (2 <= len(sq) <= 28):
                continue
            if rank == 0 and r["depth"] > 1:
                continue
            if cat == "dream":
                if not DREAM_OK.search(sq) or "꿈꾸" in sq or "꿈의" in sq:
                    continue
            elif cat == "life":
                # 고민·점 — 사주 낱말이 없어도 담습니다. 꿈 말은 꿈 갈래가 맡습니다.
                if "꿈" in sq or not all(t in sq for t in need):
                    continue
            elif "꿈" in sq or not all(t in sq for t in need):
                continue
            elif sq not in SEEDKEYS:
                # 씨앗 낱말을 **뺀 나머지**가 사주 말이어야 합니다 — 「해방일지」 「월주차」 「지지합니다」
                rem = sq
                for t in need:
                    rem = rem.replace(t, "")
                if rem and not SAJU_LEX.search(rem):
                    continue
            k = (cat, key_of(kw, cat))
            c = clusters.setdefault(k, {"cat": cat, "group": r["group"], "head": root, "vars": defaultdict(float),
                                        "src": set(), "depth": r["depth"], "seed_only": True})
            # 씨앗 자체(rank 0)는 우리가 지은 말이라 점수를 안 줍니다 — 자동완성이 되돌려 줘야 삽니다
            if rank > 0:
                c["vars"][kw] += 1.0 / rank + (0.3 if r["src"] == "naver" else 0.0)
                c["src"].add(r["src"])
                c["seed_only"] = False
            c["depth"] = min(c["depth"], r["depth"])
    wrote = written_keys()
    lines, stat = [], defaultdict(lambda: defaultdict(int))
    for (cat, k), c in clusters.items():
        if c["seed_only"]:
            continue
        best = sorted(c["vars"].items(), key=lambda kv: (-kv[1], len(kv[0])))
        kw = best[0][0]
        sq = squeeze(kw)
        # nav 찾아가는 말 · junk 딴 얘기 · dated 날짜가 박힌 말(지나면 아무도 안 찾음 — docs/44 §4)
        kind = ("junk" if JUNK.search(sq) else "nav" if NAV.search(sq) else
                "dated" if cat != "dream" and DATED.search(sq) else "topic")
        guard = ",".join(name for name, rx in GUARD if rx.search(sq))
        score = round(sum(c["vars"].values()), 2)
        done = wrote.get(k, "") if cat == "dream" else ""
        lines.append((kind != "topic", c["group"], -len(c["src"]), -score, kw,
                      [kw, c["group"], c["head"], kind, guard, "+".join(sorted(c["src"])), str(c["depth"]),
                       "%.2f" % score, done, " | ".join(v for v, _ in best[1:6])]))
        stat[c["group"]][kind] += 1
        if done:
            stat[c["group"]]["written"] += 1
    lines.sort(key=lambda t: t[:5])
    head = ["keyword", "group", "seed", "kind", "guard", "sources", "depth", "score", "written", "variants"]
    TSV.write_text("\n".join(["\t".join(head)] + ["\t".join(t[5]) for t in lines]) + "\n", encoding="utf-8", newline="\n")

    # ── 1만 고르기 — 갈래마다 고르게. 큰 갈래의 꼬리(한 집만 내놓은 낮은 점수)를 자릅니다 ──
    per = defaultdict(list)
    for t in lines:
        if t[5][3] == "topic":
            per[t[1]].append(t[5])
    weight = {g: (8.0 if g.startswith("꿈/") else 1.0) for g in per}
    lo, hi = 0.0, float(PLAN_N)
    for _ in range(60):                                  # 물 채우기: Σ min(크기, 무게×수위) = 1만
        mid = (lo + hi) / 2
        if sum(min(len(v), weight[g] * mid) for g, v in per.items()) < PLAN_N:
            lo = mid
        else:
            hi = mid
    plan, quota = [], {}
    for g, v in per.items():
        quota[g] = min(len(v), int(weight[g] * hi))
        plan += [(g, i, r) for i, r in enumerate(v[:quota[g]])]
    plan.sort(key=lambda t: (not t[0].startswith("꿈/"), t[1], t[0]))      # 꿈부터, 그 안에서는 갈래를 돌아가며
    (OUT / "plan10000.tsv").write_text(
        "\n".join(["\t".join(["n"] + head)] + ["\t".join([str(n + 1)] + r) for n, (_, _, r) in enumerate(plan)]) + "\n",
        encoding="utf-8", newline="\n")
    for g in per:
        stat[g]["plan"] = quota[g]
    kinds = ("topic", "nav", "junk", "dated", "written", "plan")
    total = {k: sum(s[k] for s in stat.values()) for k in kinds}
    total["asked"] = len(rows)
    (OUT / "stats.json").write_text(json.dumps({"total": total, "groups": stat}, ensure_ascii=False, indent=1),
                                    encoding="utf-8")
    return {"total": total, "groups": {g: dict(s) for g, s in stat.items()}}


def next_seeds(limit: int) -> list:
    """캔 낱말을 다시 씨앗으로 — 점수 높은 묶음부터, 갈래마다 고르게."""
    asked = {r["q"] for r in load_raw()}
    roots = {}
    for r in load_raw():
        for item in r["items"]:
            roots.setdefault(tidy(item), (r["group"], r["cat"], r.get("root") or r["q"]))
    rows = [l.split("\t") for l in TSV.read_text(encoding="utf-8").splitlines()[1:]]
    per = defaultdict(list)
    for kw, group, seed, kind, *_ in rows:
        if kind == "topic" and kw not in asked and kw in roots:
            per[group].append(kw)
    out, i = [], 0
    while len(out) < limit and any(per.values()):
        for g in list(per):
            if per[g] and len(out) < limit:
                kw = per[g].pop(0)
                grp, cat, root = roots[kw]
                out.append((grp, cat, kw, root))
        i += 1
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["seeds", "mine", "build"])
    ap.add_argument("--depth", type=int, default=1)
    ap.add_argument("--limit", type=int, default=4000, help="depth 2 이상에서 물을 씨앗 수")
    ap.add_argument("--pause", type=float, default=0.12)
    a = ap.parse_args()
    if a.cmd == "seeds":
        per = defaultdict(int)
        for g, _, _ in seeds():
            per[g] += 1
        print(json.dumps(per, ensure_ascii=False, indent=1))
        return
    if a.cmd == "mine":
        if a.depth <= 1:
            todo = [(g, c, w, w) for g, c, w in seeds()]
        else:
            build()
            todo = next_seeds(a.limit)
        mine(todo, a.depth, a.pause)
    print(json.dumps(build(), ensure_ascii=False, indent=1))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
