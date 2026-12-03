from pathlib import Path
import os,json,subprocess,shlex
import httpx
out=Path(os.environ['LOCALAPPDATA'])/'sajudang-conversion-review-20261007'
manifest=json.loads((out/'release-manifest.json').read_text(encoding='utf-8'))
code="import sys,json;sys.path.insert(0,'/app/services/api');from quality_revision import source_fingerprint;import free_conversion,analytics,store;print(json.dumps({'revision':source_fingerprint(),'experiment':free_conversion.summary(analytics._rows(),[o for _,o in store.scan('order:',limit=100000) if o])}))"
r=subprocess.run(['fly.exe','ssh','console','--app','sajudang-api','-C','python -c '+shlex.quote(code)],capture_output=True,text=True,encoding='utf-8',timeout=60,creationflags=subprocess.CREATE_NO_WINDOW)
assert r.returncode==0,r.stderr
live=next(json.loads(x) for x in r.stdout.splitlines() if x.startswith('{'))
assert live['revision']==manifest['fingerprint'],live['revision']
deployment='dpl_2QJQauKvReujad4YTzEWsydgH1HJ'
with httpx.Client(timeout=35,follow_redirects=True) as client:
 page=client.get('https://saju.megaload.co.kr/pay?step=d0');assert page.status_code==200 and deployment in page.text
 assert client.get('https://sajudang-api.fly.dev/health').json()['ok']
 denied=client.get('https://saju.megaload.co.kr/api/backend/v1/experiments/free-reading');assert denied.status_code in (401,403,503),denied.status_code
 sales=client.get('https://saju.megaload.co.kr/api/sales-status').json();assert sales['ready'] is True
live.update(url='https://saju.megaload.co.kr',web=deployment,admin_statistics_protected=True,sales_ready=True,tests=43)
browser=json.loads((out/'experiment-browser-check.json').read_text(encoding='utf-8'));assert not browser['errors'] and len(browser['checks'])==6
live['browser_cases']=6
(out/'production-release.json').write_text(json.dumps(live,ensure_ascii=False,indent=2),encoding='utf-8')
baseline=json.loads((out/'baseline.json').read_text(encoding='utf-8'))
page='''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>무료 풀이 전환 검증</title><style>body{background:#111b15;color:#eee5cf;font:17px/1.9 system-ui;max-width:1100px;margin:auto;padding:30px}h1{line-height:1.4}a{color:#e8ce91}.cards{display:grid;grid-template-columns:1fr 1fr;gap:24px}figure{margin:0;padding:16px;background:#1b291f;border-radius:16px}img{width:100%}table{border-collapse:collapse;width:100%}td,th{border-bottom:1px solid #6d7754;padding:12px;text-align:left}@media(max-width:650px){.cards{grid-template-columns:1fr}}</style>
<h1>“길다”에서 “내 이야기다”로.<br>구매 효과는 실제 주문으로 검증합니다.</h1>
<p><a href="https://saju.megaload.co.kr">운영 사이트</a> · <a href="https://saju.megaload.co.kr/admin">관리자 실험 집계</a></p>
<h2>먼저 확인한 기준선</h2><p>최근 30일 기록에서 무료 상세 화면에 도달한 익명 브라우저 25개, 7일 관찰이 끝난 브라우저 25개, 연결된 승인 구매 0건입니다. 결제 서비스는 현재 연결되어 있습니다. QA 표시가 있는 브라우저는 제외했지만 표시되지 않은 내부 방문이나 추적 누락까지 없다고 보장할 수는 없습니다.</p><p><b>0/25는 관측 기록이며, 본문이 구매를 막았다는 인과 증거도 개선 성공의 증거도 아닙니다.</b> 표본이 작아 실제 구매율이나 개선 폭을 확정하지 않습니다.</p>
<h2>이번 실험이 바꾸는 것</h2><p>A는 현재 무료 본문입니다. B는 같은 사주에서 이미 계산해 선택된 결론·속사정·생활 장면·반복되는 손해를 첫 부분에 모아 보여줍니다. 이름을 넣거나 출생일 해시로 문장을 돌리지 않습니다. 두 군은 무료 전체 본문·상품·가격·결제 조건이 같습니다.</p><div class="cards"><figure><img src="390-experiment-0.png" alt="현재 본문 A"><figcaption>A · 현재 본문</figcaption></figure><figure><img src="390-experiment-1.png" alt="사주별 구체적 장면을 먼저 제시하는 B"><figcaption>B · 사주별 장면을 먼저 제시</figcaption></figure></div>
<h2>무엇을 성공으로 볼지</h2><table><tr><th>지표</th><th>의미와 한계</th></tr><tr><td>구체적으로 닮았다는 응답</td><td>자발적 설문 응답자의 체감. 전체 방문자의 평가로 일반화하지 않습니다.</td></tr><tr><td>더 읽고 싶다는 응답</td><td>관심의 자기보고. 실제 결제와 구분합니다.</td></tr><tr><td>선택 질문 가격 클릭</td><td>풍운도령의 다음 질문에서 가격을 확인한 행동입니다.</td></tr><tr><td>7일 내 승인 구매율</td><td>첫 노출 이후 풍운도령 단건 또는 전체 해석을 구매한 브라우저 / 7일 관찰을 마친 브라우저. 서버 승인 주문만 인정합니다.</td></tr><tr><td>환불·순매출</td><td>환불 주문도 최초 구매에는 남기되 순매출에서 차감합니다. 수수료·세금 차감 전입니다.</td></tr></table>
<h2>판단 규칙</h2><p>2026-10-07~2026-11-04 UTC 모집, 각 7일 관찰, 11월 11일 이후 최종 검토입니다. 익명 브라우저에 50:50 고정 배정합니다. 두 군의 같은 위치가 보일 때 분모에 포함하고 체류시간으로 군을 골라내지 않습니다. 군당 5,000명 미만이거나 배정 비율·주문 집계 범위에 문제가 있으면 검증 불충분으로 남깁니다. 매일의 작은 변동으로 승자를 정하지 않습니다.</p><p>2%에서 3%로의 +50% 상대 개선은 표본 계획을 위한 가정과 사업 목표이며, 실제 기준선이나 관측 효과가 아닙니다. 현재의 낮은 유입량이 유지된다면 모집 기간 안에 필요한 표본을 확보하지 못할 수 있습니다. 충분한 표본과 구매가 쌓이기 전에는 “전환율이 크게 늘었다”고 발표할 수 없습니다.</p>
<h2>검증 범위</h2><p>서버 집계·개인정보 제외·환불·관찰 기간·재노출 중복·QA 제외 검사 43개, 실제 후보 화면의 두 군 × 세 화면 크기 검사 6개를 통과했습니다. 브라우저 검사는 격리된 API를 사용했고 실제 결제는 하지 않았습니다. 운영 버전과 결제 연결, 관리자 통계의 접근 제한을 확인했습니다.</p><p><a href="baseline.json">기준선 기록</a> · <a href="experiment-browser-check.json">화면·이벤트 검사</a> · <a href="production-release.json">운영 버전과 현재 집계</a></p></html>'''
(out/'conversion-experiment.html').write_text(page,encoding='utf-8')
print(json.dumps({'revision':live['revision'],'web':deployment,'status':live['experiment']['decision'],'exposed':[g['exposed'] for g in live['experiment']['groups']],'sales_ready':True,'statistics_protected':True,'output':str(out)}))
