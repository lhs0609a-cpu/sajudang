"""Production smoke checks with explicitly marked QA analytics; never charges."""
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

api = 'https://sajudang-api.fly.dev'
site = 'https://saju.megaload.co.kr'

def request(url, data=None):
    req = Request(url, data=json.dumps(data).encode() if data is not None else None,
                  headers={'Content-Type': 'application/json', 'User-Agent': 'Sajudang-release-QA',
                           'Origin': site})
    with urlopen(req, timeout=60) as response:
        return json.load(response)

health = request(api + '/health')
assert health['ok'] and health['store']['durable']
assert health['engine_ver'] == '0.3.2', 'Preserve the already deployed calculation engine'
checks = []
for base in [api, site + '/api/backend']:
    sid = 'release_qa_' + uuid.uuid4().hex
    events = [dict(name='visit_context', screen='a1', sid=sid, n=26093001, yes=1),
              dict(name='situation_exposed', screen='a1', sid=sid, n=1, stage=0)]
    events += [dict(name='situation_answer', screen=screen, sid=sid, stage=stage)
               for screen, stage in [('a5b', 1), ('d0', 2), ('c2', 5)]]
    events += [dict(name='checkout_stage', screen='d1' if stage < 4 else 'd2',
                    sid=sid, stage=stage, n=1) for stage in [1, 2, 4, 5]]
    result = request(base + '/v1/events', {'events': events})
    assert result['recorded'] == len(events), result
    rejected = request(base + '/v1/events', {'events': [dict(name='payment_approved', screen='d3', sid=sid)]})
    assert rejected['recorded'] == 0, 'Client must not manufacture payment approval'
    checks.append({'endpoint': base, 'diagnostic_events_accepted': len(events), 'client_approval_rejected': True})
output = Path(__file__).resolve().parents[1] / 'output/conversion-implementation/production'
output.mkdir(parents=True, exist_ok=True)
result = {'checked_at': datetime.now(timezone.utc).isoformat(), 'site': site,
          'engine_version': health['engine_ver'], 'durable': True,
          'payments_enabled': health['payments'], 'actual_charge': False, 'checks': checks}
(output / 'api-checks.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf8')
print(json.dumps(result, ensure_ascii=False))
