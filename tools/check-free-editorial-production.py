"""Verify deployed editorial output using synthetic inputs, without any payment."""
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'services/api'))
from engine.features import Features
from engine.report import build_report
from engine.evidence_packet import LENS_AXES
from engine.rule_reading import NAMES, VERSION

BASE = 'https://saju.megaload.co.kr'

def request(url, body=None):
    data = None if body is None else json.dumps(body).encode()
    with urlopen(Request(url, data=data, headers={'Content-Type': 'application/json', 'Origin': BASE}), timeout=60) as response:
        return json.load(response)

def api(path, body=None):
    return request(BASE+'/api/backend'+path, body)

health = request('https://sajudang-api.fly.dev/health')
assert health['ok'] and health['store']['durable']
assert request(BASE+'/api/sales-status')['ready']
chart = api('/v1/chart', dict(year=1993, month=11, day=25, hour=None, minute=None, sex='F', hour_known=False, birth_city='서울'))
features = Features(**chart['features'])
checks = []
pairs = list(dict.fromkeys([(lid, 'money') for lid in LENS_AXES]+[('pungun', c) for c in NAMES]))
for lid, concern in pairs:
    live = api('/v1/report', dict(chart_id=chart['chart_id'], lens_id=lid, concern=concern, tier='free'))
    expected = build_report(features, chart['chart_id'], lid, 'free', concern)
    assert live['reading_basis']['version'] == VERSION
    actual = {c['id']: c['reader_html'] for c in live['cuts']}
    for cut in expected['cuts']:
        assert actual[cut['id']] == cut['reader_html'], (lid, concern, cut['id'])
    assert all('reader_html' not in c and 'html' not in c for c in live['locked'])
    checks.append(dict(lens=lid, concern=concern, exact_local_match=True))
print('verified reports', len(checks), flush=True)
for topic in ({'choice5': 'pause'}, {'choice4': 'overloaded'}):
    live = api('/v1/report', dict(chart_id=chart['chart_id'], lens_id='pungun', concern='money', tier='free', extras={'topic': topic}))
    assert not live['practice']['suggestion_available'] and live['free_journey']['paid'] is None
unpaid = api('/v1/report', dict(chart_id=chart['chart_id'], lens_id='pungun', concern='money', tier='all', session_id='free-editorial-deploy-unpaid'))
assert unpaid['tier'] == 'free'
with urlopen(BASE+'/pay', timeout=30) as response:
    page = response.read().decode()
scripts = re.findall(r'<script[^>]+src="([^"]+\.js[^\"]*)"', page)
found = False
for src in scripts:
    if not src.startswith('/_next/'): continue
    with urlopen(BASE+src.replace('&amp;', '&'), timeout=30) as response:
        found = found or 'data-reading-part' in response.read().decode()
assert found, 'Updated web extraction code not present'
result = dict(checked_at=datetime.now(timezone.utc).isoformat(), url=BASE,
    web_deployment='dpl_87zjVV7f6qQTwcXTRQujYEUDRqjn',
    api_image='registry.fly.io/sajudang-api:deployment-01M4PWHMTYH0SJ6Q3194WZQ894',
    version=VERSION, reports=checks, rest_respected=True, unpaid_access_blocked=True,
    sales_ready=True, payments_live=health['payments_live'], durable_store=True,
    web_updated=True, actual_payment_executed=False, conversion_lift_measured=False)
(ROOT/'output/free-editorial-20261012/production-release.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps({k: v for k, v in result.items() if k != 'reports'}, ensure_ascii=False))
