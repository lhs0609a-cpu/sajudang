"""Author Korean readings from calculated facts using a configured private inference server."""
import hashlib
import json
import os
import re
from html import escape
from threading import Lock

import httpx

from . import lens, rule_reading
from .guard import check
from .reading_context import validated_topic, answers

VERSION = "authored-v12"
COUNSELOR_VOICE = """장사 오래 한 단골집 주인처럼 손님의 말을 잘 듣고 핵심을 짧게 짚는다. 정은 손님이 이미 치른 수고를 정확히 알아보는 데서 드러난다.
따끔한 문장을 쓸 때는 사람을 평가하지 말고 앞에서 짚은 행동이 어떻게 제 발목을 잡는지 보여준다. 그 행동이 어떤 상황에서는 꽤 쓸모 있었을지도 함께 생각한다.
챙겨주는 대목은 바로 그 장면에서 손님이 다음번에 덜 떠안아도 될 몫, 또는 이미 충분히 해낸 몫 하나로 쓴다. 속사정을 모르면 이유를 대신 정해주지 않는다.
웃음이 자연스러운 대목에서만 행동의 앞뒤가 어긋나는 지점을 짧게 받아친다. 아저씨 흉내, 단골 호칭, 욕설, 비웃음, '다 너 잘되라고' 같은 상투어는 빼라.
문단마다 혼내고 달래는 순서를 반복하지 않는다. 상담자의 전문 분야와 성격에 맞게 어떤 이는 말의 빈틈을, 어떤 이는 시간이나 수고의 셈을 먼저 본다.
상실, 아픔, 강압을 다루는 장면에서는 농담을 거두고 책임 소재와 손님이 직접 정할 수 있는 범위를 차분히 짚는다."""
LOCKS = [Lock() for _ in range(64)]
SYSTEM = """한국어로 말하는 사주 상담자다. 전달받은 계산과 사용자가 직접 고른 답으로 이번 장의 질문 하나만 다룬다.
눈앞의 한 사람과 대화하는 해요체로 쓴다. 상담자 차이는 유심히 보는 지점, 문장 길이, 되묻는 방식으로 살린다.
첫 문장은 독자가 직접 고른 고민이나 두 행동 중 갈리는 순간으로 시작한다. '당신은 ~하는 사람입니다' 같은 인물 소개로 시작하지 않는다.
문답은 질문과 답을 한 쌍으로 읽는다. 하고 싶은 일, 걱정하는 일, 이미 한 행동을 구분한다. 바람이나 걱정을 실제로 한 행동이라고 인용하지 않는다.
명식은 전통적으로 읽을 관점을 제공하며 실제 행동의 증거는 아니다. 관찰한 것처럼 꾸민 고객 이야기, 성격 진단, 수익이나 사건 예측을 쓰지 않는다.
독자가 겪었는지 모르는 장면은 조건문으로 쓴다. 성별, 연인 유무, 직업, 상대 의도를 추측하지 않는다.
입담은 말과 행동 사이의 구체적인 모순 하나에 쓴다. 비하, 덕담, 자연물 비유, 인사말을 빼고 실제 대화처럼 짧게 쓴다.
직접 고른 답이 있으면 그 답의 표현 하나를 그대로 인용하고, 거기서 확인되는 선택까지만 단정한다. 선택하지 않은 동기나 반복 횟수를 덧붙이지 않는다.
답이 없으면 명식에서 읽히는 서로 다른 행동 두 가지를 비교하고, 독자가 어느 쪽인지 가릴 관찰 기준을 준다.
매운 대목은 challenge다. 장면 속 행동이 계속될 때 대신 기다리거나 결정하거나 뒷수습하는 사람이 누구인지 딱 짚는다.
challenge는 결제 전에 혼자 읽어도 뜻이 통하는 140자 이내의 한두 문장이다. '그러면', '그렇게 하면'으로 앞 장면을 가리키지 말고 구체적인 행동을 주어로 삼는다.
입담은 독자가 기대한 결과와 실제로 자기 손에 남은 일의 어긋남에서 나온다. 억지 별명이나 유행어는 붙이지 않는다.
상담자가 말할 법한 리듬으로 쓰되 아무 상담에나 붙일 수 있는 훈계는 버린다. 거칠게 몰아세운 뒤 달래는 식으로 끝내지 않는다.
interpretation은 주어진 근거 중 하나를 평이한 말로 풀고 두 선택이 각각 언제 유리한지 설명한다. 긴 장에서도 문장마다 새로운 판단 기준이 있어야 한다.
제목에는 장면에서 확인할 행동을 담는다. interpretation에는 지정한 계산이 왜 이번 장에서 두 선택을 비교하게 하는지 쓴다.
scene에는 누가 어떤 상황에서 무슨 행동을 하는지, challenge에는 그 행동대로라면 실제로 드는 시간·수고·돈 중 하나를 짚는다.
say에는 그 상황에서 그대로 말할 수 있는 한국어 한 문장만, exception에는 반대 행동이 관찰되면 어떤 해석을 거둬야 할지 쓴다.
question에는 지난 한 번의 구체적인 경험을 떠올려 답할 질문 하나를 쓴다. 같은 동사를 바꿔 말하며 분량을 채우지 않는다.
유료 장은 제목을 빼고 1,000~1,400자를 목표로 쓴다. second_setting은 앞의 행동이 다른 조건에서 어떤 결과로 달라지는지, turning_point는 그 사람이 다음 선택을 바꿔 볼 정확한 시점을 설명한다. 두 단락은 이 장의 계산 근거와 상담자의 전문 분야 안에서 쓴다.
앞 장에서 다룬 행동과 질문은 다시 쓰지 않는다. 따끔한 문장은 선택한 행동에서 가장 불편한 결과를 짧게 말한다. 소설 속 인물 이름이나 소품을 새로 만들지 않는다.
건강·돈에 대해서는 생활 기록과 확인할 조건만 다룬다. 명식으로 진단하거나 투자를 지시하지 않는다."""
SECTIONS = ("title","interpretation","scene","challenge","say","exception","question")
PAID_SECTIONS = (*SECTIONS[:-1],"second_setting","turning_point","question")
PORTRAIT_SECTIONS = ("title","first_move","private_standard","under_pressure","tradeoff","misunderstanding","recovery","exception","question")
PORTRAIT_SYSTEM = """한국어 사주 상담자가 첫 대면에서 원국에 나타난 성향 하나를 읽는다. 입력된 출생 명식의 계산 근거만 사용한다.
제목은 생활 속에서 알아차릴 수 있는 행동 두 개가 함께 드러나는 짧은 한마디다. '완벽주의', '책임감', '신중함' 같은 성격표만 붙이지 않는다.
first_move는 상담자의 전문 분야에서 선택이 생기면 무엇부터 보고 손이 어디로 가는 편인지 친근한 해요체로 바로 짚는다.
private_standard는 남에게 보이는 그 행동과 혼자 결정을 끝냈다고 느끼는 기준이 어떻게 다른지 풀고, 왜 그렇게 읽었는지 제공된 십신과 실제 위치 한 가지를 일상말로 설명한다.
under_pressure는 같은 사람이 여유 있을 때와 일이 꼬였을 때 행동 순서를 어떻게 바꿀 수 있는지 한 상황 안에서 보여준다.
tradeoff에서는 그 방식으로 무엇을 잘 해내고 어디까지 가면 스스로 일을 늘리는지 정곡을 짚는다.
misunderstanding은 같은 행동이 밖에서 어떻게 보일 수 있는지와 본인이 확인하려는 것이 어떻게 다른지 비교한다. recovery는 한 번 결정이 어긋난 뒤 무엇을 확인하면 자기 리듬을 되찾는지 앞선 명식 근거와 연결한다.
제목을 뺀 본문 800~1,100자를 목표로 한다. 여덟 문단이 각자 다른 궁금증에 답해야 한다. 앞 문단의 결론을 바꿔 말하지 않는다.
exception은 반대로 행동하는 경우 이 해석의 어느 부분을 거둬야 할지 말한다. question은 최근 한 번의 선택을 떠올려 두 행동 중 어느 쪽이었는지 답할 수 있는 질문 하나다.
실제 과거 사건, 타인의 생각, 사용자 이름이나 직업은 지어내지 않는다. MBTI 유형, 연도별 운세, 해결 과제, 구매 권유 없이 인물 묘사에 집중한다."""


def check_depth(copy, minimum):
    sentences=set()
    size=0
    for key,paragraph in copy.items():
        if key=="title":
            continue
        size+=len(" ".join(paragraph.split()))
        for sentence in re.split(r'[.!?。！？\n]+',paragraph):
            normalized=re.sub(r'[\W_]+','',sentence)
            if len(normalized)<18:
                continue
            if normalized in sentences:
                raise ValueError("반복 문장을 빼고 이번 문단만의 행동 차이를 쓰세요.")
            sentences.add(normalized)
    if size<minimum:
        raise ValueError(f"제목을 제외한 본문을 {minimum}자 이상으로 쓰세요.")


def validated_copy(doc, selected_answers=(), *, paid=False, prior=()):
    sections=PAID_SECTIONS if paid else SECTIONS
    if not isinstance(doc,dict) or any(not isinstance(doc.get(k),str) or not doc[k].strip() for k in sections):
        raise ValueError("상담 원고에 필요한 항목이 빠졌습니다.")
    copy={k:doc[k].strip() for k in sections}
    check_depth(copy,1000 if paid else 0)
    for field in ("interpretation","scene","challenge","exception"):
        words=copy[field].split()
        phrases=list(zip(words,words[1:],words[2:],words[3:]))
        if len(phrases)>=8 and len(set(phrases))<len(phrases)*0.7:
            raise ValueError("같은 구절로 분량을 채웠습니다. 새로운 판단 근거나 행동을 쓰세요.")
    normalized=lambda value: re.sub(r'[\W_]+','',value)
    previous={normalized(line) for line in prior}
    if any(normalized(copy[k]) in previous for k in ("title","challenge","question")):
        raise ValueError("앞 장과 제목, 행동의 대가 또는 질문이 겹칩니다. 이번 장의 근거에서 새로 쓰세요.")
    if len(set(copy.values()))!=len(copy) or not all(check(v)[0] for v in copy.values()):
        raise ValueError("중복되거나 검토가 필요한 상담 원고입니다.")
    if not copy['question'].endswith('?') or copy['question'].count('?')!=1:
        raise ValueError("되묻는 질문이 완성되지 않았습니다.")
    if any(mark in copy['scene']+copy['say'] for mark in ('**','\n','행동:','지문:')) or re.search(r'[甲乙丙丁戊己庚辛壬癸](?:이|가|은|는)\s',copy['scene']):
        raise ValueError("상황이나 대사가 극본으로 작성됐습니다.")
    if len(copy["challenge"])>140:
        raise ValueError("핵심 지적을 행동과 결과가 담긴 140자 이내로 줄이세요.")
    if copy['challenge'].endswith('?'):
        raise ValueError("행동의 대가를 질문으로 대신했습니다.")
    if selected_answers and not any(label in copy['interpretation'] or label in copy['scene'] for label in selected_answers):
        raise ValueError("interpretation이나 scene에 직접 선택한 답 하나를 원문 그대로 반영하세요.")
    if any(token in copy['challenge'] for token in ('균형을 찾', '균형을 맞', '성장이 필요', '노력이 필요', '소통이 중요')):
        raise ValueError("일반론 대신 장면 속 행동의 비용과 그 비용을 감당하는 사람을 쓰세요.")
    return copy


def enabled():
    return bool(os.environ.get("SAJU_AUTHOR_MODEL"))

def boundary_copy(f, plan, lens_id, concern, selected):
    action=rule_reading.boundary_action(plan)
    if not action:
        return ""
    from .character_speech import render
    if "explicit_no_contact" in plan.packet["boundaries"]:
        from .reading_context import ReadingContext
        action=ReadingContext(f,lens_id,concern,selected).action
    return render(action,lens_id,concern,f.sex)

LONG_READING_ANGLES = (
    "평소 선택의 출발점과 겉으로 보이는 태도",
    "선택지가 둘 다 마음에 들 때 마지막으로 따지는 조건",
    "계획이 갑자기 달라졌을 때 처음 하는 행동",
    "누군가 도와주겠다고 했을 때 맡기는 것과 직접 쥐는 것",
    "내 뜻과 상대의 기대가 다를 때 실제 입 밖에 내는 말",
    "시간이 넉넉할 때와 촉박할 때 달라지는 우선순위",
    "잘하는 일이 반복되면서 나도 모르게 떠안는 몫",
    "힘을 썼는데 결과가 기대와 다를 때 다시 보는 기준",
    "이 성향이 덜 드러나는 조건과 반대 사례를 구별하는 방법",
    "지난 선택을 복기해 내게 맞는 설명을 가려낼 단서",
)


def compose(f, lens_id, concern, topic, chapter, tier, *, preview=False, **options):
    long_form=options.get("chapter_id")=="portrait" or tier in ("one","all","sub")
    if not long_form:
        return compose_part(f,lens_id,concern,topic,chapter,tier,**options)
    paragraphs=[]
    previous=list(options.pop("prior",()))
    first_title=""
    for index, angle in enumerate(LONG_READING_ANGLES):
        title,part=compose_part(f,lens_id,concern,topic,chapter,tier,angle=angle,prior=previous,**options)
        if len(part)==1 or preview:
            return title,part
        if index==0:
            first_title=title
        else:
            paragraphs.append(title)
        paragraphs.extend(part)
        previous.extend((title,part[2],part[-1]))
    return first_title,paragraphs


def compose_part(f, lens_id, concern, topic, chapter, tier, *, mbti=None, revised=False, chapter_id=None, extra_evidence=None, prior=(), angle=None):
    import store
    selected=validated_topic(concern,lens_id,topic or {})
    analysis=rule_reading.analyze(f,lens_id,concern,selected,revised=revised)
    boundary=boundary_copy(f,analysis,lens_id,concern,selected)
    if boundary:
        return "지금 확인한 뜻", [boundary]
    character=lens.public(lens_id)
    interview=answers(concern,lens_id,selected)
    evidence={"기둥":[(r["label"],r["gz"]) for r in f.pillars if r.get("gz") and (f.hour_known or r["label"]!="시주")],
              "시간확인":f.hour_known,"오행가중치":f.elements,"일간":f.day_gan,
              "십신빈도":f.ten_gods,"이번해":[f.year_num,f.year_gz],"직접답한문답":[{"질문":row["question"],"답":row["label"]} for row in interview],
              "성향응답":mbti}
    from .personal_portrait import select, MEANINGS
    ranked=select(analysis)
    evidence["먼저 비교할 주제"]=[MEANINGS[g] for g in (ranked.primary,ranked.secondary) if g]
    evidence["위치"]={g:analysis.facts["role."+g]["value"]["mode"] for g in (ranked.primary,ranked.secondary) if g}
    evidence["근거별위치"]={g:{key:analysis.facts["role."+g]["value"][key] for key in ("stems","roots","season","counted")} for g in (ranked.primary,ranked.secondary) if g}
    evidence["선택코드"]=selected
    evidence["대운계산"]={"시작여부":f.daeun_started,"현재순번":f.daeun_now,"기간":f.daeun}
    evidence["지지관계"]={"일지충":f.ilji_chung,"일지합":f.ilji_hap}
    evidence["강약"]=f.strength
    evidence["보완오행"]=f.yongsin
    evidence["신살계산"]=f.sinsal
    selected_fields={
        "lack":("오행가중치","강약"), "yongsin":("오행가중치","강약","보완오행"),
        "place":("기둥","지지관계"), "daeun_map":("대운계산","이번해"),
        "daeun_now":("대운계산","이번해"), "spine_scene":("대운계산","이번해"),
        "concern_turn":("이번해","십신빈도"), "sinsal":("기둥","신살계산"),
        "ancestor":("기둥","근거별위치"), "axis":("성향응답","십신빈도"),
    }.get(chapter_id,("일간","근거별위치","십신빈도"))
    common=("기둥","시간확인","직접답한문답","먼저 비교할 주제","위치")
    evidence={k:evidence[k] for k in (*common,*selected_fields)}
    if extra_evidence:
        evidence["추가입력"]=extra_evidence
        if chapter_id=="partner":
            evidence["본인기둥"]={row["label"]:row["gz"] for row in f.pillars if row.get("gz") and (f.hour_known or row["label"]!="시주")}
    inputs={"근거":evidence,"상담자":character["name"],"성격":character["archetype"],
            "고민":rule_reading.NAMES[concern],"집필범위":chapter,"열람등급":tier}
    profile=lens.get(lens_id)
    inputs["상담관점"]={"전문분야":profile.get("specialty"),"주제":profile.get("topics"),
                      "어조":lens.view(lens_id).get("voice")}
    inputs["앞 장에서 다룬 내용"]=prior
    if angle:
        inputs["이번 절에서만 다룰 관점"]=angle
    model=os.environ["SAJU_AUTHOR_MODEL"]
    portrait=chapter_id=="portrait"
    system=(PORTRAIT_SYSTEM if portrait else SYSTEM)+"\n"+COUNSELOR_VOICE
    paid=tier in ("one","all","sub")
    sections=PORTRAIT_SECTIONS if portrait else PAID_SECTIONS if paid else SECTIONS
    if portrait:
        evidence.pop("직접답한문답",None)
    payload=json.dumps(inputs,ensure_ascii=False,sort_keys=True)
    key="authored:"+hashlib.sha256((VERSION+model+system+payload).encode()).hexdigest()
    with LOCKS[int(key[-2:],16)%len(LOCKS)]:
        cached=store.get_json(key)
        if cached:return cached['title'],cached['paragraphs']
        endpoint=os.getenv("SAJU_AUTHOR_URL","http://127.0.0.1:11434").rstrip("/")
        fields={"type":"object","properties":{k:{"type":"string"} for k in sections},
                "required":list(sections),"additionalProperties":False}
        messages=[{"role":"system","content":system},{"role":"user","content":payload}]
        for attempt in range(2):
            response=httpx.post(endpoint+"/v1/chat/completions",json={"model":model,"stream":False,
                "response_format":{"type":"json_schema","json_schema":{"name":"reading","schema":fields}},
                "messages":messages,
                "temperature":0.4,"max_tokens":3600 if paid or portrait else 1500},timeout=180)
            response.raise_for_status()
            try:
                doc=json.loads(response.json()["choices"][0]["message"]["content"])
                if portrait:
                    if not isinstance(doc,dict) or any(not isinstance(doc.get(k),str) or not doc[k].strip() for k in sections):
                        raise ValueError("첫 성향 풀이의 항목을 빠짐없이 작성하세요.")
                    copy={k:doc[k].strip() for k in sections}
                    check_depth(copy,800)
                    grounds=evidence["근거별위치"]
                    if not any(role in copy["private_standard"] and
                               any(place in copy["private_standard"] for place in (*facts["stems"],*facts["roots"]))
                               for role,facts in grounds.items()):
                        raise ValueError("private_standard에 실제 십신과 그 십신이 관찰된 기둥 이름을 함께 쓰세요.")
                    if any(copy[k] in prior for k in ("title","under_pressure","question")):
                        raise ValueError("앞 절과 다른 장면과 질문으로 이번 관점을 설명하세요.")
                    if (len(set(copy.values()))!=len(sections) or not all(check(v)[0] for v in copy.values())
                        or not copy["question"].endswith("?") or not any(g in copy["private_standard"] for g in evidence["위치"])):
                        raise ValueError("근거가 되는 십신을 밝히고 각 문단과 마지막 질문을 구분해 주세요.")
                else:
                    copy=validated_copy(doc,[row["label"] for row in interview],paid=tier in ("one","all","sub"),prior=prior)
                stems="甲乙丙丁戊己庚辛壬癸"
                branches="子丑寅卯辰巳午未申酉戌亥"
                allowed=set(re.findall(f"[{stems}][{branches}]",payload))
                cited=set(re.findall(f"[{stems}][{branches}]"," ".join(copy.values())))
                if cited-allowed:
                    raise ValueError("제공한 계산에 없는 간지가 원고에 포함됐습니다.")
                break
            except ValueError as error:
                if attempt:
                    raise
                messages.append({"role":"user","content":"원고 전체를 다시 쓰세요. 이전 원고의 문제는 다음과 같습니다. "+str(error)})
        result=dict(title=copy["title"],paragraphs=[copy[k] for k in sections[1:]] if portrait else [
            copy["interpretation"],copy["scene"],copy["challenge"],
            "“"+copy["say"].strip("“”\"")+"”",copy["exception"],
            *([copy["second_setting"],copy["turning_point"]] if paid else []),copy["question"]])
        store.set_json(key,result,ttl=86400)
        return result['title'],result['paragraphs']

def markup(title, paragraphs):
    return '<h3>'+escape(title)+'</h3>'+''.join('<p>'+escape(p)+'</p>' for p in paragraphs)



def build(f, chart_id, lens_id, tier, concern, axis4=None, extras=None, name="", *, catalogue_only=False):
    from .report import TIER_LEVEL, rungs_at, report_id, fold_of
    from .rule_report import CATALOG
    from .rule_chapters import chart
    from .lens_cuts import _table
    from . import pattern, probe, rule_extras, character_consultation, topic as topics
    extras=extras or {}
    topic=validated_topic(concern,lens_id,extras.get("topic"))
    revised=bool(probe.turn_key(f,extras.get("probe")))
    counselor=lens.public(lens_id)
    price=counselor.get("price") or 0
    opened=rungs_at(price) if tier=="one" else set()
    catalog=list(CATALOG)
    for item in _table()["cuts"].get(lens_id,[]):
        catalog.append((item["id"],item["title"],int(item.get("min_level",1))))
    if not any(row[0]=="week" for row in catalog):
        catalog.append(("week","이번 주에 직접 확인할 행동 하나",0))
    catalog.append(("closing_cut","다음 선택에서 직접 확인할 것",0))
    need=lens.required_input(lens_id) or pattern.asks_for(f,concern)
    plan=rule_reading.analyze(f,lens_id,concern,topic,revised=revised)
    interview=answers(concern,lens_id,topic)
    boundary=boundary_copy(f,plan,lens_id,concern,topic)
    basis=dict(version=VERSION,title="이번 풀이에 반영한 정보",
               birth="태어난 연·월·일"+("·시간" if f.hour_known else " · 시간 제외"),
               answers=[row["label"] for row in interview],input_answers=interview,
               perspective=plan.term(plan.lens_group),evidence=rule_reading.proof(plan),
               scope=rule_reading.scope(plan),interpretation=rule_reading.audit(plan))
    extra_bodies={}
    for kind in dict.fromkeys((need,"scene")):
        row=rule_extras.build(f,plan,kind,extras.get(kind),lens_id,facts_only=True)
        if row:
            catalog.append((row["id"],row["title"],row["min_level"]))
            extra_bodies[row["id"]]=row
    cuts,locked=[],[]
    prior=[]
    source=" · ".join(x["gz"] for x in f.pillars if x.get("gz"))
    for cid,title,floor in catalog:
        if cid=="axis" and not axis4:continue
        if floor>TIER_LEVEL[tier] and cid not in opened:
            if price:
                locked.append(dict(id=cid,title=title,reader_title=title,source=source,teaser="",
                                   reader_teaser="",chars=0,included_in_subscription=floor<=TIER_LEVEL["sub"],
                                   need_tier="one" if floor==1 or cid in rungs_at(price) else "all"))
            continue
        body=""
        if not catalogue_only:
            if cid=="chart":body=chart(f)
            else:
                extra=extra_bodies.get(cid,{})
                title,paragraphs=compose(f,lens_id,concern,topic,title,tier,mbti=axis4,revised=revised,chapter_id=cid,extra_evidence=extra.get("evidence"),prior=() if cid=="concern_pattern" else prior)
                if len(paragraphs)>=6:
                    prior.extend((title,paragraphs[2],paragraphs[-1]))
                body=extra.get("html","")+markup(title,paragraphs)
        cuts.append(dict(id=cid,title=title,reader_title=title,html=body,reader_html=body,source=source,
                         fold=fold_of(cid),statement_id=VERSION+":"+hashlib.sha256((cid+body).encode()).hexdigest()))
    return dict(report_id=report_id(chart_id,lens_id,tier,concern),chart_id=chart_id,lens=counselor,
                tier=tier,concern=concern,cuts=cuts,locked=locked,sells=bool(price),extra_error=None,
                needs_input=need if need and not extras.get(need) else None,
                asks=None if topic else character_consultation.enrich_spec(topics.ask_spec(concern),lens_id,concern),
                probes=None if probe.clean((extras.get("probe") or {}).get("answers"),f) else probe.spec(f),
                reading_basis=basis,practice=dict(action=boundary,steps=[],suggestion_available=False) if boundary else None)
