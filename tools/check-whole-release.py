"""Check production reading content and purchase boundaries with synthetic input."""
from pathlib import Path
from datetime import datetime, timezone
from urllib.request import Request, urlopen
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / (sys.argv[1] if len(sys.argv)>1 else 'output/free-persuasion-20261012')
manifest = json.loads((OUT / 'release-manifest.json').read_text(encoding='utf-8'))
sys.path.insert(0, str(Path(manifest['release']) / 'services/api'))
from engine.features import Features
from engine.report import build_report
from engine.evidence_packet import LENS_AXES
from engine.rule_reading import VERSION, NAMES

BASE = 'https://saju.megaload.co.kr'


def request(url, body=None):
    data = None if body is None else json.dumps(body).encode()
    with urlopen(Request(url, data=data, headers={'Content-Type': 'application/json', 'Origin': BASE}), timeout=60) as response:
        return json.load(response)


def api(path, body=None):
    return request(BASE + '/api/backend' + path, body)


health = request('https://sajudang-api.fly.dev/health')
assert health['ok'] and health['store']['durable']
assert request(BASE + '/api/sales-status')['ready']
chart = api('/v1/chart', dict(year=1993, month=11, day=25, hour=None, minute=None, sex='F', hour_known=False, birth_city='서울'))
features = Features(**chart['features'])
checks = []
for lid, concern in dict.fromkeys([(lid, 'money') for lid in LENS_AXES] + [('pungun', c) for c in NAMES]):
    live = api('/v1/report', dict(chart_id=chart['chart_id'], lens_id=lid, concern=concern, tier='free'))
    expected = build_report(features, chart['chart_id'], lid, 'free', concern)
    assert live['reading_basis']['version'] == VERSION
    actual = {c['id']: c['reader_html'] for c in live['cuts']}
    for cut in expected['cuts']:
        assert actual[cut['id']] == cut['reader_html'], (lid, concern, cut['id'])
    assert live['free_journey'] == expected['free_journey'], (lid, concern, 'journey')
    assert live.get('free_workbench') == expected.get('free_workbench'), (lid, concern, 'free workbench')
    assert all('reader_html' not in c and 'html' not in c for c in live['locked'])
    checks.append(dict(lens=lid, concern=concern, exact_local_match=True))
print('Matched production content and continuation for', len(checks), 'reports.', flush=True)
for topic in ({'choice5': 'pause'}, {'choice4': 'overloaded'}):
    live = api('/v1/report', dict(chart_id=chart['chart_id'], lens_id='pungun', concern='work', tier='free', extras={'topic': topic}))
    assert not live['practice']['suggestion_available'] and live['free_journey']['paid'] is None
    core = next(c for c in live['cuts'] if c['id'] == 'spine_depth')
    assert 'brief-recognition' not in core['html'] and 'brief-action' not in core['html']
unpaid = api('/v1/report', dict(chart_id=chart['chart_id'], lens_id='pungun', concern='money', tier='all', session_id='free-persuasion-deploy-unpaid'))
assert unpaid['tier'] == 'free'
assert unpaid.get('decision_workbench') is None
assert unpaid.get('free_workbench') is None
assert {c['id'] for c in unpaid['cuts']}=={'chart','spine_depth'}
with urlopen(BASE + '/pay?step=d0', timeout=30) as response:
    page = response.read().decode()
assert manifest['web_deployment'] in page
scripts = re.findall(r'<script[^>]+src="([^"]+\.js[^\"]*)"', page)
found = False
for src in scripts:
    if src.startswith('/_next/'):
        with urlopen(BASE + src.replace('&amp;', '&'), timeout=30) as response:
            found = found or '두 선택의 판단 기준과 가격 보기' in response.read().decode()
assert found, 'New continuation component not found in production bundle'
result = dict(checked_at=datetime.now(timezone.utc).isoformat(), url=BASE, version=VERSION,
              fingerprint=manifest['fingerprint'], web_deployment=manifest['web_deployment'],
              reports=checks, rest_respected=True, unpaid_access_blocked=True,
              sales_ready=True, web_updated=True, actual_payment_executed=False)
(OUT / 'production-release.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
print('Production checks passed.')
