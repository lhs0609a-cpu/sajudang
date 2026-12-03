"""Read-only editorial check of v12, separate from regression-test success."""
import json,re
from pathlib import Path
from html import escape,unescape
from html.parser import HTMLParser
from itertools import combinations
ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'output/personal-resolution-20261012'
OUT=ROOT/'output/v12-purchase-check-20261012'
rows=json.loads((SOURCE/'samples.json').read_text(encoding='utf-8'))
live=json.loads((SOURCE/'production-context-check.json').read_text(encoding='utf-8'))
assert live['version']=='rule-reading-v12-personal-resolution' and live['server_fingerprint_verified']
def plain(s):return re.sub(r'\s+',' ',unescape(re.sub('<[^>]*>',' ',s))).strip()
class Visible(HTMLParser):
 def __init__(self):super().__init__();self.depth=0;self.parts=[]
 def handle_starttag(self,t,a):
  if t=='details':self.depth+=1
 def handle_endtag(self,t):
  if t=='details':self.depth-=1
  if not self.depth:self.parts.append(' ')
 def handle_data(self,d):
  if not self.depth:self.parts.append(d)
def visible(s):
 p=Visible();p.feed(s);return re.sub(r'\s+',' ',''.join(p.parts)).strip()
def cut(row,id):return next(c['reader_html'] for c in row['paid_cuts'] if c['id']==id)
def snippet(text,term):
 i=text.find(term);return text[max(0,i-40):i+len(term)+100]
errors=[];context=[];pairs=[]
for row in rows:
 for id,body in [('free',row['free_html'])]+[(c['id'],c['reader_html']) for c in row['paid_cuts']]:
  if '성과과' in body:errors.append(dict(birth=row['birth'],concern=row['label'],chapter=id,text=snippet(plain(body),'성과과')))
 if row['label']=='시험':
  for id,body in [('free',row['free_html']),('daeun_now',cut(row,'daeun_now')),('counter',cut(row,'counter'))]:
   for term in ['서로 확인한 약속','줄일 업무나 추가 권한','응시 준비 비용표에서 실제로 합의한 의무']:
    if term in visible(body):context.append(dict(birth=row['birth'],chapter=id,text=snippet(visible(body),term)))
for label in dict.fromkeys(r['label'] for r in rows):
 group=[r for r in rows if r['label']==label]
 for a,b in combinations(group,2):
  paras=lambda row:[plain(p) for p in re.findall(r'<p\b[^>]*>(.*?)</p>',cut(row,'counter').split('<details')[0],re.S)]
  aa,bb=paras(a),paras(b)
  common=set(aa)&set(bb)
  pairs.append(dict(concern=label,births=[a['birth'],b['birth']],common=len(common),counts=[len(aa),len(bb)]))
assert errors and context
data=dict(version=live['version'],fingerprint=live['fingerprint'],samples=21,live_responses_rechecked=len(live['contexts']),
 particle_errors=errors,exam_context_mismatches=context,pairwise_counter_overlap=pairs,
 judgment='개선은 확인되지만 19,900원을 강하게 권할 완성도에는 남은 문제가 있습니다.',
 actual_payment_executed=False,conversion_measured=False)
OUT.mkdir(parents=True,exist_ok=True)
(OUT/'evidence.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
list_html=lambda xs:''.join('<li>'+escape(str(x['birth'])+' · '+x.get('chapter','')+' · '+x['text'])+'</li>' for x in xs)
high=[p for p in pairs if p['common']>=6]
table=''.join('<tr><td>'+escape(p['concern'])+'</td><td>'+escape(str(p['births']))+'</td><td>'+str(p['common'])+' / '+str(p['counts'][0])+'</td></tr>' for p in high)
page='''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>v12 결제 가치 점검</title><style>body{max-width:900px;margin:24px auto;padding:20px;font:16px/1.85 system-ui;color:#243a30;background:#faf9f4}td,th{padding:10px;border-bottom:1px solid #ccc;text-align:left}li{margin:12px 0}table{width:100%}</style><h1>v12 결제 가치 점검</h1><p><strong>유료 추가 가치는 분명해졌지만, 19,900원을 강하게 권할 완성도에는 남은 문제가 있습니다.</strong> 실제 구매자 조사나 전환 실험의 결과가 아닌, 본문을 읽고 내린 편집 판단입니다.</p><h2>좋아진 점</h2><p>추가 역할의 기간·업무 범위·재검토 시점과 감수할 비용을 비교하는 유료 답변은 무료보다 구체적입니다. 재판단에 실제로 다른 질문과 행동이 들어갔고, 근거와 예외도 확인할 수 있습니다.</p><h2>1. 시험 고민에 다른 상황의 문장이 섞임</h2><p>오답 정리가 ‘서로 확인한 약속’이 되고 시험의 시기 풀이에 업무·권한 조정이 등장합니다. 수험생의 실제 고민을 이해했다는 신뢰를 떨어뜨립니다.</p><ul>'''+list_html(context)+'''</ul><h2>2. 세 사람 전체의 공통 문단 수만으로 개인화를 평가할 수 없음</h2><p>세 출생일에 모두 공통인 문단은 1개로 줄었지만, 두 사람씩 비교하면 8개 중 6~7개가 같은 경우가 있습니다. 같은 상황에 공통 조언을 주는 것은 타당하나, 각각의 질문·행동이 전부 고유하다는 뜻은 아닙니다.</p><table><tr><th>고민</th><th>비교한 출생일</th><th>같은 본문 문단</th></tr>'''+table+'''</table><h2>3. 무료와 유료의 의미 중복</h2><p>급여 무료 풀이의 ‘실제로 한 일, 완료한 결과, 평가 항목에 반영된 결과를 나누오’와 유료 재판단의 ‘내가 제출한 기여, 평가자가 확인했다고 답한 기여, 최종 평가에 남은 항목을 나란히 보오’는 같은 구분을 다시 설명합니다. 시험도 무료의 이해 느낌과 실제 답안 구분, 유료의 이해 부족과 시간·표현 구분이 반복됩니다. 판단 변경 조건은 추가되지만 결제 후 새롭게 얻는 핵심이 더 선명해야 합니다.</p><h2>4. 남은 조사 오류와 말투 혼용</h2><p>기존에 검사한 오류 목록은 통과했으나 다른 조합에서 ‘성과과’가 남았습니다. ‘보오·하오’와 ‘멈춥니다·바꿉니다’도 한 답변 안에 섞입니다.</p><ul>'''+list_html(errors)+'''</ul><h2>우선순위</h2><p>① 시험 맥락 오류 수정 → ② 무료와 유료의 겹치는 답 통합 및 유료 고유 판단 강화 → ③ 두 사람 단위 개인화 비교 → ④ 전체 문장 조사·캐릭터 말투 검수.</p><h2>검토 범위</h2><p>풍운도령·출생 시간 미상·3개 출생일 × 7개 고민의 저장된 유료 본문을 검토했습니다. 운영 응답 27건과 배포 소스 지문을 다시 확인했습니다. 결제를 실행하지 않았으며 실제 전환율·만족도는 측정하지 않았습니다.</p></html>'''
(OUT/'assessment.html').write_text(page,encoding='utf-8')
assert (OUT/'assessment.html').stat().st_size>1000
print(json.dumps(dict(particle_errors=errors,context=context,high_overlap_pairs=high),ensure_ascii=False,indent=2))
