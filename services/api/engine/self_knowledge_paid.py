"""Entitled interpretation that preserves a confirmed answer through every chapter."""
from html import escape
from . import rule_reading as r
from .self_knowledge_synthesis import ROLE_ACTION, natal

# These promises point to sections actually rendered below.
DOMAIN = {
 'money':('보상과 내 시간','받을 금액·내가 쓰는 시간·조건을 바꿀 수 있는 시점',
          '돈이 필요한 것과 인정받고 싶은 것을 하나로 묶으면 금액이 달라져도 서운함은 남을 수 있습니다. 어느 쪽의 답이 달라졌는지 따로 읽어야 더 필요한 것이 보상인지 설명인지 보입니다.',
          '받는 몫이 그대로일 때 더 할 수 있는 일을 늘리는 선택과, 이어갈 조건을 다시 정하는 선택은 결과가 다릅니다. 더 해주기로 했다면 그 이유가 내 선택인지 말할 기회를 놓쳤기 때문인지 확인할 수 있습니다.'),
 'work':('성과와 맡을 역할','끝내야 할 결과·담당 범위·다음 평가에서 확인할 항목',
         '일을 잘해서 계속 맡는 사람과 그 역할을 원해서 계속하는 사람은 밖에서 비슷하게 보입니다. 잘한다는 평가가 만족의 증거로 쓰이면 내가 바꾸고 싶은 부분은 설명하기 더 어려워집니다.',
         '역할을 줄이고 싶은 것인지, 같은 역할을 인정받고 싶은 것인지에 따라 다음 대화가 달라집니다. 두 요구가 섞이면 평가를 받아도 일이 줄지 않고, 일을 줄여도 인정받지 못했다는 마음이 남을 수 있습니다.'),
 'love':('애정과 내가 바라는 반응','함께하고 싶은 방식·상대에게 직접 전한 바람·아직 확인하지 못한 뜻',
         '마음을 알아주는 것과 원하는 행동을 해주는 것은 다른 경험입니다. 부탁한 대로 해줬는데도 아쉬움이 남는다면 상대의 노력 전체를 부정하기보다 아직 전하지 못한 기대가 무엇인지 따로 읽을 수 있습니다.',
         '혼자서 더 잘 설명한다고 관계가 모두 달라지는 것은 아닙니다. 내 바람을 말한 뒤 상대가 어떻게 답했는지까지 있어야 두 사람의 차이를 읽을 수 있습니다. 상대의 답이 없는 자리를 내 매력이나 가치에 대한 결론으로 채우지 않습니다.'),
 'people':('호의와 계속 맡을 몫','이번에 가능한 도움·다음에도 가능한 도움·내 의견을 말할 자리',
           '좋은 관계를 원한다는 마음과 매번 같은 부탁에 동의한다는 뜻은 다릅니다. 거절이 관계 전체의 거절처럼 느껴지면 작은 부탁 하나에도 지나치게 큰 결정을 하는 기분이 들 수 있습니다.',
           '이번에는 돕고 다음에는 어렵다고 말하는 것은 일관성이 없는 태도가 아닐 수 있습니다. 역할은 같아도 내 여유가 달라졌다면 가능한 답도 달라집니다. 상대에게 전달할 것은 내 성격의 변명이 아니라 달라진 조건입니다.'),
 'dir':('잘할 수 있는 길과 원하는 생활','계속 지킬 생활·새로 배우고 싶은 것·포기할 수 있는 장점',
        '어느 길이 더 좋은지 설명할 수 있어도 내 마음이 움직이는 이유까지 설명된 것은 아닙니다. 잃을 것이 적은 길을 원해서 고르는 길이라고 부르고 있지는 않은지, 반대로 낯설다는 이유만으로 원하지 않는다고 읽는지도 분리합니다.',
        '선택을 바꾼 뒤에도 이전 경험의 가치는 남습니다. 이어갈 이유는 앞으로 원하는 생활에서 찾고, 지난 노력의 가치는 이미 얻은 능력에서 찾으면 과거를 인정하기 위해 미래까지 같은 길에 둘 필요가 줄어듭니다.'),
 'health':('쉬는 시간과 내려놓을 역할','연락을 받지 않을 시간·미룰 일·도움을 받을 수 있는 부분',
           '쉬는 동안 불편하다는 사실만으로 쉬면 안 되는 사람이라고 정할 수는 없습니다. 일을 마쳐야만 쉬어도 된다는 기준이 있다면 새 일이 생길 때마다 휴식의 허락도 다시 미뤄질 수 있습니다.',
           '여기서 다루는 것은 생활에서의 책임과 휴식의 관계입니다. 실제 증상이나 치료 방향은 이 풀이로 판단하지 않습니다. 일정에 여유가 생긴 변화와 몸의 상태가 달라진 변화도 같은 것으로 계산하지 않습니다.'),
 'real_estate':('좋은 조건과 매일의 생활','생활의 우선순위·계속 감당할 부담·공동으로 결정할 부분',
                '비교표에서 좋은 조건을 모두 찾는 방식으로는 마음에 남는 불편이 설명되지 않을 수 있습니다. 내가 매일 포기해야 할 시간이나 공간까지 들어가야 남에게 좋은 선택과 나에게 맞는 선택의 차이가 드러납니다.',
                '결정에 필요한 사실이 비어 있다면 그것을 확인하는 것이 먼저입니다. 사실이 채워져도 마음이 가지 않는다면 또 다른 자료보다 무엇을 내주기 어려운지가 핵심일 수 있습니다. 가격·계약의 결과를 성격이나 운으로 확정하지 않습니다.'),
}

def _interpretation_sections(p,item,selected):
    from .self_recognition import paid_sections
    observed=paid_sections(p,item,selected)
    if observed:return observed
    from .personal_portrait import select
    from .self_knowledge_branches import CRITERIA
    from .self_knowledge_continuation import PRACTICAL,FOLLOWTHROUGH
    q=select(p);pair=(q.primary,q.secondary);key=selected['choice'];ix=0 if key=='a' else 1
    if pair not in CRITERIA:
        return '',[],['확인한 역할의 근거','아직 확인하지 못한 부분','직접 고른 답을 적용할 범위']
    criterion=CRITERIA[pair][ix];label=item['depth']['options'][ix]['label']
    domain,objects,meaning,decision=DOMAIN[p.packet['concern']]
    direct=(PRACTICAL if ix==0 else FOLLOWTHROUGH)[pair]
    n=natal(p,q);role=ROLE_ACTION[q.primary];other=ROLE_ACTION[q.secondary or q.primary]
    practical=ix==0 and pair!=('식상','재성')
    points=[f'“{criterion}”에 대한 답이 달라진 뒤에도 남는 것',f'{domain}에서 내가 결정할 몫과 함께 정할 몫',f'{role[0]} 때문에 놓치기 쉬운 내 필요']
    panels=[
      (points[0],[
       f'이번에 확인한 이유는 “{label}”입니다. 이 답에서 출발하면 바뀌어야 하는 것은 무조건 내 성격이 아닙니다. 먼저 “{criterion}”에 관한 사실이 달라지는지를 보고, 그 뒤에도 같은 행동이 필요한지 읽는 순서입니다.',
       ('실제 필요한 일이 줄었을 때 수고도 함께 줄어든다면, 오래 붙잡은 것은 성격의 결함보다 그 일을 정확히 끝내려는 태도였을 수 있습니다. 필요한 일을 끝냈는데 기준만 계속 높아지는 경우라면, 그때 남은 이유를 새로 물어야 합니다. 처음부터 숨은 불안이 있었다고 과거의 답을 바꾸지는 않습니다.' if practical else
        '마음에 걸리는 것이 있다고 해서 그 예상이 현실에서도 그대로 일어났다는 뜻은 아닙니다. 평소의 행동을 조금 달리했을 때 생긴 실제 결과와 미리 걱정한 결과 사이에 차이가 있다면, 익숙한 반응이 나를 지킨 부분과 불필요한 수고가 된 부분이 갈립니다.')]),
      (points[1],[meaning,
       f'이 고민에서 나눠 볼 항목은 {objects}입니다. 모두 내가 더 노력해서 정할 수 있는 항목은 아닙니다. 내 선택이 필요한 부분과 상대의 답이 있어야 정해지는 부분을 구별해야, 기다리는 시간까지 내 부족함으로 읽지 않을 수 있습니다.',decision]),
      (points[2],[
       f'사주에서 먼저 읽은 것은 {role[0]}이고, 함께 읽은 것은 {other[0]}입니다. 앞의 요구를 채워도 뒤의 요구가 빠지면 잘해놓고도 마음이 남을 수 있습니다. 두 가지를 모두 원한다는 사실 자체가 욕심이나 모순의 증거는 아닙니다.',
       (f'두 역할이 모두 겉과 안쪽에 있어, 어느 한쪽을 없애야 편해지는 사람으로 설명하지 않습니다. {r.particle(role[1],("을","를"))} 마련하되 {other[2]}도 남길 수 있는지가 중요합니다. 한쪽을 잘했다는 이유로 다른 쪽까지 괜찮을 것이라고 넘기지 않는 해석입니다.' if n['mode']==n['other_mode']=='expressed_rooted' else
        f'두 역할의 배치를 따로 읽으면, 겉에서 쉽게 보이는 능력과 말하지 않아 놓치기 쉬운 필요가 다를 수 있습니다. {r.particle(role[1],("을","를"))} 잘 해내고 있어도 {other[0]}까지 충족됐는지는 별도입니다. 누구에게나 더 노력하라는 답을 주지 않는 이유가 여기에 있습니다.')]),
      ('내가 택한 답을 다르게 읽어야 하는 순간',[
       f'“{criterion}”에 대한 답이 관계나 역할에 따라 달라진다면, 그 차이까지 당신의 모습입니다. 편한 관계에서는 그렇지 않은데 특정 상대 앞에서만 반복된다면, 어느 관계에서도 같은 사람이라고 설명하는 것보다 달라지는 조건을 찾는 편이 정확합니다.',
       '한 번 편해진 경험만으로 모든 문제가 해결됐다고 읽지 않습니다. 반대로 한 번 다시 어려웠다는 이유로 변화가 없었다고 볼 필요도 없습니다. 처음에 확인한 이유와 이번에 새로 생긴 이유를 구분할 수 있다면 같은 행동을 더 정확히 이해하게 됩니다.']),
      ('내 말로 남길 수 있는 해석',[
       f'다음 문장은 실제 있었던 대화가 아니라 내 생각을 정리할 때 쓸 수 있는 틀입니다. “나는 {role[0]}에 신경을 쓴다. 이번에 계속 마음이 쓰인 이유는 {label}. 다만 {other[0]}도 함께 필요하다.” 이 문장에서 맞지 않는 부분은 지워도 됩니다.',
       f'이 정리는 “나는 원래 이런 사람”이라는 고정된 이름보다 범위가 좁습니다. 특히 {domain} 문제에서 무엇이 필요했고 무엇은 아직 확인하지 못했는지를 남깁니다. 다음에 다른 답을 고르더라도 앞의 나를 거짓으로 만들지 않고 달라진 이유를 설명할 수 있습니다.']),
    ]
    if selected.get('context'):
        from .self_knowledge_narrative import SCOPE
        panels.insert(1,('내가 알려준 상황에서만 적용할 부분',[SCOPE[selected['context']]]))
    from .self_knowledge_application import followthrough
    continuation=followthrough(p,item,selected)
    panels.extend(continuation)
    if continuation:
        points=[points[0],continuation[0][0],continuation[1][0]]
    return direct,panels,points

def sections(p,item,selected):
    from .self_decision_cases import build as decision_cases
    case=decision_cases(p,item,selected)
    from .self_recognition import selected as recognized
    if recognized(item,selected):
        from .self_personal_protocol import paid_panels
        panels=paid_panels(p,item,selected)
        if case:return case['opening'],[*case['panels'],*panels],case['points']
    direct,panels,points=_interpretation_sections(p,item,selected)
    if not case:return direct,panels,points
    panels=[*case['panels'],('내 답과 이 선택이 연결되는 이유',[direct]),*panels]
    return case['opening'],panels,case['points']


def offer(p,item):
    """Use the same question and actual section titles in every purchase surface."""
    from .self_current_problem import clean,paid,general
    if clean(p,item):
        result=paid(p,item)
        result=result or general(p)
        return result['question'],result['next_reason'],result['points']
    from .self_knowledge_narrative import answer
    selected=answer(p,item)
    if not selected:
        result=general(p)
        return result['question'],result['next_reason'],result['points']
    _,_,points=sections(p,item,selected)
    from .self_recognition import selected as recognized
    observed=recognized(item,selected)
    if observed and selected['recognition']['outcome']!='unknown':
        return observed['question'],'무료에서 확인한 내 반응을 실제 선택에 적용합니다. 두 선택의 대가, 꺼낼 말, 상대의 답에 따른 대응과 멈출 기준까지 읽습니다.',points
    return (item['story'][selected['choice']]['question'],
            '직접 고른 이유에서 출발해 두 선택의 대가, 꺼낼 말, 상대의 답에 따른 대응과 멈출 기준까지 읽습니다.',points)


def render_main(p,item,selected):
    from .personal_portrait import select
    from .self_knowledge_branches import CRITERIA
    q=select(p)
    if (q.primary,q.secondary) not in CRITERIA:
        return '<section data-voice-fixed>'+r.section('확인할 수 있는 한 가지 역할부터 읽기',item['basis'],
            '두 가지 중심 역할을 충분히 확인하지 못해 서로 충돌하는 속마음을 덧붙이지 않습니다. 직접 선택한 답과 실제 경험을 우선합니다.')+'</section>'
    direct,panels,_=sections(p,item,selected)
    title=offer(p,item)[0]
    body=f'<section data-self-continuation="{selected["choice"]}" data-voice-fixed><h2>{escape(title)}</h2><p data-self-paid-preview>{escape(direct)}</p>'
    for title,ps in panels:
        body+='<h3>'+escape(title)+'</h3>'+''.join('<p>'+escape(v)+'</p>' for v in ps)
    return body+'</section>'

def chapter(p,item,cid):
    """Replace legacy motive-bearing chapters, including rejected/unconfirmed answers."""
    from .self_knowledge_narrative import answer
    selected=answer(p,item)
    if cid not in ('concern_pattern','axis','counter','hindsight'):return None
    from .self_current_problem import clean,render_paid,resolved,free as current_free
    if clean(p,item):
        if cid=='concern_pattern':return render_paid(p,item)
        current=resolved(p,item)
        if not current:return render_paid(p,item)
        _,situation,reason=current
        free_result=current_free(p,item)
        first_action=(free_result.get('constraint') or {}).get('action') or reason['action']
        sections={
          'axis':('평소 성향과 지금의 조건을 나누기',[
            f'지금 확인한 답은 “{reason["label"]}”입니다. 이 답은 이번 상황의 이유이지, 모든 상황에서 반복하는 성격의 증거는 아닙니다.',
            f'“{situation["label"]}”와 비슷했지만 선택하기 편했던 장면을 하나 비교해보세요. 그때 달랐던 시간, 상대의 반응, 가능한 자원 중 하나를 찾으면 성격을 바꾸지 않고도 조정할 조건이 보입니다.',
            '입력한 유형과 이번 답이 달라도 둘 중 하나를 틀렸다고 정하지 않습니다. 평소의 선호와 현재 조건이 요구하는 행동을 따로 기록합니다.']),
          'counter':('이번 설명이 맞지 않을 때 확인할 것',[
            f'이번 해석은 직접 고른 “{reason["label"]}”에서 출발했습니다. 최근 장면을 떠올렸을 때 실제 이유와 다르면 무료풀이에서 답을 바꾸면 됩니다.',
            f'먼저 제안한 행동은 “{first_action}”입니다. 이를 해도 막힘이 그대로라면 행동을 더 강하게 반복하기보다 빠진 조건이나 다른 이유가 있는지 확인합니다.',
            situation['stop']]),
          'hindsight':('과거 장면 하나로 다음 선택 점검하기',[
            f'“{situation["label"]}”에 가까웠던 실제 장면 하나를 골라 당시 요청, 내가 한 선택, 이후 결과를 나눠 적습니다. 그런 과거가 있었다고 미리 가정하지 않습니다.',
            f'그때 “{situation["choices"][0]}”와 “{situation["choices"][1]}” 중 어떤 선택이 가능했는지 봅니다. 당시 알 수 없었던 정보를 지금의 나만 아는 상태로 과거의 나를 평가하지 않습니다.',
            f'다음에 바꿔볼 말은 “{situation["words"]}”입니다. 실제 장면의 상대와 조건에 맞게 고치고, 말한 뒤 달라진 행동을 확인합니다.'])}
        title,paragraphs=sections[cid]
        return '<section data-voice-fixed>'+r.section(title,*paragraphs)+'</section>'
    if not selected:
        if cid=='concern_pattern':return render_paid(p,item)
        titles={'concern_pattern':'아직 확인하지 않은 이유를 남겨두고 읽기','axis':'유형보다 직접 확인할 나의 모습','counter':'맞지 않은 설명을 다시 적용하지 않기','hindsight':'과거를 추정하지 않고 비교할 기준'}
        raw=p.packet.get('self_response');rejected=isinstance(raw,dict) and raw.get('id')==item['id'] and (raw.get('answer')=='no' or raw.get('choice')=='neither')
        domain,objects,meaning,decision=DOMAIN[p.packet['concern']]
        mt=item['mbti']['type'] if item.get('mbti') else None
        bodies={
          'concern_pattern':[item['basis'],meaning,
            f'지금 알려준 고민에서 확인할 항목은 {objects}입니다. 어떤 항목이 불편한지에 대한 답 없이 그 원인을 성격으로 정할 수는 없습니다. 같은 고민이라도 필요한 정보가 없는 경우와 원하는 것을 말하기 어려운 경우에는 다음에 이해할 부분이 달라집니다.',decision,
            '이 장을 읽으며 실제 경험과 닮은 부분이 있다면 그 범위까지만 적용할 수 있습니다. 어느 설명도 맞지 않으면 새 이유를 만들어 맞추기보다 판단을 남겨두는 편이 정확합니다.'],
          'axis':[f'MBTI는 {mt}로 알려주셨습니다.' if mt else 'MBTI는 입력하지 않았습니다. 네 글자를 대신 추정하지 않습니다.',
            f'{domain} 앞에서 평소와 다른 모습을 보여도 그것만으로 유형이 틀렸다고 읽지는 않습니다. 평소 편하게 쓰는 방식과 중요한 것이 걸렸을 때 쓰는 방식은 다를 수 있습니다.',
            '사람을 만난 뒤 에너지가 남는지, 생각을 말하기 전에 정리가 필요한지, 이유가 맞아도 마음이 편하지 않은지처럼 실제 경험으로 구분할 수 있습니다. 다만 어떤 쪽이라고 답했는지는 아직 모르므로 특정 반응을 이미 확인한 사실처럼 설명하지 않습니다.',
            '유형과 맞는 기억만 골라 나를 설명하면 다른 관계에서 편했던 모습은 빠질 수 있습니다. 평소의 나와 다른 모습이 나오는 때를 함께 알아보는 것이 유형을 더 정확하게 쓰는 방법입니다.'],
          'counter':[f'{domain}에 대한 첫 해석이 맞지 않는다면 그 동기를 전제로 한 조언도 멈춥니다. 사주에 나온 역할이 있다는 사실과 현재 행동의 이유가 같다는 주장은 별개입니다.',
            '설명을 바꿀 때에는 부족한 정보부터 구분할 수 있습니다. 행동 자체가 다른지, 행동은 비슷하지만 이유가 다른지, 특정 상황에서만 해당하는지를 나누면 처음의 설명 전체를 억지로 유지할 필요가 없습니다.',
            f'현재 고민에는 {objects}처럼 실제 확인할 부분도 있습니다. 그 조건이 아직 정해지지 않았는데 마음을 고치면 해결된다고 읽지 않습니다. 상대나 환경의 답이 필요한 곳은 내 성격의 빈칸으로 채우지 않습니다.',
            '다른 설명을 계속 덧붙여 어느 말이든 맞게 만드는 것은 자기이해가 아닙니다. 직접 확인한 것과 모르는 것을 분리하고, 다음에 다른 정보를 알게 되면 그 부분부터 수정할 수 있습니다.'],
          'hindsight':['과거의 사건이나 관계는 입력받지 않았습니다. 사주나 MBTI를 근거로 어린 시절에 어떤 일을 겪었거나 특정한 상처가 있다고 지어내지 않습니다.',
            f'{domain}에서 스스로 떠오르는 경험이 있다면, 당시 원하는 것과 지금 원하는 것이 같은지부터 비교할 수 있습니다. 같은 행동을 했다는 사실만으로 같은 이유였다고 정할 수는 없습니다.',
            '이전 선택을 평가할 때 그때 알 수 있었던 정보와 나중에야 알게 된 결과를 구분합니다. 지금의 결과만으로 당시의 나를 무능하거나 어리석었다고 정하면, 그 상황에서 지키려던 것은 설명에서 빠집니다.',
            '잘됐던 경험에서는 어떤 도움과 여유가 있었는지도 함께 볼 수 있습니다. 불편했던 순간만으로 나를 설명하지 않아야 잘 맞는 조건을 다시 알아볼 수 있습니다. 떠오르는 경험이 없다면 이 질문은 답을 채우지 않고 남겨두어도 됩니다.'],
        }
        return '<section data-voice-fixed>'+r.section(titles[cid],
            '앞에서 제안한 행동이나 이유가 맞지 않는다는 답을 우선합니다. 그 동기를 바탕으로 한 기존 해석은 이 장에서도 다시 적용하지 않습니다.' if rejected else
            '아직 두 이유 중 하나를 확인하지 않았습니다. 어떤 속마음이 원인이라고 정하지 않고, 지금까지 알려준 사주와 고민의 범위에서 비교할 부분을 남깁니다.',
            *bodies[cid])+'</section>'
    if cid=='concern_pattern':return render_main(p,item,selected)
    from .self_recognition import selected as recognized,paid_sections as observed_sections
    observed=recognized(item,selected)
    if observed and selected['recognition']['outcome']!='unknown':
        _,panels,_=observed_sections(p,item,selected)
        if cid=='axis':
            title='유형보다 직접 확인한 반응을 우선해서 읽기'
            ps=observed['chapters']['mbti']+[item['basis'],observed['insight']]
        elif cid=='hindsight':
            title='내가 알려준 경험에서 다음에도 남길 조건'
            ps=[observed['summary'],observed['insight'],
                '여기서 확인한 것은 방금 답한 한 종류의 장면입니다. 어린 시절이나 다른 관계에서도 같은 일을 겪었다고 넓히지 않습니다. 편했던 경험과 불편했던 경험을 모두 남겨야 하나의 성격으로 과거를 다시 쓰지 않을 수 있습니다.',observed['action']]
        else:
            title='확인한 반응과 다음 경험이 달라질 때'
            ps=[observed['summary']]+next(ps for title,ps in panels if title=='다음 장면에서 내 판단을 바꿀 기준')
        return '<section data-self-observed="'+selected['recognition']['outcome']+'" data-voice-fixed>'+r.section(title,*ps)+'</section>'
    from .personal_portrait import select
    from .self_knowledge_branches import CRITERIA
    q=select(p);ix=0 if selected['choice']=='a' else 1
    if (q.primary,q.secondary) not in CRITERIA:return render_main(p,item,selected)
    criterion=CRITERIA[(q.primary,q.secondary)][ix];label=item['depth']['options'][ix]['label']
    domain,objects,meaning,decision=DOMAIN[p.packet['concern']]
    mt=item['mbti']['type'] if item.get('mbti') else None
    if cid=='axis':
        ps=[f'입력한 {mt}는 평소 내가 편하다고 느끼는 방식에 관한 단서입니다. 이번에 고른 “{label}”는 현재 반응에 대해 더 구체적으로 알려준 정보입니다. 두 정보가 다를 때에는 유형을 근거로 답을 뒤집지 않습니다.',
            f'{domain} 앞에서 평소와 다른 모습을 보일 수 있습니다. “{criterion}”에 신경 쓰느라 평소보다 말을 길게 하거나 결정을 늦췄다면, 그 차이는 유형이 틀렸다는 증거보다 그 순간의 중요도를 드러낼 수 있습니다.',
            ('혼자 정리한 뒤 말하는 I 선호라면 결론이 나오기 전의 시간이 상대에게는 보이지 않을 수 있습니다. 같은 고민을 여러 번 떠올렸는데 상대는 처음 듣는 이야기라면, 마음의 크기보다 알고 있는 정보의 차이부터 설명할 수 있습니다.' if mt and mt[0]=='I' else
             '대화하며 정리하는 E 선호라면 먼저 꺼낸 말과 마지막 판단이 다를 수 있습니다. 상대에게 결론을 바꾼 이유까지 전하면 함께 생각하는 과정이 변덕으로만 읽히지 않습니다.'),
            ('N 선호가 실제로 맞는다면 눈앞의 일에서 앞으로의 의미를 읽는 힘이 있습니다. 다만 이번 한 번의 반응과 앞으로 늘 그럴 것이라는 예상은 서로 다른 정보입니다.' if mt and mt[1]=='N' else
             'S 선호가 실제로 맞는다면 좋은 설명보다 확인한 변화가 더 믿을 만하게 느껴질 수 있습니다. 작은 변화 하나를 알아보는 힘을, 반대로 한 번의 불편을 모든 경우로 넓히지 않는 데도 쓸 수 있습니다.'),
            ('T 선호로 이유를 명확히 말해도 그 선택이 편하기까지 한 것은 아닙니다. 납득한 나와 지친 나를 함께 설명할 수 있어야 판단력으로 내 부담을 지워버리지 않습니다.' if mt and mt[2]=='T' else
             'F 선호로 상대를 배려해도 내 필요가 저절로 전달되지는 않습니다. 말투는 부드럽게 유지하면서 원하는 내용은 줄이지 않을 때, 이해심과 내 선택을 함께 남길 수 있습니다.'),
            ('J 선호가 있어도 새 사실이 생긴 뒤 계획을 고치는 것은 책임을 버리는 행동과 다릅니다. 처음의 계획이 지키려던 목적을 이어가는 수정인지가 중요합니다.' if mt and mt[3]=='J' else
             'P 선호로 방법을 열어두어도 계속 감당할 수 있는 양에는 끝이 있습니다. 조정에 동의한 범위와 아직 동의하지 않은 추가 부담을 따로 전할 수 있습니다.')]
        title='평소의 나와 중요한 것이 걸렸을 때의 나'
    elif cid=='hindsight':
        title='과거의 나를 잘못된 사람으로 만들지 않는 비교'
        ps=[f'과거의 구체적인 사건은 입력받지 않았습니다. 이번에 확인한 “{label}”를 근거로 어린 시절이나 이전 관계를 지어내지 않습니다. 다만 스스로 떠오르는 경험이 있다면 지금과 같은 이유였는지 비교할 수 있습니다.',
            f'{domain}에서 전에 잘됐던 선택이 지금도 그대로 맞는지는, 당시의 {r.particle(objects,("이","가"))} 지금도 같은지에 달려 있습니다. 예전 방식이 통하지 않는다고 그때의 선택까지 틀린 것은 아닙니다.',
            f'당시에는 “{criterion}”에 어떤 답을 했을지 떠올려봅니다. 같은 답이었다면 환경이 달라진 부분을, 다른 답이었다면 지키고 싶은 것이 달라진 부분을 먼저 읽습니다. 결과만 비교하면 내가 배운 것을 놓치기 쉽습니다.',
            '지금 알게 된 사실을 과거의 나도 알았어야 한다고 평가하면 어떤 선택도 충분하지 않습니다. 그때 확인할 수 있었던 정보로 한 판단과 나중에 밝혀진 결과를 따로 놓을 때, 후회 안에서도 남길 경험을 찾을 수 있습니다.',
            '잘된 경험에서도 이유를 찾을 수 있습니다. 어떤 사람과 어떤 역할에서는 같은 반응이 부담 없이 쓰였는지 알면, 나를 전부 바꾸기보다 잘 맞았던 조건을 알아보게 됩니다. 떠오르는 경험이 없으면 답을 억지로 만들지 않아도 됩니다.']
    else:
        title='해봤는데도 마음이 남을 때 바꿔 읽을 부분'
        ps=[f'이번 답은 “{label}”였습니다. 그것이 실제로 달라졌는지 확인하지 않고 마음이 여전하다는 이유만으로 다른 숨은 동기를 붙이지 않습니다. 처음 해석을 지키기보다 새로 확인된 사실에 맞춰 바꾸어 읽습니다.',
            f'먼저 “{criterion}”에 관한 조건이 실제로 바뀌었는지 봅니다. 말로 합의한 것과 일상에서 지켜진 것이 다르다면, 내 반응이 남는 이유를 내 문제로만 좁힐 수 없습니다.',
            f'다음으로 {domain}에서 내가 조정할 부분과 다른 사람의 답이 필요한 부분이 섞이지 않았는지 봅니다. 아직 상대의 선택이 남았다면 기다리는 시간 자체가 내 설명 실패를 뜻하지는 않습니다.',decision,
            '조건이 실제로 달라졌는데도 예전과 같은 마음이 남는다면 그때는 남은 이유를 새로 살필 수 있습니다. 처음 답을 거짓으로 만들거나 불안을 성격으로 확정할 필요는 없습니다. 상황이 바뀐 뒤의 답도 새 정보입니다.',
            '반대로 해석이 처음부터 맞지 않았다면 적용을 멈추는 것이 맞습니다. 이 풀이가 옳다는 것을 증명하려고 내 경험을 고르거나 상대의 뜻을 추측하지 않습니다. 다른 경험이 더 많다면 그 차이가 해석보다 우선합니다.']
    return '<section data-voice-fixed data-confirmed-answer="'+selected['choice']+'">'+r.section(title,*ps)+'</section>'
