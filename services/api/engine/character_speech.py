"""Concrete words first, character address and register last.

The shared dictionary contains only public dialogue, not interpretation banks.
User quotations, names, HTML attributes and calculation identifiers are protected.
"""
import json,re
from pathlib import Path
from html.parser import HTMLParser
from . import voice,lens
from .plain_reading import html as plain_html

DATA=json.loads((Path(__file__).resolve().parents[3]/'seed/character-speech.json').read_text(encoding='utf-8'))
VERSION=DATA['version']
ENDS=sorted(DATA['endings'].items(),key=lambda r:len(r[0]),reverse=True)
PATTERN=re.compile('(?:'+'|'.join(re.escape(k) for k,_ in ENDS)+r')(?=$|[^가-힣])')
QUOTES=re.compile(r'(“[^”]*”|「[^」]*」|‘[^’]*’|"[^"]*")')
CONCRETE=sorted(DATA['concrete'].items(),key=lambda r:len(r[0]),reverse=True)
QUESTION_ENDINGS={
 'banmal':{'보겠지?':'볼까?','하겠지?':'할까?','되겠지?':'될까?','했지?':'했어?',
           '있지?':'있어?','없지?':'없어?','남지?':'남아?','맞지?':'맞아?','같지?':'같아?','않지?':'않아?'},
 'haeyo':{'보겠나요?':'볼까요?','하겠나요?':'할까요?','되겠나요?':'될까요?'},
 'hapsyo':{'보겠습니까?':'보시겠습니까?','하겠습니까?':'하시겠습니까?'},
}

def canonical(value):
    for before,after in CONCRETE:
        value=value.replace(before,after)
    value=PATTERN.sub(lambda m:DATA['endings'][m.group()],value)
    def asking(m):
        stem=m[1];closed=(ord(stem[-1])-0xAC00)%28
        return stem+('소' if closed else '오')
    return re.sub(r'([가-힣]+)나요(?=[?]|$)',asking,value)

def symbols(value):
    for old,new in sorted(DATA['symbols'].items(),key=lambda row:len(row[0]),reverse=True):
        value=re.sub(r'(?<![가-힣])'+re.escape(old)+r'(가|는|를|와)?(?=$|[^가-힣]|[은이가을를과와의에도])',
                     lambda m:new+{'가':'이','는':'은','를':'을','와':'과'}.get(m[1],m[1] or ''),value)
    return value

def dialogue(lens_id,kind):
    return DATA['characters'].get(lens_id,DATA['characters']['pungun'])[kind]

def focus(ctx):
    from .reading_intent import orientation,closing
    return closing(ctx) if ctx.revised else orientation(ctx)

class Reader(HTMLParser):
    def __init__(self,lens_id,name,sex):
        super().__init__(convert_charrefs=False)
        self.out=[];self.stack=[];self.tone=lens.view(lens_id)['voice']
        self.you=lens.you_of(lens_id,name,sex);self.name=name
    def handle_starttag(self,tag,attrs):
        self.out.append(self.get_starttag_text())
        if tag not in {'br','hr','img','input','source','wbr'}:self.stack.append(tag)
    def handle_endtag(self,tag):
        self.out.append('</'+tag+'>')
        if tag in self.stack:self.stack=self.stack[:len(self.stack)-1-self.stack[::-1].index(tag)]
    def handle_startendtag(self,tag,attrs):self.out.append(self.get_starttag_text())
    def handle_data(self,data):
        if any(t in {'code','pre','q','script','style'} for t in self.stack):self.out.append(data);return
        def speak(piece):
            if self.name and self.name in piece:return self.name.join(speak(p) for p in piece.split(self.name))
            value=canonical(piece)
            # Plain utility prose used 당신; put back the canonical address before
            # applying the selected character's name and particle rules.
            value=re.sub(r'(?<![가-힣])(?:당신|자네|너|그쪽|손님|아저씨|아주머니)(가|는|를|와|이|은|을|과|의|에게|도)?(?=$|[^가-힣])',
                         lambda m:'그대'+{'이':'가','은':'는','을':'를','과':'와'}.get(m[1],m[1] or ''),value)
            value=re.sub(r'(?<![가-힣])네가(?=$|[^가-힣])','그대가',value)
            value=voice.address(voice.speak(value,self.tone),self.you)
            for before,after in QUESTION_ENDINGS.get(self.tone,{}).items():value=value.replace(before,after)
            return value
        self.out.append(''.join(p if i%2 else speak(p) for i,p in enumerate(QUOTES.split(data))))
    def handle_entityref(self,name):self.out.append('&'+name+';')
    def handle_charref(self,name):self.out.append('&#'+name+';')
    def handle_comment(self,data):self.out.append('<!--'+data+'-->')

def render(value,lens_id='pungun',concern=None,sex=None,name=''):
    if not value:return value
    # These self-reflection blocks have an authored, consistent reading voice.
    if 'data-self-id="' in value:return value
    # Preserve quoted answers before the plain-language pass too.
    protected={}
    def protect(m):
        key='\ue000'+str(len(protected))+'\ue001';protected[key]=m.group();return key
    value=QUOTES.sub(protect,value)
    # Traditional combination names are explained before the older glossary
    # substitutes a second, more abstract label for them.
    if name and name in value:
        value=name.join(symbols(part) for part in value.split(name))
    else:value=symbols(value)
    value=plain_html(value,concern,sex,name)
    reader=Reader(lens_id,name,sex);reader.feed(value);reader.close()
    result=''.join(reader.out)
    for key,original in protected.items():result=result.replace(key,original)
    return result

def report_surfaces(report,lens_id,concern,sex,name):
    cache={}
    def say(value):
        if isinstance(value,str):
            if value not in cache:cache[value]=render(value,lens_id,concern,sex,name)
            return cache[value]
        if isinstance(value,list):return [say(v) for v in value]
        return value
    for key in ('opening','closing'):report[key]=say(report.get(key))
    for cut in report['cuts']:
        for key in ('html','reader_html','reader_summary','reader_scene','reader_mechanism','reader_evidence','source'):
            if key in cut:cut[key]=say(cut[key])
        cut['html']=cut['reader_html']
    for cut in report['locked']:
        for key in ('source','teaser','reader_teaser','reader_question','reader_deliverable'):
            if key in cut:cut[key]=say(cut[key])
    for field in ('practice','editorial'):
        if report.get(field):
            for key,value in report[field].items():
                if key not in {'id','version','source_kind','specialist_name','lens_id','concern'}:report[field][key]=say(value)
    report['speech_version']=VERSION
    from .guard import enforce_deep
    return enforce_deep(report)
