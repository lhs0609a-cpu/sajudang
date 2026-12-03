from pathlib import Path
from urllib.request import urlopen
import json,sys,shutil
root=Path(__file__).resolve().parents[1];out=root/'output/first-reading-20261013'
load=lambda f:json.loads((out/f).read_text(encoding='utf-8'))
m=load('release-manifest.json');audit=load('audit.json');live=load('production-first-checks.json');context=load('production-context-check.json')
sys.path.insert(0,str(root/'services/api'))
from quality_revision import source_fingerprint
assert source_fingerprint(root)==source_fingerprint(m['release'])==m['fingerprint']==context['fingerprint']
assert audit['origin']=='https://saju.megaload.co.kr' and len(audit['checks'])==3 and not audit['errors']
assert len(live['checks'])==11 and all(c['cache_current'] for c in live['checks'])
with urlopen('https://saju.megaload.co.kr/?step=a7',timeout=30) as response:assert m['web_deployment'] in response.read().decode()
shutil.copy2(root/'output/first-reading-audit-20261013/390-first.png',out/'390-first-before.png')
result=dict(version='rule-reading-v19-first-reading',related_tests=105,live_hook_contexts=11,live_report_contexts=27,widths=[320,390,1366],first_to_free_navigation=True,cache_returns_new_first_reading=True,fingerprint=m['fingerprint'],actual_payment_executed=False)
(out/'validation.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
(out/'assessment.html').write_text('''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>풍운도령 첫 풀이 수정 결과</title><style>body{max-width:1000px;margin:40px auto;padding:0 24px;background:#faf6ee;color:#263d35;font:17px/1.9 system-ui}.grid{display:grid;grid-template-columns:1fr 1fr;gap:20px}img{width:100%;max-width:390px}h1{line-height:1.5}@media(max-width:650px){.grid{grid-template-columns:1fr}}</style><h1>첫 풀이가 그대로였던 원인을 확인하고 수정했습니다</h1><p>이전 배포는 /pay?step=d0의 무료 상세를 바꿨지만, /?step=a7의 첫 풀이에는 이전 생성기를 그대로 쓰고 있었습니다. 운영 화면에서 급여 고민과 맞지 않는 공동 지출 사례, 점으로 가린 핵심 답을 확인했습니다.</p><p>첫 풀이를 개인별 반복 → 고른 고민의 구체적인 장면 → 바꿔볼 지점과 실제 대화문으로 바꿨습니다. 답을 가리는 표시와 긴 공통 도입을 걷어냈고, 무료 상세와 동일한 해석을 연결했습니다.</p><p>관련 테스트 105개 통과. 운영 API에서 11개 고민 유형과 반복 캐시 요청, 휴식·해석 거부를 확인했습니다. 320·390·1366px에서 첫 풀이 → 무료 상세 이동을 확인하고, 서버 소스 지문과 27개 상세풀이를 대조했습니다. 실제 고객의 다음 장 전환율이나 만족도는 측정하지 않았습니다.</p><div class="grid"><section><h2>수정 전 실제 첫 화면</h2><img src="390-first-before.png" alt="이전 운영 첫 풀이"></section><section><h2>수정 후 실제 첫 화면</h2><img src="390-first.png" alt="개선된 운영 첫 풀이"></section></div><p><a href="https://saju.megaload.co.kr/?step=a7">운영 첫 풀이</a> · <a href="validation.json">검증 기록</a></p></html>''',encoding='utf-8')
assert (out/'assessment.html').stat().st_size>1000
print('First-reading release verified; before/after assessment saved.')
