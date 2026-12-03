"""Read-only editorial evidence for the currently deployed v11 report."""
import json,re
from pathlib import Path
from html import escape,unescape
from datetime import datetime,timezone

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'output/paid-premium-20261012'
OUT=ROOT/'output/v11-purchase-check-20261012'
rows=json.loads((SOURCE/'samples.json').read_text(encoding='utf-8'))
live=json.loads((SOURCE/'production-context-check.json').read_text(encoding='utf-8'))
assert live['version']=='rule-reading-v11-paid-resolution-life-context'
assert live['server_fingerprint_verified']
def plain(s):return re.sub(r'\s+',' ',unescape(re.sub('<[^>]+>',' ',s))).strip()
checks=[]
for label in dict.fromkeys(r['label'] for r in rows):
 group=[r for r in rows if r['label']==label]
 blocks=[next(c['reader_html'] for c in r['paid_cuts'] if c['id']=='counter').split('<details')[0] for r in group]
 paragraphs=[[plain(p) for p in re.findall(r'<p\b[^>]*>(.*?)</p>',b,re.S)] for b in blocks]
 checks.append(dict(concern=label,births=[r['birth'] for r in group],
  paragraph_counts=[len(p) for p in paragraphs],
  common_paragraphs=len(set.intersection(*(set(p) for p in paragraphs))),
  distinct_ordered_bodies=len(set(blocks))))
evidence=dict(checked_at=datetime.now(timezone.utc).isoformat(),version=live['version'],fingerprint=live['fingerprint'],
 live_contexts_verified=len(live['contexts']),price=rows[0]['price'],samples=len(rows),resolution_personalization=checks,
 scope='풍운도령, 출생 시간 미상, 합성 출생일 3개 × 고민 7개. paid counter의 펼침 근거 이전 본문 문단을 비교. 전체 풀이가 같다는 의미는 아님.',
 judgment='실용적인 유료 추가 가치는 생겼지만, 19,900원의 강한 개인 맞춤 사주 상품으로 자신 있게 권하기에는 부족하다는 편집 판단.',
 actual_payment_executed=False,conversion_or_satisfaction_measured=False)
OUT.mkdir(parents=True,exist_ok=True)
(OUT/'evidence.json').write_text(json.dumps(evidence,ensure_ascii=False,indent=2),encoding='utf-8')
table=''.join('<tr><td>'+escape(r['concern'])+'</td><td>'+str(r['paragraph_counts'])+'</td><td>'+str(r['common_paragraphs'])+'</td></tr>' for r in checks)
page='''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>v11 결제 가치 점검</title><style>body{max-width:850px;margin:24px auto;padding:20px;font:16px/1.85 system-ui;color:#25382d;background:#faf9f4}table{width:100%;border-collapse:collapse}td,th{padding:12px;border-bottom:1px solid #ccc;text-align:left}li{margin:12px 0}</style><h1>v11 결제 가치 점검</h1><p><strong>결제할 이유는 생겼지만, 19,900원을 강하게 설득하는 개인 맞춤 풀이로는 아직 부족하다는 판단입니다.</strong> 구매자 조사나 전환 실험의 결과는 아닙니다.</p><h2>확인한 개선</h2><ul><li>추가 역할을 받아들일 조건과 성과가 보상으로 이어지지 않을 때의 원인 구분처럼, 무료 다음 단계의 실용적인 내용이 생겼습니다.</li><li>21개 표본에서 과거 대운 전문과 전체 대운의 중복은 없어졌습니다.</li><li>어린 시절의 급여 조언과 성격 유형 미입력 항목이 정리됐습니다.</li></ul><h2>남은 문제</h2><ol><li><strong>새 재판단 본문의 개인화가 약합니다.</strong> 각 고민에서 세 출생일을 비교했을 때, 펼침 근거를 제외한 본문 9개 문단이 모두 공통입니다. 일부는 배열 순서가 달라집니다. 앞의 핵심 챕터와 계산 근거에는 사주별 차이가 있으므로 전체가 같은 풀이인 것은 아닙니다.</li><li><strong>의미의 반복이 남습니다.</strong> 진로 표본의 앞 챕터는 ‘잘할 수 있다는 것은 확인했지만 계속하고 싶지는 않다면?’, 재판단은 ‘해보니 잘할 수 있는데 계속하고 싶지는 않다면?’를 다룹니다. 둘 다 작업 자체와 환경을 나누라는 답으로 수렴합니다. 시험 표본도 원리 부족과 시간·표현 문제 구분이 두 챕터에 걸칩니다.</li><li><strong>문장 검수가 미완성입니다.</strong> ‘급여에 반영되는 기준와’, ‘다음에 다시 풀 항목와’, ‘서로 동의한 역할와’처럼 조사가 잘못 결합된 문장이 실제 본문에 있습니다.</li></ol><h2>사주별 재판단 본문 비교</h2><table><thead><tr><th>고민</th><th>세 표본의 문단 수</th><th>모두 공통인 문단</th></tr></thead><tbody>'''+table+'''</tbody></table><p>동일한 상황별 공통 조언 자체가 잘못된 것은 아닙니다. 다만 개인 맞춤 사주 해석의 가격을 설득할 근거로 보기에는 차이가 부족합니다. 상황 정리에 도움을 주는 콘텐츠와, 이 사람의 조건에 맞춰 무엇을 우선할지 정하는 콘텐츠를 구분해 평가했습니다.</p><h2>검토 범위</h2><p>현재 운영 서버의 v11 소스 지문과 27개 응답·구매 안내를 재확인했습니다. 유료 본문은 해당 배포 소스로 생성한 21개 표본입니다. 실제 결제를 실행하지 않았으며, 구매 전환이나 만족도를 측정하지 않았습니다.</p></html>'''
(OUT/'assessment.html').write_text(page,encoding='utf-8')
assert json.loads((OUT/'evidence.json').read_text(encoding='utf-8'))['version']==live['version']
print(json.dumps(evidence,ensure_ascii=False,indent=2))
