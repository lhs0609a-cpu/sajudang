"""Read-only production verification and a concise visual handoff."""
from pathlib import Path
import os,json,subprocess,shlex,uuid
import httpx
out=Path(os.environ['LOCALAPPDATA'])/'sajudang-value-journey-review-20261007'
manifest=json.loads((out/'release-manifest.json').read_text(encoding='utf-8'))
deployment='dpl_4xRpHTQSp4zbUyttSPGDF6J2sCNy'
code="import sys,json;sys.path.insert(0,'/app/services/api');from quality_revision import source_fingerprint;print(json.dumps({'revision':source_fingerprint()}))"
r=subprocess.run(['fly.exe','ssh','console','--app','sajudang-api','-C','python -c '+shlex.quote(code)],capture_output=True,text=True,encoding='utf-8',timeout=60,creationflags=subprocess.CREATE_NO_WINDOW)
assert r.returncode==0,r.stderr
live=next(json.loads(x) for x in r.stdout.splitlines() if x.startswith('{'))
assert live['revision']==manifest['fingerprint'],live
with httpx.Client(timeout=40,follow_redirects=True,headers={'Origin':'https://saju.megaload.co.kr'}) as client:
 page=client.get('https://saju.megaload.co.kr/pay?step=d0')
 assert page.status_code==200 and deployment in page.text
 assert client.get('https://sajudang-api.fly.dev/health').json()['ok']
 api='https://saju.megaload.co.kr/api/backend'
 chart=client.post(api+'/v1/chart',json={'year':1993,'month':11,'day':25,'hour':None,'minute':None,'sex':'F','hour_known':False,'birth_city':'서울'})
 chart.raise_for_status()
 report=client.post(api+'/v1/report',json={'chart_id':chart.json()['chart_id'],'lens_id':'pungun','tier':'free','session_id':str(uuid.uuid4()),'concern':'money','extras':{'topic':{'choice':'pay','choice3':'keep','choice4':'ready','choice5':'compare'}}})
 report.raise_for_status();body=report.json()
 assert any(c['id']=='spine_depth' for c in body['cuts'])
 assert body['free_journey']['paid']['chapter_id'] not in [c['id'] for c in body['cuts']]
 live.update(url='https://saju.megaload.co.kr',web=deployment,api_image='registry.fly.io/sajudang-api:deployment-01M49T3KWHAH94XZPNGZ93YA4T',health_ok=True,free_report_ok=True,paid_chapter_locked=True)
for filename,key in [('app-browser-check.json','checks'),('journey-browser-check.json','copyChecks'),('personal-browser-check.json','personalChecks')]:
 data=json.loads((out/filename).read_text(encoding='utf-8'));assert not data['errors'];live[key]=len(data[key])
live['value_checks']=json.loads((out/'value-browser-check.json').read_text(encoding='utf-8'))
live['limits']='No real charge, conversion-rate measurement or monetary-value multiplier validation. Notes are local to this browser.'
(out/'production-release.json').write_text(json.dumps(live,ensure_ascii=False,indent=2),encoding='utf-8')
images=[('390-journey-home.png','첫 방문 · 받을 내용부터'),('390-journey-lobby.png','상담자 · 고민에 맞는 질문 비교'),('390-value-note.png','무료 풀이 · 실제 답과 행동'),('390-paid-next.png','다음 질문 · 하나에 집중'),('390-selected-checkout.png','결제 안내 · 선택한 질문의 본문 일부'),('390-paid-answer.png','유료 결과 · 해당 질문의 답부터'),('390-saved-note.png','보관함 · 내 조건과 함께 재열람')]
cards=''.join(f'<figure><img src="{p}" loading="lazy" alt="{label}"><figcaption>{label}</figcaption></figure>' for p,label in images)
html='''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>성신당 · 읽은 답을 선택에 쓰는 여정</title><style>body{background:#111b15;color:#eee4ca;font:17px/1.8 system-ui;max-width:1200px;margin:auto;padding:32px}h1{line-height:1.3}a{color:#ead196}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:24px}figure{margin:0;background:#1b281e;padding:12px;border-radius:16px}img{width:100%;border-radius:10px}figcaption{padding:12px}li{margin:12px 0}small{color:#b6c0ac}</style>
<h1>읽은 순간의 공감에서,<br>다시 꺼내 쓰는 답까지</h1><p>2026-10-07 운영 반영 · <a href="https://saju.megaload.co.kr">성신당 열기</a></p>
<ol><li><b>첫 방문과 상담자 선택:</b> 받을 답·근거·선택 노트를 먼저 보여주고, 고른 고민에 맞는 질문으로 상담자를 비교합니다.</li><li><b>무료 풀이:</b> 실제 사주 해석의 핵심 답과 행동을 충분히 읽습니다. 다음 유료 질문 하나를 먼저 보여주고, 다른 경로는 펼쳐볼 수 있습니다.</li><li><b>결제 안내:</b> 방금 고른 질문과 해당 본문의 실제 첫 부분을 유지합니다. 선택한 상품에 그 항목이 없으면 포함되지 않는다고 알립니다.</li><li><b>유료 결과:</b> 선택한 질문의 답을 앞에 놓습니다. 서버에서 열람이 허용된 본문만 사용합니다.</li><li><b>재사용:</b> 답·근거·예외와 직접 확인한 조건·다음 행동·다시 볼 질문을 저장하고 파일로 받습니다. 노트는 이 브라우저에 최대 20개이며 계정 동기화는 지원하지 않습니다.</li></ol>
<p><b>검증:</b> 타입 검사·운영 빌드, 저장·접근 경계 단위 검사, 결제 어댑터 모의 검사 통과. 320·390·1366px에서 7개 고민의 무료 동선과 주요 페이지를 확인했습니다. 노트 저장·보관함 재열람·질문 일치·잠긴 본문 비노출을 검증했습니다.</p><p><small>유료 화면 검사는 실제 엔진으로 만든 격리된 테스트 응답을 사용했습니다. 실제 결제, 전환율 상승, 가격 대비 배수 가치를 검증한 결과는 아닙니다.</small></p><div class="grid">'''+cards+'''</div><p><a href="production-release.json">운영 버전·검증 기록</a> · <a href="value-browser-check.json">신규 기능 검사</a></p></html>'''
(out/'value-journey.html').write_text(html,encoding='utf-8')
# Remove the obsolete failed run record only after the successful checks above.
(out/'app-browser-failure.json').unlink(missing_ok=True)
print(json.dumps(live,ensure_ascii=True))
