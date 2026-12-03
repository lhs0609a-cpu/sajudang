"""Verify the promoted build and save a reviewable release record."""
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
from datetime import datetime, timezone
from html import escape
import httpx

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/first-reading-teaser-20261004'
DEPLOYMENT='dpl_FNq57NgQP8G9YQ9q5CuxovZKGVcZ'
manifest=json.loads((OUT/'release-manifest.json').read_text())
code="import sys,json;sys.path.insert(0,'/app/services/api');from quality_revision import source_fingerprint;from engine.concern_reading import VERSION;print(json.dumps({'revision':source_fingerprint(),'version':VERSION}))"
result=subprocess.run(['fly.exe','ssh','console','--app','sajudang-api','-C','python -c '+shlex.quote(code)],capture_output=True,text=True,encoding='utf-8',timeout=60,creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0)
assert result.returncode==0,result.stderr
release=next(json.loads(line) for line in result.stdout.splitlines() if line.startswith('{'))
assert release['revision']==manifest['revision'],release
with httpx.Client(timeout=30) as client:
    page=client.get('https://saju.megaload.co.kr/?step=a7')
    assert page.status_code==200 and DEPLOYMENT in page.text
    health=client.get('https://sajudang-api.fly.dev/health').json()
    assert health['ok'] and health['store']['durable'] and health['payments_live']
browser=json.loads((OUT/'production-browser-check.json').read_text())
assert not browser['errors'] and len(browser['checks'])==14
release.update(frontend=DEPLOYMENT,production_promoted=True,
    verified_at=datetime.now(timezone.utc).isoformat(),
    health={'ok':True,'durable':True,'payments_live':True},
    tests_passed=1035,browser=browser,conversion_improvement_measured=False)
(OUT/'production-release.json').write_text(json.dumps(release,indent=2),encoding='utf-8')
sys.path.insert(0,str(ROOT/'services/api'))
from engine.first_reading_teaser import QUESTIONS,CHARACTER_QUESTIONS
from engine.concern_reading import NAMES
from engine.lens import public
rows=''.join('<tr><th>'+escape(NAMES[k])+'</th><td>'+escape(v[0])+'</td><td>'+escape(v[1])+'</td></tr>' for k,v in QUESTIONS.items())
characters=''.join('<li><b>'+escape(public(k)['name'])+'</b> · '+escape(v)+'</li>' for k,v in CHARACTER_QUESTIONS.items())
html='''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>첫 풀이 공개 단계 개편</title>
<style>body{max-width:1080px;margin:40px auto;padding:0 24px;background:#f6f3eb;color:#25352a;font:16px/1.85 system-ui}h1,h2{line-height:1.4}table{width:100%;border-collapse:collapse}td,th{padding:14px;border-bottom:1px solid #ccc;text-align:left}img{max-width:100%;border-radius:12px}.shots{display:grid;grid-template-columns:1fr 1fr;gap:24px}li{margin:10px 0}a{color:#365941}@media(max-width:600px){.shots{grid-template-columns:1fr}td,th{padding:7px;font-size:13px}}</style>
<h1>첫 풀이에서 궁금하게, 무료에서 답을, 유료에서 더 깊게</h1>
<p>20명 캐릭터 · 7개 고민에 적용하고 운영 배포를 완료했습니다. 자동 테스트 1,035개와 실제 운영 모바일·PC의 14가지 고민 흐름을 확인했습니다. 실제 구매는 실행하지 않았습니다. 전환율 상승을 측정한 결과는 아직 없습니다.</p>
<p><a href="https://saju.megaload.co.kr/?step=a7&admin=1">운영 첫 풀이 · 플로우 패널</a></p>
<ol><li><b>첫 풀이:</b> 기회, 놓치기 쉬운 조건, 상담자의 핵심 질문을 한 화면 흐름에서 예고합니다. 답과 돈의 해당 연도는 마스킹하며 원문을 응답·DOM·접근성 문구에 넣지 않습니다.</li>
<li><b>무료 상세:</b> 앞서 던진 질문에 실제 답을 제공합니다. 상황, 판단 기준, 근거를 이어 읽습니다. 돈의 연도는 전통 해석의 기준을 함께 설명하며 수익 예측으로 제시하지 않습니다.</li>
<li><b>유료 연결:</b> 실제 잠긴 챕터의 질문과 첫 문장을 공개하고 나머지 답을 가립니다. 해당 질문을 결제 안내까지 유지합니다. 쉬기 선택, 무료 전용 캐릭터, 진료 관련 응답에서는 기존 유료 권유 제한을 유지합니다.</li></ol>
<h2>고민별 예고</h2><table><thead><tr><th>고민</th><th>기회·가능성</th><th>놓치기 쉬운 조건</th></tr></thead><tbody>'''+rows+'''</tbody></table>
<h2>캐릭터별 마지막 질문</h2><ul>'''+characters+'''</ul><h2>운영 모바일 화면 · 합성 입력</h2><div class="shots"><figure><img src="390-production-first.png" alt="답을 가린 돈 첫 풀이"><figcaption>첫 풀이: 질문과 마스킹</figcaption></figure><figure><img src="390-production-free.png" alt="무료 상세에서 공개한 답"><figcaption>무료 상세: 앞서 가린 답 공개</figcaption></figure></div></html>'''
(OUT/'review.html').write_text(html,encoding='utf-8')
print(json.dumps({'deployed':True,'revision':release['revision'],'tests':1035,'browser_checks':14}))
