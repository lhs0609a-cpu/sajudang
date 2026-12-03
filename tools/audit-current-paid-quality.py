"""Editorial audit of the deployed v10 paid content, not its predecessor."""
import json
import re
import sys
from pathlib import Path
from datetime import date, datetime, timezone
from html import escape, unescape

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'output/paid-overhaul-20261012'
OUT=ROOT/'output/current-paid-quality-20261012'
manifest=json.loads((SOURCE/'release-manifest.json').read_text(encoding='utf-8'))
live=json.loads((SOURCE/'production-context-check.json').read_text(encoding='utf-8'))
assert live['server_fingerprint_verified'] and live['fingerprint']==manifest['fingerprint']
sys.path.insert(0,str(Path(manifest['release'])/'services/api'))
from engine.calendar import build_chart
from engine.features import build_features
from engine.report import build_report
from engine.rule_reading import VERSION

def plain(s):
 return re.sub(r'\s+',' ',unescape(re.sub('<[^>]+>',' ',s))).strip()

rows=json.loads((SOURCE/'samples.json').read_text(encoding='utf-8'))
overlap=[]
paragraphs=duplicates=0
for row in rows:
 f=build_features(build_chart(*row['birth'],None,None,'F',False),as_of=date(2026,10,12))
 paid=build_report(f,'synthetic-quality-review','pungun','one',row['concern'],extras={'topic':row['topic']})
 current={c['id']:c['reader_html'] for c in paid['cuts']}
 assert all(current[c['id']]==c['reader_html'] for c in row['paid_cuts'])
 cuts={c['id']:plain(c['reader_html']) for c in row['paid_cuts']}
 if cuts['hindsight'] in cuts['daeun_map']:
  overlap.append(dict(birth=row['birth'],concern=row['label']))
 ps=[plain(p) for c in row['paid_cuts'] for p in re.findall(r'<p\b[^>]*>(.*?)</p>',c['reader_html'],re.S)]
 ps=[p for p in ps if len(p)>=30]
 paragraphs+=len(ps)
 duplicates+=len(ps)-len(set(ps))

salary=rows[0]
cutmap={c['id']:c for c in salary['paid_cuts']}
quotes={
 'childhood_salary':plain(cutmap['daeun_map']['reader_html'])[:940],
 'thin_axis':plain(cutmap['axis']['reader_html']),
 'free_already_answers':next(plain(p) for p in re.findall(r'<p\b[^>]*>(.*?)</p>',salary['free_html'],re.S) if '나중이 언제인지' in plain(p)),
 'paid_question':salary['offer']['question'],
 'paid_action':salary['a_when'],
}
evidence=dict(checked_at=datetime.now(timezone.utc).isoformat(),version=VERSION,
 fingerprint=manifest['fingerprint'],price=salary['price'],samples=len(rows),
 scope='풍운도령, 합성 출생일 3개 × 고민 7개, 출생 시간 미상. 다른 캐릭터 전체에 대한 판정은 아님.',
 live_contexts_verified=len(live['contexts']),saved_paid_samples_matched_frozen_source=True,
 hindsight_contained_in_map=overlap,long_paragraphs=paragraphs,repeated_long_paragraphs=duplicates,
 repetition_method='각 보고서의 유료 추가 챕터에서 30자 이상 p 문단을 공백 정규화 후 정확히 비교. 첫 등장 이후 중복 수를 합산. 펼침 근거와 계산표도 포함하므로 기본 화면의 반복 비율이 아님.',
 quotes=quotes,verdict='개선 효과는 있으나 19,900원 상품 전체를 자신 있게 권할 완성도에는 미달한다는 편집 판단.',
 actual_payment_executed=False,conversion_or_satisfaction_measured=False)
OUT.mkdir(parents=True,exist_ok=True)
(OUT/'evidence.json').write_text(json.dumps(evidence,ensure_ascii=False,indent=2),encoding='utf-8')
quotehtml=''.join('<h3>'+escape(k)+'</h3><blockquote>'+escape(v)+'</blockquote>' for k,v in quotes.items())
page='''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>개선 버전 유료 품질 평가</title><style>body{max-width:900px;margin:30px auto;padding:20px;font:16px/1.85 system-ui;color:#23332d;background:#faf9f5}blockquote{margin:16px 0;padding:16px;background:#eee;overflow-wrap:anywhere}li{margin:12px 0}</style><h1>개선된 v10의 유료 품질 평가</h1><p><strong>결론: 핵심 후속 사례는 좋아졌지만, 19,900원 상품 전체를 자신 있게 권할 완성도에는 아직 못 미칩니다.</strong> 실제 구매자 평가가 아닌, 배포 본문에 대한 편집 판단입니다.</p><p>현재 서버의 소스 지문과 27개 무료 응답·구매 안내를 재확인했습니다. 유료 본문은 같은 배포 소스로 생성했고 저장된 21개 표본과 일치했습니다. 실제 결제를 실행하거나 고객 데이터에 접근하지 않았습니다.</p><h2>좋아진 부분</h2><ul><li>사주와 답변에 따라 후속 상황과 대응이 바뀝니다. 서로 다른 세 출생일에서 고민별 후속 사례가 2~3가지로 나뉩니다.</li><li>평가를 미루는 상사, 시간이 부족한 시험 풀이 등 바로 이해할 사례와 선택 변경 조건이 생겼습니다.</li><li>구매 안내에서 약속한 질문·선택별 부담·전환 조건을 본문에서 확인할 수 있습니다.</li></ul><h2>결제 만족도를 막는 부분</h2><ol><li><strong>연령 맥락 오류:</strong> 1993년생 급여 표본의 4세부터 시작하는 과거 대운에 급여와 평가 조언이 적용됩니다. 과거 풀이를 개인의 생애 맥락에 맞게 해석했다는 신뢰를 해칩니다.</li><li><strong>유료 챕터 중복:</strong> 21개 표본 모두 ‘지나온 대운별 비교’ 전문이 ‘전체 대운별 해석’ 안에 포함됩니다. 별도 항목 수가 새로운 해석의 수와 같지 않습니다.</li><li><strong>무료와의 가치 차이:</strong> 급여 표본은 무료에서 이미 ‘나중이 언제인지, 누가 정하는지’ 확인하라고 안내합니다. 유료 핵심도 평가자와 시점 확인을 다시 제시해, 더 지불한 이유가 약해지는 구간이 있습니다. 무료 답을 줄이기보다 그 뒤에 생기는 다른 문제를 풀어야 합니다.</li><li><strong>일부 항목의 낮은 정보량:</strong> ‘자기보고와 사주 비교’는 성격 유형 미입력과 십신 집계 안내에 머뭅니다. 단순 계산 정보가 독립된 유료 해석 항목으로 보입니다.</li></ol><p>긴 문단 4,246개 중 같은 보고서 안에서 정확히 반복된 추가 등장 1,291개를 확인했습니다. 펼침 근거·계산표 포함 수치이므로 화면에서 처음 보이는 글의 30%가 반복된다는 뜻은 아닙니다.</p><h2>실제 본문 증거</h2>'''+quotehtml+'''<h2>판정의 범위</h2><p>풍운도령, 출생 시간 미상의 합성 출생일 3개와 고민 7개를 검토했습니다. 전 캐릭터·전 연령 검증이나 구매 전환 실험은 아닙니다. 구현 테스트 통과를 지불 의향의 증거로 사용하지 않았습니다.</p></html>'''
(OUT/'assessment.html').write_text(page,encoding='utf-8')
assert json.loads((OUT/'evidence.json').read_text(encoding='utf-8'))['version']==VERSION
print(json.dumps(dict(version=VERSION,samples=len(rows),overlap=len(overlap),long_paragraphs=paragraphs,duplicates=duplicates,output=str(OUT)),ensure_ascii=False))
