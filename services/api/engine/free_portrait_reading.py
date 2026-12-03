"""A free self-portrait, with space for experiences that contradict the reading."""
from html import escape
from . import rule_reading as r
from . import personal_portrait as portrait
from .self_knowledge import build, attributes

def render(p):
    item=build(p)
    if not item:return portrait.render(p)
    body='<div class="free-portrait-reading personal-portrait" data-self-story="whole-v1" data-personal-portrait="self-knowledge-v1" '+attributes(item)+'>'
    from .self_current_problem import clean,render_free
    if clean(p,item):return body+render_free(p,item)+'</div>'
    raw=p.packet.get('self_response') or {}
    if not isinstance(raw,dict):raw={}
    if item.get('opening') and raw.get('id')==item['id'] and raw.get('answer')=='no' and not raw.get('choice'):
        return body+'<section id="free-reading-reason">'+r.section('맞지 않았던 사주 관점은 제외했습니다','직접 겪는 상황과 이유에서 다시 시작할 수 있습니다.')+'</section><section id="free-reading-choice">'+r.section(item['problem']['question'],*[o['label'] for o in item['problem']['options']])+'</section></div>'
    if not raw.get('choice') and not raw.get('recognition') and raw.get('answer')!='no':
        opening=item.get('opening')
        body+='<section id="free-reading-reason">'+(r.section(opening['headline'],opening['scene'],opening['action'],opening['scope']) if opening else r.section(item['headline'],item['inner'],item['depth']['insight']))+'</section>'
        body+='<section id="free-reading-choice">'+r.section(item['problem']['question'],*[o['label'] for o in item['problem']['options']])+'</section>'
        body+='<details class="portrait-basis"><summary>사주에서 제안한 모습과 근거</summary>'+r.section('이 해석을 고른 근거',opening['basis'] if opening else item['basis'],item['caveat'])+'</details>'
        if not p.facts['chart.scope']['value']['hour_known']:body+='<p>태어난 시간을 몰라 시주는 제외했습니다.</p>'
        return body+'</div>'
    from .self_knowledge_narrative import answer,SCOPE
    from .self_recognition import selected
    response=answer(p,item)
    observed=selected(item,response)
    if observed:
        # The server-rendered/free-export view must not restore an earlier motive.
        body+='<section data-voice-fixed data-observed-reading="'+response['recognition']['outcome']+'">'
        body+='<section id="free-reading-reason">'+r.section(observed['headline'],*observed['chapters']['value'])+'</section>'
        if response.get('context'):body+=r.section('내가 알려준 상황 안에서 읽기',SCOPE[response['context']])
        for key in ('loop','relationship','strength','mbti'):
            body+=r.section(item['narrative']['titles'][key],*observed['chapters'][key])
        body+='<section id="free-reading-choice">'+r.section('다음에 구분할 질문',observed['question'])+'</section>'
        body+='<section id="free-reading-exception">'+r.section('다른 경험이 있다면 해석도 달라집니다','이번 답은 이 장면에서의 반응입니다. 다른 때에 반대 반응이 나왔다면 그 경험도 남겨주세요. 처음 해석에 맞추어 답을 고를 필요는 없습니다.')+'</section>'
        for period in item['periods']:body+=r.section(period['label']+' · '+period['span'],*period['paragraphs'])
        body+='<details class="portrait-basis"><summary>사주에서 읽은 근거</summary>'+r.section('계산한 배치와 직접 확인한 경험의 구분',item['basis'])+'</details>'
        return body+'</section></div>'
    body+='<p class="portrait-overline">풍운도령 · 나를 이해하는 풀이</p><h2 class="portrait-verdict">'+escape(item['headline'])+'</h2>'
    body+='<p class="portrait-scope">사주에서 읽은 해석과 내가 실제로 아는 나를 비교해보세요. 맞는 모습도, 다른 모습도 내 기록에 남길 수 있습니다.</p>'
    body+='<nav class="free-answer-index" aria-label="나를 알아가는 순서"><a href="#free-reading-reason">겉모습과 속마음</a><a href="#free-reading-choice">반복되는 나</a><a href="#free-reading-exception">다른 모습의 나</a></nav>'
    body+='<section id="free-reading-reason" tabindex="-1">'+r.section(item['depth']['title'],item['depth']['insight'])
    body+=r.section('남에게 보이는 모습과 내 마음의 차이',item['outer'])
    body+=r.section('내가 원하는 것은 무엇일까요?',item['value']+'이 나에게 얼마나 중요한지 생각해보세요. 다른 사람이 기대하는 모습과 내가 편안한 모습은 다를 수 있습니다.')
    body+='</section><section id="free-reading-choice" tabindex="-1">'+r.section('비슷한 마음으로 돌아가는 순간',item['loop'])
    body+=r.section(item['depth']['question'])
    for option in item['depth']['options']:body+=r.section('이 이유가 가깝다면 · '+option['label'],option['text'])
    body+=r.section('성격과 지금의 사정을 나눠보세요','어디서나 이런 마음이 드는지, 특정 사람 앞에서만 그런지 떠올려보세요. 특정 상황에서만 나타난다면 나의 고정된 성격으로 묶기보다, 그 관계나 환경에서 무엇이 달라지는지 보는 편이 맞습니다.')
    body+='</section><section id="free-reading-exception" tabindex="-1">'+r.section('이 질문에서는 다른 답이 나올 수도 있습니다',item['question'])
    body+=r.section('맞지 않는 부분까지 알아야 내 모습입니다',item['caveat'])
    body+=r.section('내 말로 남기면 더 분명해집니다','“나는 늘 이런 사람”이라고 끝내기보다 “나는 누구와 있을 때 이런 마음이 든다”라고 적어보세요. 떠오르는 경험이 없다면 비워둬도 됩니다. 해석에 맞추려고 기억을 만들 필요는 없습니다.')
    body+='<a class="free-practice-link" href="#self-knowledge-note">내가 확인한 내 모습 남기기 · 무료</a></section>'
    for key,label in item['narrative']['titles'].items():
        body+=r.section(label)
        for option in item['depth']['options']:body+=r.section('“'+option['label']+'”가 가깝다면',*item['narrative']['branches'][option['id']][key])
    for disclosed in item['narrative']['disclosures']:body+=r.section(disclosed['label'],disclosed['text'])
    for period in item['periods']:body+=r.section(period['label']+' · '+period['span']+' · '+period['title'],*period['paragraphs'])
    body+='<details class="portrait-basis"><summary>이 해석을 고른 사주 근거</summary>'+r.section('계산한 내용과 해석의 구분',item['basis'])
    if not p.facts['chart.scope']['value']['hour_known']:body+='<p>태어난 시간을 몰라 시주는 제외했습니다.</p>'
    body+='<p>사주 해석은 성격 검사나 실제 경험을 확인한 결과가 아닙니다. 내가 경험한 모습이 다르다면 그 경험을 우선합니다.</p></details>'
    return body+'</div>'
