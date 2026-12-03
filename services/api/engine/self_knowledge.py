"""Natal interpretations offered for reflection, never observations of a user's life."""
from hashlib import sha256
from html import escape
import json
from . import rule_reading as r
from . import personal_portrait as portrait

# Ordered roles matter: the first is the starting habit; the second complicates it.
# headline, hidden concern, recurring response, question that can disconfirm it
PAIRS = {
 ('비겁','식상'):('남에게 맡겨도, 내 마음에서는 아직 끝난 일이 아니지요', '내 손을 떠나면 내가 생각한 만큼 잘되지 않을까 신경 쓰는 쪽으로 읽습니다.', '맡길 때는 쉬고 싶다가도, 다른 방식으로 진행되는 것을 보면 다시 손대고 싶어지는지 보세요.', '결과만 괜찮다면 다른 사람이 나와 다르게 해도 편안한가요?'),
 ('비겁','재성'):('좋은 조건이어도, 내 뜻대로 할 수 없으면 마음이 식는 편이지요', '얻는 것이 많아도 내 선택을 남에게 맡기는 느낌이 들면 망설이는 쪽으로 읽습니다.', '처음에는 조건을 보고 끌리지만, 나중에는 얼마나 내 방식대로 할 수 있는지를 더 오래 생각하는지 보세요.', '조건이 충분히 좋다면 방법은 상대에게 맡겨도 괜찮은가요?'),
 ('비겁','관성'):('내가 고른 일이라서, 싫어져도 쉽게 말을 바꾸지 못하지요', '마음이 달라졌다는 사실보다 내가 한 말을 뒤집는 사람이 되는 것이 더 불편할 수 있습니다.', '처음에는 내 뜻으로 선택했는데, 나중에는 이미 그러겠다고 했다는 이유로 계속하는지 보세요.', '내가 정한 일이어도 맞지 않으면 큰 자책 없이 바꿀 수 있나요?'),
 ('비겁','인성'):('설명을 듣고 싶지만, 마지막 판단은 내가 하고 싶지요', '도움을 받고 싶은 마음과 남이 대신 정해주지는 않았으면 하는 마음을 함께 읽습니다.', '설명은 충분히 들었는데도 그 답을 그대로 따르는 순간 다시 마음이 걸리는지 보세요.', '충분히 납득했다면 다른 사람이 결정을 내려줘도 편안한가요?'),
 ('식상','비겁'):('처음에는 도와주려 했는데, 나중에는 내가 더 신경 쓰지요', '내 손이 닿은 일은 잘 마무리돼야 마음이 놓이는 쪽으로 읽습니다.', '상대가 괜찮다고 해도 내가 아쉬워서 계속 고치고, 멈춘 뒤에도 결과를 확인하고 싶어지는지 보세요.', '내가 도운 일이어도 상대에게 넘기면 더는 신경 쓰이지 않나요?'),
 ('식상','재성'):('알아달라고 말하기보다, 조금 더 잘해주는 쪽이지요', '내가 바라는 것을 직접 말하면 정성이 계산처럼 보일까 신경 쓰는 마음을 읽습니다.', '상대가 알아주지 않으면 서운하다가도, 아직 충분히 하지 않았나 싶어 내 수고를 더하는지 보세요.', '원하는 반응이나 대가를 망설임 없이 먼저 말할 수 있나요?'),
 ('식상','관성'):('바로 말하지 않다가, 말할 때는 설명이 길어지지요', '불편한 점을 고치고 싶지만 괜히 까다로운 사람이 되고 싶지는 않은 마음을 함께 읽습니다.', '작은 불편은 넘기다가 더는 못 넘기겠을 때 이유를 한꺼번에 설명하는지 보세요.', '사소하게 불편한 것도 쌓아두지 않고 짧게 말하는 편인가요?'),
 ('식상','인성'):('잘해놓고도, 보여주기 직전에 부족한 곳부터 보이지요', '내놓고 싶은 마음과 준비가 덜 된 나를 보이고 싶지 않은 마음을 함께 읽습니다.', '끝냈다고 생각한 뒤 다시 읽고, 다시 읽다 고칠 곳을 찾아 끝내는 순간을 미루는지 보세요.', '덜 완성된 모습도 다른 사람에게 부담 없이 보여줄 수 있나요?'),
 ('재성','비겁'):('내가 챙기면 안심되지만, 늘 내가 챙기는 건 싫지요', '손해를 놓치고 싶지 않은 마음과 내 시간까지 전부 내주고 싶지 않은 마음을 함께 읽습니다.', '남에게 맡기면 마음이 놓이지 않아 직접 확인하고, 직접 확인하다 보면 왜 나만 챙기나 서운해지는지 보세요.', '작은 차이가 있어도 맡긴 사람의 방식을 편하게 받아들이나요?'),
 ('재성','식상'):('도와주려고 답을 찾는데, 가끔은 내 마음이 먼저 바빠지지요', '상대가 힘들 때 듣고 있는 것만으로는 충분히 돕지 못한 것처럼 느끼는 쪽으로 읽습니다.', '상대가 답을 원한다고 확인하기 전에 방법부터 떠올리고, 반응이 없으면 다른 답을 더 찾는지 보세요.', '해결하지 못해도 곁에서 듣는 것만으로 충분하다고 느끼나요?'),
 ('재성','관성'):('처음 받은 것이 마음에 남아, 나중에 힘들다는 말을 미루지요', '내가 얻은 것이 있으면 그만큼 끝까지 해줘야 한다는 마음을 읽습니다.', '지금 부담이 커졌어도 처음의 고마움을 떠올리며 내가 너무 많이 바라는 건가 되묻는지 보세요.', '고마운 상대에게도 지금 어려운 점은 편하게 말할 수 있나요?'),
 ('재성','인성'):('결정을 못 해서라기보다, 놓친 것이 있을까 마음이 남지요', '좋은 선택을 하고 싶은 마음이 선택 뒤의 후회까지 미리 막고 싶어지는 쪽으로 읽습니다.', '비교를 끝냈다가도 새 설명 하나를 보면 다시 처음부터 확인하고 싶어지는지 보세요.', '중요한 것을 확인했다면 모르는 부분이 조금 남아도 결정하나요?'),
 ('관성','비겁'):('내 잘못이 아니어도, 내가 해결해야 마음이 놓이지요', '내가 맡은 일이라면 내 힘으로 마무리해야 한다는 마음을 읽습니다.', '내가 바꿀 수 없는 이유를 알면서도, 내가 조금 더 하면 달라지지 않을까 스스로를 밀어붙이는지 보세요.', '내가 바꿀 수 없는 문제는 내 책임과 분리할 수 있나요?'),
 ('관성','식상'):('힘든 줄 알면서도, 빈자리가 보이면 몸이 먼저 움직이지요', '누군가 하지 않으면 일이 멈춘다는 생각이 내 여유를 확인하는 것보다 먼저 드는 쪽으로 읽습니다.', '먼저 처리한 뒤 지쳤다는 것을 느끼고, 다음에는 안 그래야지 하면서도 빈틈을 보면 다시 움직이는지 보세요.', '내가 할 수 있어도 다른 사람이 맡을 때까지 기다릴 수 있나요?'),
 ('관성','재성'):('내 몫을 말하는 순간, 내가 계산적인 사람 같아 망설이지요', '성실하게 해낸 나와 원하는 것을 요구하는 나를 서로 다른 사람처럼 느끼는 마음을 읽습니다.', '먼저 잘하면 알아주겠지 생각하다가, 뒤늦게 말하려니 이제 와서 따지는 것 같아 다시 미루는지 보세요.', '맡은 일을 잘하는 것과 내 몫을 말하는 것이 함께 가능하다고 느끼나요?'),
 ('관성','인성'):('거절한 말보다, 그 뒤 상대의 표정이 더 오래 남지요', '상대가 곤란해진 이유를 이해하면 내가 불편했던 마음은 뒤로 밀리는 쪽으로 읽습니다.', '싫다는 말을 했어도 상대가 서운해하면 내가 너무했나 되짚고, 결국 괜찮다고 말을 바꾸고 싶어지는지 보세요.', '상대가 아쉬워해도 내가 거절한 이유를 지킬 수 있나요?'),
 ('인성','비겁'):('오래 생각한 답일수록, 다른 말을 들으면 더 설명하고 싶지요', '내 판단이 틀렸다는 말이 그동안 들인 생각까지 부정하는 것처럼 느껴질 수 있습니다.', '새 사실을 보면서도 우선 원래 생각이 맞는 이유를 찾고 있는지 보세요.', '새 사실이 나오면 오래 준비한 생각도 편하게 고칠 수 있나요?'),
 ('인성','식상'):('해보고 싶은데, 질문을 받으면 막힐까 먼저 걱정하지요', '직접 해보고 싶은 마음보다 충분히 모르는 채 나서는 모습이 더 신경 쓰이는 쪽으로 읽습니다.', '한 가지만 더 알면 시작할 것 같아 준비하지만, 새로 배울수록 모르는 것도 더 보여 다시 미루는지 보세요.', '모르는 것은 해보며 배워도 된다고 느끼는 편인가요?'),
 ('인성','재성'):('지금 마음이 떠나도, 들인 정성 때문에 쉽게 놓지 못하지요', '앞으로 원하는 것과 지금까지 애쓴 것이 아깝다는 마음을 함께 읽습니다.', '처음이라면 고르지 않을 일도 여기까지 했다는 이유로 조금만 더 이어가는지 보세요.', '이미 들인 시간과 상관없이 지금 원하는 쪽을 고를 수 있나요?'),
 ('인성','관성'):('원하는 길이 달라져도, 그만두면 실패한 것 같지요', '방법을 바꾸는 것과 그동안의 노력을 버리는 것을 가깝게 느끼는 쪽으로 읽습니다.', '처음 원했던 이유보다 정해둔 다음 단계를 마치는 일이 더 중요해졌는지 보세요.', '목표가 바뀌었다면 계획을 바꾸는 것도 자연스럽다고 느끼나요?'),
}

OUTER = {
 '비겁':('스스로 판단하는 사람', '자기 생각이 분명하고 쉽게 휘둘리지 않는 모습이 먼저 보일 수 있습니다. 그래서 주변은 혼자서도 괜찮은 사람으로 받아들일 수 있습니다.', '내가 고를 수 있다는 느낌'),
 '식상':('표현하고 챙겨주는 사람', '생각을 말하거나 직접 손을 보태는 모습이 먼저 보일 수 있습니다. 그래서 주변은 당신이 이미 충분히 자신 있거나 여유 있다고 생각할 수 있습니다.', '내가 한 것이 제대로 전해졌다는 느낌'),
 '재성':('현실을 놓치지 않는 사람', '무엇이 필요하고 무엇이 남는지 살피는 모습이 먼저 보일 수 있습니다. 그래서 주변은 감정보다 결과를 중요하게 여기는 사람으로 받아들일 수 있습니다.', '내가 쓴 마음과 시간이 헛되지 않았다는 느낌'),
 '관성':('믿고 맡길 수 있는 사람', '맡은 일을 끝내고 약속을 지키는 모습이 먼저 보일 수 있습니다. 그래서 주변은 당신이 부담스러워도 충분히 감당할 수 있다고 생각할 수 있습니다.', '내가 믿음을 저버리지 않았다는 느낌'),
 '인성':('생각하고 이해하는 사람', '먼저 듣고 이유를 살피는 모습이 먼저 보일 수 있습니다. 그래서 주변은 당신이 동의했거나 이미 마음을 정리했다고 받아들일 수 있습니다.', '내가 충분히 이해하고 있다는 느낌'),
}

ANGLES = {
 'money':('돈 앞에서 드러나는 나', '더 많은 돈 자체가 중요한지, 내 마음대로 고를 여유가 중요한지, 인정받았다는 느낌이 중요한지 돌아보세요. 같은 금액도 내게 어떤 의미인지에 따라 마음은 달라집니다.'),
 'work':('일과 평가 앞에서 드러나는 나', '남이 내 결과를 아쉬워할 때, 결과가 부족한 것이 신경 쓰이나요, 나를 부족한 사람으로 볼까 신경 쓰이나요? 두 마음이 꼭 같지는 않습니다.'),
 'love':('가까워질수록 드러나는 나', '상대에게 바라는 것이 생길 때 솔직히 말하고 싶은 마음과, 말하지 않아도 알아줬으면 하는 마음 중 어느 쪽이 더 큰지 돌아보세요.'),
 'people':('사람들 사이에서 드러나는 나', '함께 있는 동안 괜찮았던 것과, 혼자 돌아온 뒤에도 마음이 편한 것이 같은지 돌아보세요. 잘 어울린다는 사실만으로 내가 편했다는 뜻은 아닙니다.'),
 'dir':('선택 앞에서 드러나는 나', '내가 정말 원해서 고르는지, 잘할 수 있어 익숙해서 고르는지, 남에게 설명하기 쉬워서 고르는지 돌아보세요. 세 이유는 서로 다를 수 있습니다.'),
 'health':('쉴 때 드러나는 나', '아무것도 하지 않을 때 마음도 쉬는지, 해야 할 일을 안 하는 것 같아 마음이 바빠지는지 돌아보세요. 몸의 증상이나 원인을 판단하는 설명은 아닙니다.'),
}

def build(p):
    if r.boundary_action(p) or p.decision=='withdrawn':return None
    q=portrait.select(p)
    title,outer,value=OUTER[q.primary]
    pair=PAIRS.get((q.primary,q.secondary))
    if pair:
        headline,inner,loop,question=pair
    else:
        headline=title+'으로 보이는 나, 속마음도 늘 같을까요?'
        inner=value+'을 중요하게 여기는 쪽으로 읽습니다.'
        loop='주변에서 기대하는 모습과 실제로 내가 원하는 모습이 같은지 돌아보세요. 이 계산에서 뚜렷하지 않은 두 번째 성향을 억지로 덧붙이지 않습니다.'
        question='이 모습이 자연스러운가요, 필요할 때만 이렇게 행동하나요?'
    identity=sha256(('self-v1|'+portrait.readable_basis(p,q)+'|'+headline).encode()).hexdigest()[:20]
    angle,reflection=ANGLES.get(p.packet['concern'],ANGLES['dir'])
    from .self_knowledge_depth import build as depth_reading
    depth=depth_reading((q.primary,q.secondary))
    from .self_knowledge_story import build as story
    from .self_knowledge_mbti import build as mbti,periods
    item=dict(id=identity,headline=headline,outer_title=title,outer=outer,inner=inner,loop=loop,question=question,value=value,
        angle=angle,reflection=reflection,depth=depth,basis=portrait.readable_basis(p,q),evidence_ids=list(q.evidence_ids),
        summary='나는 '+value+'을 중요하게 여기는지 돌아보고 있습니다.',
        caveat='이 모습이 편하고 부담도 없다면 문제가 아닙니다. 반대되는 경험이 더 많다면 이 설명을 내 성향으로 받아들이지 않아도 됩니다.')
    from .self_opening import build as opening
    item['opening']=opening(p,q,item)
    if item['opening']:
        # A fit answer to the retired headline must not endorse a new scene.
        item['id']=sha256(('self-opening-v1|'+identity+'|'+json.dumps(item['opening']['key'],ensure_ascii=False)).encode()).hexdigest()[:20]
    item.update(story=story((q.primary,q.secondary)),periods=periods(p))
    item['inputs']=[p.facts[key]['value']['answer'] for key in p.packet['user_disclosure_ids'] if key in p.facts]
    item['mbti']=mbti(p.packet.get('self_mbti'),item)
    from .self_knowledge_narrative import build as narrative,enrich_periods
    item['narrative']=narrative(p,q,item)
    from .self_knowledge_application import build as application
    item['application']=application(p,q,item)
    from .self_recognition import build as recognition
    item['recognition']=recognition(p,q,item)
    from .self_current_problem import spec
    item['problem']=spec(p,item)
    enrich_periods(p,item)
    return item

def attributes(item,*,include_narrative=True):
    attrs=' '.join('data-self-'+key+'="'+escape(item[key],quote=True)+'"' for key in ('id','headline','summary','question'))
    payload={k:item[k] for k in ('opening','outer','inner','loop','value','depth','basis','angle','reflection','story','periods','mbti','inputs','narrative','application','recognition','problem')}
    if not include_narrative:
        payload.pop('narrative',None)
        payload.pop('recognition',None)
    return attrs+' data-self-reading="'+escape(json.dumps(payload,ensure_ascii=False),quote=True)+'"'
