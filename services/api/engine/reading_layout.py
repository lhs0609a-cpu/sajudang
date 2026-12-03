"""Collapse exact repeated paragraphs, retaining their original HTML on demand.

Never remove a new condition, number, negation, or partial sentence. Scope is a
single response; a free reading never references a locked/unavailable chapter.
"""
from html import escape,unescape
import re

PARAGRAPH=re.compile(r'<p\b[^>]*>.*?</p>',re.S)
DETAIL_TAG=re.compile(r'</?details\b[^>]*>',re.S)

def park_details(html,hidden):
    depth=0;start=0;last=0;out=[]
    for tag in DETAIL_TAG.finditer(html):
        if tag.group().startswith('</'):
            depth-=1
            if depth==0:
                hidden.append(html[start:tag.end()])
                out.append(html[last:start]+f'<!--parked-reading-{len(hidden)-1}-->')
                last=tag.end()
        else:
            if depth==0:start=tag.start()
            depth+=1
    out.append(html[last:])
    return ''.join(out)

def compact(cuts):
    seen={}
    # The UI introduces the synthesis and situation before the remaining cuts.
    # Preserve the response order while giving these first-read chapters priority.
    order={'spine_depth':0,'spine_scene':1}
    for cut in sorted(cuts,key=lambda c:order.get(c['id'],2)):
        if cut['id']=='chart':continue
        html=cut.get('reader_html')
        if not html:continue
        # Existing archived calculations are already optional. Do not register
        # hidden paragraphs as explanations that readers have seen.
        hidden=[]
        work=park_details(html,hidden)
        def paragraph(m):
            body=m.group()
            plain=re.sub(r'\s+',' ',unescape(re.sub('<[^>]*>','',body))).strip()
            if len(plain)<24:return body
            if plain in seen:
                title=escape(seen[plain])
                return f'<details class="reading-repeat"><summary>「{title}」에서 읽은 설명 다시 보기</summary>{body}</details>'
            seen[plain]=cut.get('reader_title',cut['title'])
            return body
        work=PARAGRAPH.sub(paragraph,work)
        for i,value in enumerate(hidden):work=work.replace(f'<!--parked-reading-{i}-->',value)
        cut['reader_html']=work
    return cuts
