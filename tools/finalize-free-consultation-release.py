"""Record verified production release and refresh the review bundle status."""
from pathlib import Path
from datetime import datetime, timezone
import json
import httpx

OUT = Path(__file__).resolve().parents[1] / 'output/free-consultation-20261004'
DEPLOYMENT = 'dpl_2QewqJ2RdC6EXq5gjNkxZtApJuKA'
with httpx.Client(timeout=30) as client:
    page = client.get('https://saju.megaload.co.kr/pay?step=d0&admin=1')
    assert page.status_code == 200 and DEPLOYMENT in page.text
    health = client.get('https://sajudang-api.fly.dev/health').json()
    assert health['ok'] and health['store']['durable']
release = json.loads((OUT / 'production-api-check.json').read_text())
browser = json.loads((OUT / 'production-browser-check.json').read_text())
assert not browser['errors'] and browser['flowPanel'] and len(browser['checks']) == 2
release.update(
    frontend=DEPLOYMENT,
    api_image='registry.fly.io/sajudang-api:deployment-01M42XH504P78Y144H7WEQ762K',
    url='https://saju.megaload.co.kr',
    flow_url='https://saju.megaload.co.kr/pay?step=d0&admin=1',
    production_promoted=True,
    verified_at=datetime.now(timezone.utc).isoformat(),
    browser_verification=browser,
)
(OUT / 'production-release.json').write_text(json.dumps(release, indent=2), encoding='utf-8')
status = json.loads((OUT / 'implementation-status.json').read_text())
status.update(state='deployed and verified on production', production_verification=release)
status['content']['production_deployed'] = True
(OUT / 'implementation-status.json').write_text(json.dumps(status, indent=2), encoding='utf-8')
content = json.loads((OUT / 'content-check.json').read_text())
content['production_deployed'] = True
(OUT / 'content-check.json').write_text(json.dumps(content, indent=2), encoding='utf-8')
review = (OUT / 'review.html').read_text(encoding='utf-8')
review = review.replace('운영 배포본이나 이용자 만족도 측정 결과가 아닙니다.', '운영 배포를 완료하고 모바일·PC에서 확인했습니다. 아래 예시는 합성 입력으로 만든 검토 자료이며 이용자 만족도를 측정한 결과는 아닙니다.')
review = review.replace('http://127.0.0.1:3046/pay?step=d0&admin=1', release['flow_url'])
review = review.replace('href="1366-flow-panel.png"', 'href="https://saju.megaload.co.kr/pay?step=d0&admin=1"')
(OUT / 'review.html').write_text(review, encoding='utf-8')
print(json.dumps({'deployed': True, 'frontend': DEPLOYMENT, 'revision': release['revision'], 'browser_errors': browser['errors']}))
