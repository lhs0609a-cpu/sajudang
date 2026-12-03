"""Export measured page results, retaining separately unmet product metrics."""
from pathlib import Path
from html import escape
import csv
import json
import os
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'services/api'))
from quality_dashboard import dashboard

base=Path(os.environ['LOCALAPPDATA'])/'sajudang-editorial95-20261001'
before=json.loads((base/'before.json').read_text(encoding='utf-8'))
after=json.loads((base/'final-local.json').read_text(encoding='utf-8'))
verification=json.loads((base/'production-verification.json').read_text(encoding='utf-8'))
deployed=verification['editorial_pages']['scores']
assert len(deployed)==len(after['screens']) and min(deployed.values())>=95
assert before['rubrics']==after['rubrics'], 'Scoring weights/rules changed'
previous={r['id']:r for r in before['screens']}
out=base/'deliverables';out.mkdir(exist_ok=True)
quality=dashboard()
assert quality['evidence_id']==verification['results'][0]['evidence_id']
assert all(p['score']>=95 for p in quality['pages'])
with (out/'all-pages-12-elements.csv').open('w',encoding='utf-8-sig',newline='') as f:
 writer=csv.writer(f)
 writer.writerow(['페이지','종합점수']+[q['name'] for q in quality['pages'][0]['quality']])
 for page in quality['pages']:
  writer.writerow([page['name'],page['score']]+[q['score'] for q in page['quality']])
with (out/'page-scores.csv').open('w',encoding='utf-8-sig',newline='') as f:
 writer=csv.writer(f);writer.writerow(['화면','이름','수정 전','배포 후','목표','판정'])
 for row in after['screens']:
  score=deployed[row['id']]
  writer.writerow([row['id'],row['title'],previous[row['id']]['total'],score,95,'통과' if score>=95 else '미달'])
rows=''.join('<tr><td>'+escape(row['id'])+'</td><td>'+escape(row['title'])+'</td><td>'+str(previous[row['id']]['total'])+'</td><td><b>'+str(deployed[row['id']])+'</b></td></tr>' for row in after['screens'])
value=verification['separate_editorial_score']['total']
acceptance=verification['results'][0]
body=f'''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>성신당 페이지 개선 검증</title><style>body{{font:16px/1.7 system-ui,sans-serif;max-width:960px;margin:40px auto;padding:0 20px;color:#25251f;background:#faf9f4}}h1{{font-size:30px}}table{{width:100%;border-collapse:collapse;background:white}}td,th{{padding:10px;text-align:left;border-bottom:1px solid #ddd}}.note{{background:#fff0cb;padding:20px;border-radius:12px}}a{{color:#235543}}</style>
<h1>29개 화면 · 모두 95점 이상</h1><p>운영 서버 확인: {escape(verification['at'])}</p>
<p>문장·가독성 검사 최저 {min(deployed.values())}점. 기존 95점 미만 {sum(r['total']<95 for r in before['screens'])}개 화면을 수정했습니다. 평가 배점과 통과 기준은 유지했습니다. 본문 검사는 현재 화면에 표시되는 쉬운 풀이를 읽도록 연결을 수정했습니다.</p>
<p>입력의 선택·건너뛰기 안내, 계산 확인 도움말, 구매 전 범위 설명, 공유의 해석 범위를 보강했습니다. 긴 근거는 항목으로 나누고 본문의 추상적 설명과 전문용어를 보완했습니다.</p>
<p>관리자 구현 품질 검사: {acceptance['page_count']}개 페이지, 최저 {acceptance['page_min']}점. 관리자에서 이탈 지점 28개와 품질 요소 12개를 확인할 수 있습니다.</p>
<p class="note">별도 상품 문장 차별성·가격 대비 분량 지표는 {value}점입니다. 이 지표까지 95점을 달성한 것으로 표시하지 않았습니다. 자동 규칙 통과는 실제 이용자의 만족도나 이탈률을 뜻하지 않습니다. 1만 건 합성 명식 검사는 실제 10만 명의 동시 접속 검사가 아닙니다.</p>
<p><a href="https://saju.megaload.co.kr">운영 사이트</a> · <a href="https://saju.megaload.co.kr/admin">관리자</a> · <a href="all-pages-12-elements.csv">44개 페이지 × 12요소 CSV</a> · <a href="page-scores.csv">29개 화면 문장 점수 CSV</a></p>
<table><thead><tr><th>화면</th><th>이름</th><th>수정 전</th><th>배포 후</th></tr></thead><tbody>{rows}</tbody></table></html>'''
(out/'review.html').write_text(body,encoding='utf-8')
(out/'production-verification.json').write_text(json.dumps(verification,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'folder':str(out),'pages':len(deployed),'minimum':min(deployed.values()),'separate_product_score':value}))
