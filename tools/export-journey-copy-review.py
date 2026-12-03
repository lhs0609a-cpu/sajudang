import html,json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/reading-value-20261006'
changes=json.loads((OUT/'journey-copy-changes.json').read_text(encoding='utf-8'))
def visible(s):
 s=re.sub(r'<br\s*/?>','\n',s)
 return html.escape(re.sub(r'<[^>]+>','',s))
cards=[]
for name,pairs in changes.items():
 if name.endswith('screen-explanations.ts'):continue
 rows=''.join(f'<article><div><small>이전</small><p>{visible(old)}</p></div><div><small>변경</small><p>{visible(new)}</p></div></article>' for old,new in pairs)
 cards.append(f'<section><h2>{html.escape(name)}</h2>{rows}</section>')
page='''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>성신당 · 전체 여정 카피 개편</title>
<style>*{box-sizing:border-box}body{margin:0;background:#141c17;color:#eee8d8;font:17px/1.8 "Malgun Gothic",sans-serif}main{max-width:1120px;margin:auto;padding:32px 22px}h1{font-size:clamp(29px,5vw,46px);line-height:1.3}h2{font-size:17px;overflow-wrap:anywhere;color:#dbc385}a{color:#e4c982}article{display:grid;grid-template-columns:1fr 1fr;gap:24px;padding:24px;border:1px solid #4c5543;border-radius:14px;margin:16px 0}article>div:first-child{color:#a5ab9a}small{color:#dcc58b}p{white-space:pre-line}section{margin:48px 0}@media(max-width:600px){article{grid-template-columns:1fr;gap:8px}}</style>
<main><p>성신당 · 2026년 10월 6일</p><h1>열심히 사는데,<br>왜 같은 데서 막힐까.</h1><p>메인 → 고민 입력 → 첫 풀이 → 무료 상세 → 추가 질문 → 결제 → 다시 읽기까지, 설명 위주의 문장을 구체적인 질문과 다음에 얻을 내용으로 바꿨습니다.</p><p><a href="review.html">첫 풀이·무료 본문 7개 고민 전후 비교</a> · <a href="https://saju.megaload.co.kr">운영 사이트</a></p><p>첫 풀이에서는 충분한 해석을 공개하고 짧은 핵심 답만 가립니다. 가려진 답은 무료 상세에서 풀리며, 유료 내용과 가격은 별도로 확인합니다. 결제 전환율 상승은 아직 측정하지 않았습니다.</p>'''+''.join(cards)+'</main></html>'
(OUT/'journey-copy-review.html').write_text(page,encoding='utf-8')
print('Saved journey-copy-review.html')
