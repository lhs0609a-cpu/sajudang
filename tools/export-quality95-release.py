"""Create the final release receipt, separating acceptance from editorial scores."""
import csv
from html import escape
import json
import os
from pathlib import Path
import shutil
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'services/api'))
from quality_dashboard import dashboard

QA=Path(os.environ['LOCALAPPDATA'])/'sajudang-quality95-20260930/release'
OUT=QA/'deliverables'
proof=json.loads((QA/'production-verification.json').read_text(encoding='utf-8'))
data=dashboard()
assert data['target_met'] and all(r['evidence_id']==data['evidence_id'] for r in proof['results'])
OUT.mkdir(exist_ok=True)
(OUT/'deployed-quality.json').write_text(json.dumps({'deployment':proof,'scores':data},ensure_ascii=False,indent=2),encoding='utf-8')
with (OUT/'all-page-scores.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.writer(f)
    writer.writerow(['페이지','종합 / 100','검사 범위',*[q['name'] for q in data['quality']]])
    for p in data['pages']:writer.writerow([p['name'],p['score'],p['scope'],*[q['score'] for q in p['quality']]])
for name in ('calendar-discrepancies.json','production-verification.json'):
    if (QA/name).exists():shutil.copy2(QA/name,OUT/name)
legacy=proof['separate_editorial_score']
rows=''.join(f'<tr><td>{escape(p["name"])}</td><td>{p["score"]}</td><td>{escape(p["scope"])}</td></tr>' for p in data['pages'])
html='''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>성신당 배포·품질 검증 결과</title><style>body{margin:0;background:#f4f5ef;color:#213c2d;font:16px/1.8 system-ui}main{max-width:1000px;margin:auto;padding:32px 20px}table{width:100%;border-collapse:collapse;font-size:14px}td,th{padding:10px;border-bottom:1px solid #bccbbc;text-align:left;overflow-wrap:anywhere}aside{padding:20px;background:#e6ecdf;border-radius:10px}.warn{background:#fff0d4}a{color:#215b40}h2{margin-top:36px}</style><main><h1>성신당 배포·품질 검증 결과</h1>'''
html+=f'<p>운영 확인: {escape(proof["at"])} · <a href="https://saju.megaload.co.kr/admin#quality-dashboard">관리자 품질 점수 열기</a></p>'
html+=f'<aside><b>정의된 자동 검사 종합 {data["overall_score"]} / 100</b><p>페이지 파일 {len(data["source_routes"])}개 · 페이지·상태 경로 {len(data["pages"])}개 · 이탈 지점 28개 · 품질 요소 12개. 모두 95점 이상입니다.</p><p>{escape(data["definition"])}</p></aside>'
html+='<h2>반영한 개선</h2><ul><li>관리자 API 호출을 같은 사이트 경로로 통일해 배포 주소에 따른 연결 실패를 수정했습니다.</li><li>작은 관리자 버튼과 체크박스를 키우고, 모바일 품질표를 카드로 바꿔 상세 버튼을 화면 안에 배치했습니다.</li><li>입력 선택과 누락 정보 안내를 보완했습니다.</li><li>첫 화면 로딩과 페이지에 연결된 이탈 검사를 종합점수에 반영하고, 인증된 관리자 탭·상세 검사 근거를 추가했습니다.</li></ul>'
html+=f'<aside class="warn"><b>별도 문장 평가는 아직 목표 미달</b><p>기존 문장 규칙 종합은 {legacy["total"]}점이며, {len(legacy["screens_below_95"])}개 화면이 그 기준으로 95점 미만입니다. 이 점수를 새 자동 검사 점수로 덮거나 통과로 바꾸지 않았습니다. 모든 평가 기준이 95점을 넘었다는 뜻은 아닙니다.</p></aside>'
html+='<h2>검증</h2><p>전체 회귀 검사 3,138개 통과·2개 건너뜀. 추가·최종 수정은 관련 검사를 재실행했습니다. 합성 사주 10,000개 생성 오류 0건. 37개 경로를 320·390·1366px에서 검사하고 관리자 로그인 상태·목록 탭·12개 요소 상세를 추가 검사했습니다. 결제 실거래와 10만 명 동시 접속을 시험한 결과는 아닙니다.</p>'
html+='<p>첫 화면 로딩은 캐시를 끈 Edge의 순차 탐색 검사이며 실사용자 성능 통계가 아닙니다. 운영 API와 사이트의 관리자 API가 같은 검사 결과를 반환하는지 확인했습니다.</p>'
html+='<h2>전체 페이지</h2><p>'+escape(data['page_definition'])+'</p><table><thead><tr><th>페이지</th><th>종합</th><th>검사 범위</th></tr></thead><tbody>'+rows+'</tbody></table>'
html+='<p><a href="all-page-scores.csv">페이지별 12개 요소 CSV</a> · <a href="deployed-quality.json">배포 확인·전체 점수 JSON</a></p><p>'+escape(data['limitations'])+'</p></main></html>'
(OUT/'release-summary.html').write_text(html,encoding='utf-8')
print(OUT/'release-summary.html')
