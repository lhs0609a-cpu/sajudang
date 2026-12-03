"""Check complete visible text and pairwise similarity against v12 audit findings."""
from pathlib import Path
from html.parser import HTMLParser
from html import escape,unescape
from itertools import combinations
import json,re,sys
root=Path(__file__).resolve().parents[1]
out=root/'output/context-quality-20261012'
rows=json.loads((out/'samples.json').read_text(encoding='utf-8'))
old=json.loads((root/'output/personal-resolution-20261012/samples.json').read_text(encoding='utf-8'))
class Visible(HTMLParser):
 def __init__(self):super().__init__();self.depth=0;self.text=[]
 def handle_starttag(self,t,a):
  if t in ('details','h3','summary'):self.depth+=1
 def handle_endtag(self,t):
  if t in ('details','h3','summary'):self.depth-=1
 def handle_data(self,d):
  if not self.depth:self.text.append(d)
def visible(s):
 p=Visible();p.feed(s);return ' '.join(p.text)
def plain(s):return re.sub(r'\s+',' ',unescape(re.sub('<[^>]*>',' ',s))).strip()
def counter(row):return next(c['reader_html'] for c in row['paid_cuts'] if c['id']=='counter')
def pairwise(data):
 result=[]
 for label in dict.fromkeys(r['label'] for r in data):
  for a,b in combinations([r for r in data if r['label']==label],2):
   p=lambda row:set(plain(s) for s in re.findall(r'<p\b[^>]*>(.*?)</p>',counter(row).split('<details')[0],re.S))
   aa,bb=p(a),p(b)
   result.append(dict(concern=label,births=[a['birth'],b['birth']],common=len(aa&bb),counts=[len(aa),len(bb)]))
 return result
before,after=pairwise(old),pairwise(rows)
assert all(x['common']<min(x['counts'])/2 for x in after)
wrong=('성과과','기준와','항목와','역할와','겁재과','겁재을')
for row in rows:
 for body in [row['free_html']]+[c['reader_html'] for c in row['paid_cuts']]:
  assert not any(w in body for w in wrong),(row['label'],row['birth'])
 for c in row['paid_cuts']:
  clean=re.sub('“[^”]*”','',visible(c['reader_html']))
  assert not re.search(r'[가-힣0-9]+니다[.!?]',clean),(row['label'],c['id'],re.findall(r'[가-힣0-9]+니다[.!?]',clean))
 if row['label']=='시험':
  body=' '.join(visible(c['reader_html']) for c in row['paid_cuts'])+visible(row['free_html'])
  for w in ('서로 확인한 약속','줄일 업무나 추가 권한','응시 준비 비용표에서 실제로 합의한 의무','상대·역할·반복 비용','일을 그만두거나 관계·거래','책임과 권한'):
   assert w not in body,(row['birth'],w)
data=dict(version='rule-reading-v13-context-decision-quality',samples=21,before=before,after=after,
 known_particle_errors=0,exam_context_regressions=0,unquoted_paid_voice_residuals=0,
 actual_payment_executed=False,conversion_measured=False)
(out/'editorial-check.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
table=''.join('<tr><td>'+escape(a['concern'])+'</td><td>'+escape(str(a['births']))+'</td><td>'+str(b['common'])+' → '+str(a['common'])+'</td></tr>' for b,a in zip(before,after) if b['common']>=6)
examples=''.join('<details><summary>'+escape(str(row['birth'])+' · '+row['label'])+'</summary>'+counter(row)+'</details>' for row in rows)
page='''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>v13 유료 풀이 품질 검증</title><style>body{max-width:950px;margin:24px auto;padding:20px;font:16px/1.85 system-ui;color:#243a30;background:#faf9f4}td,th{padding:10px;border-bottom:1px solid #ccc;text-align:left}details{margin:18px 0}summary{cursor:pointer}table{width:100%}p{overflow-wrap:anywhere}</style><h1>v13 유료 풀이 품질 검증</h1><p>무료는 문제를 구분하는 출발점, 유료는 실행 전 선택과 실행 뒤 결과에 따른 다음 판단을 제공합니다. 실제 결제와 구매자 만족도는 측정하지 않았습니다.</p><h2>이번에 달라진 답</h2><ul><li>급여: 성과 기록을 다시 설명하는 대신, 평가 확정 후 보상 결정이 미뤄질 때의 결정권자·절차·확인 시점과 기다릴 범위를 다룹니다.</li><li>책임 부담: 작업 시간이 늘어난 경우와 결정권이 없어 지연되는 경우를 구분해 다음 협의 내용을 바꿉니다.</li><li>시험: 개념과 실전의 구분 다음으로, 고친 답이 채점 기준을 충족하는지와 시간이 지나도 풀이가 유지되는지를 따로 검토합니다.</li><li>진로: 좋은 피드백과 실제 지원 조건 충족을 구분해 보완할 경험을 좁힙니다.</li><li>저축: 공동 부담 증가와 필수 지출을 뒤로 미뤄 생긴 착시를 구분합니다.</li></ul><h2>이전 중복이 높았던 두 사람씩의 비교</h2><p>각 표본의 재판단 본문은 8문단입니다. 모든 쌍에서 공통 문단이 절반 미만인지 검사했습니다. 같은 사실을 다른 문장으로 꾸미기 위한 무작위 선택은 사용하지 않았습니다.</p><table><tr><th>고민</th><th>출생일</th><th>공통 문단 이전 → 현재</th></tr>'''+table+'''</table><h2>본문 검수</h2><p>시험 전용 첫 풀이·시기 질문·대운 비교·다음 행동을 적용했습니다. 사주 역할 이름도 학습 맥락으로 일관되게 표시합니다. 21개 표본의 조사 오류와 유료 기본 본문 말투 혼용을 확인했습니다. 인용문과 공통 제목은 원래 표현을 보존합니다.</p><h2>확인 범위와 한계</h2><p>풍운도령, 출생 시간 미상, 3개 출생일 × 7개 고민. 다른 사람의 사실을 사주로 단정하지 않고 사용자가 확인한 사실을 우선합니다. 이 검수는 구매 전환을 보장하는 결과가 아닙니다.</p><p><a href="review.html">무료와 유료 전체 개선 전후 비교</a></p><h2>현재 재판단 본문 21건</h2>'''+examples+'</html>'
(out/'assessment.html').write_text(page,encoding='utf-8')
print(json.dumps(dict(samples=21,max_pairwise_common=max(x['common'] for x in after),known_particle_errors=0,exam_context_regressions=0,unquoted_paid_voice_residuals=0)))
