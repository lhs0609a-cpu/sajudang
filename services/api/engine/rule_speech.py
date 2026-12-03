"""Inflect sentence endings without rewriting or expanding factual vocabulary."""
from html.parser import HTMLParser
import re
from . import voice,lens


def render(value,lens_id='pungun',concern=None,sex=None,name=''):
    if not value:return value
    if 'data-self-id="' in value:return value
    tone=lens.view(lens_id)['voice']
    if tone=='hapsyo':return value
    class Reader(HTMLParser):
        def __init__(self):super().__init__(convert_charrefs=False);self.out=[];self.stack=[]
        def handle_starttag(self,tag,attrs):
            self.out.append(self.get_starttag_text())
            if tag not in ('br','hr','img','input'):self.stack.append(tag)
        def handle_endtag(self,tag):
            self.out.append('</'+tag+'>')
            if tag in self.stack:self.stack=self.stack[:len(self.stack)-1-self.stack[::-1].index(tag)]
        def handle_startendtag(self,tag,attrs):self.out.append(self.get_starttag_text())
        def handle_entityref(self,n):self.out.append('&'+n+';')
        def handle_charref(self,n):self.out.append('&#'+n+';')
        def handle_data(self,text):
            # Navigation headings use a shared editorial register. Dialogue,
            # code and quoted user answers must retain their exact wording.
            if any(x in self.stack for x in ('code','pre','q','h3','summary')):self.out.append(text);return
            pieces=re.split('(“[^”]*”)',text)
            for i,piece in enumerate(pieces):
                if i%2:self.out.append(piece);continue
                if i and piece.startswith('입니다'):
                    # The quote itself is immutable; only inflect its copula.
                    noun=re.sub(r'[^가-힣]+$','',pieces[i-1])
                    closed=bool(noun and (ord(noun[-1])-0xAC00)%28)
                    piece=('이오' if closed else '요')+piece[len('입니다'):]
                def copula(m):
                    word=m[1];closed=(ord(word[-1])-0xAC00)%28
                    return word+('이오' if closed else '요')
                piece=re.sub(r'([가-힣]+)입니다(?=[.!?]|$)',copula,piece)
                piece=re.sub(r'(\d+)입니다(?=[.!?]|$)',lambda m:m[1]+('이오' if m[1][-1] in '013678' else '요'),piece)
                for before,after in (('아닙니다','아니오'),('있습니다','있소'),('없습니다','없소'),
                    ('멈춥니다','멈추오'),('바꿉니다','바꾸오'),('좁힙니다','좁히오'),
                    ('알립니다','알리오'),('꺼냅니다','꺼내오'),('돌려줍니다','돌려주오'),
                    ('가리킵니다','가리키오'),('살핍니다','살피오'),('씁니다','쓰오'),
                    ('바뀝니다','바뀌오'),('옮깁니다','옮기오'),('가져옵니다','가져오오'),
                    ('맞춥니다','맞추오'),('세웁니다','세우오'),('돌아갑니다','돌아가오'),
                    ('삼으세요','삼으시오'),('고르세요','고르시오'),
                    ('합니다','하오'),('됩니다','되오'),('봅니다','보오'),('않습니다','않소'),
                    ('읽습니다','읽소'),('드러납니다','드러나오'),('들어옵니다','들어오오'),
                    ('둡니다','두오'),('나눕니다','나누오'),('남깁니다','남기오'),('짚었습니다','짚었소'),
                    ('삼았습니다','삼았소'),('비교했습니다','비교했소'),('제외했습니다','제외했소'),
                    ('남겼습니다','남겼소'),('정했습니다','정했소'),('마십시오','마시오'),
                    ('짚습니다','짚소'),('머뭅니다','머무오'),('생깁니다','생기오'),
                    ('달라집니다','달라지오'),('늘어납니다','늘어나오'),('남습니다','남소'),
                    ('보십시오','보시오'),('적으십시오','적으시오'),('두십시오','두시오'),
                    ('보세요','보시오'),('하세요','하시오'),('마세요','마시오'),
                    ('주세요','주시오'),('두세요','두시오'),('나누세요','나누시오'),
                    ('남기세요','남기시오'),('적으세요','적으시오'),('쓰세요','쓰시오'),
                    ('지킵니다','지키오'),('맡깁니다','맡기오'),('미룹니다','미루오'),
                    ('다릅니다','다르오'),('모릅니다','모르오'),('빠릅니다','빠르오'),
                    ('부릅니다','부르오'),('흐릅니다','흐르오'),('고릅니다','고르오'),
                    ('듭니다','드오'),('줄입니다','줄이오'),('늘립니다','늘리오'),
                    ('올립니다','올리오'),('돌립니다','돌리오'),('가립니다','가리오'),
                    ('느낍니다','느끼오'),('놓칩니다','놓치오'),('칩니다','치오'),
                    ('집니다','지오'),
                    ('습니다','소')):
                    piece=re.sub(re.escape(before)+r'(?=[.!?]|$)',after,piece)
                self.out.append(voice.speak(piece,tone))
    parser=Reader();parser.feed(value);parser.close()
    return ''.join(parser.out)
