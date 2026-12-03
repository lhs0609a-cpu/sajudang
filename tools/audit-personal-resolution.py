"""Compare actual visible v11 and v12 resolution paragraphs."""
from pathlib import Path
import json,re
from html import escape,unescape
root=Path(__file__).resolve().parents[1]
out=root/'output/personal-resolution-20261012'
def plain(s):return re.sub(r'\s+',' ',unescape(re.sub('<[^>]+>',' ',s))).strip()
def measure(folder):
 rows=json.loads((folder/'samples.json').read_text(encoding='utf-8'))
 result=[]
 for label in dict.fromkeys(r['label'] for r in rows):
  group=[r for r in rows if r['label']==label]
  blocks=[next(c['reader_html'] for c in row['paid_cuts'] if c['id']=='counter').split('<details')[0] for row in group]
  paragraphs=[[plain(p) for p in re.findall(r'<p\b[^>]*>(.*?)</p>',b,re.S)] for b in blocks]
  result.append(dict(concern=label,paragraph_counts=list(map(len,paragraphs)),common_paragraphs=len(set.intersection(*(set(p) for p in paragraphs))),distinct_bodies=len(set(blocks))))
 return rows,result
_,before=measure(root/'output/paid-premium-20261012')
rows,after=measure(out)
assert all(r['common_paragraphs']<min(r['paragraph_counts'])/2 for r in after)
bad=['기준와','항목와','역할와','겁재과','겁재을','목를','금를','토을','화을','수을']
assert not any(word in cut['reader_html'] for row in rows for cut in row['paid_cuts'] for word in bad)
data=dict(before=before,after=after,samples=len(rows),known_particle_errors=0,actual_payment_executed=False,conversion_measured=False)
(out/'personalization-check.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
table=''.join(f'<tr><td>{escape(a["concern"])}</td><td>{b["common_paragraphs"]}</td><td>{a["common_paragraphs"]}</td><td>{a["paragraph_counts"]}</td></tr>' for b,a in zip(before,after))
page='''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>개인 맞춤 풀이 개선 검증</title><style>body{max-width:900px;margin:30px auto;padding:20px;font:16px/1.8 system-ui;background:#faf9f4;color:#243a30}td,th{padding:12px;border-bottom:1px solid #ccc;text-align:left}table{width:100%}</style><h1>개인 맞춤 풀이 개선 검증</h1><p>같은 고민에 대해 출생일 세 개를 비교했습니다. 재판단 본문의 공통 문단을 줄이고 질문·확인 자료·행동·판단을 바꿀 조건이 달라지도록 개선했습니다.</p><table><tr><th>고민</th><th>이전 공통 문단</th><th>개선 후 공통 문단</th><th>개선 후 문단 수</th></tr>'''+table+'''</table><p>11개 주제에 4가지 검토 경로를 마련했습니다. 사용자 답변과 사주 배치에 따라 경로와 다음 확인이 달라집니다. 사주 배치는 전통적 해석의 근거이며 실제 결과를 증명하지 않습니다.</p><p>앞 챕터는 실행 전 선택, 재판단은 실행 뒤 결과 검증을 담당합니다. 확인된 조사 오류는 21개 표본에서 재발하지 않았습니다.</p><p>검토 범위: 풍운도령, 출생 시간 미상, 3개 출생일 × 7개 고민. 실제 구매 전환과 만족도는 측정하지 않았습니다.</p><p><a href="review.html">개선 전후 전체 본문 보기</a></p></html>'''
(out/'assessment.html').write_text(page,encoding='utf-8')
print(json.dumps(data,ensure_ascii=False))
