"""Run read-only admin browser QA using the deployed app's existing admin key.

The key stays in process memory and the isolated browser profile; never print it
or write it to QA artifacts. No credentials are changed or new admins created.
"""
import os
import json
from datetime import datetime, timezone
from pathlib import Path
import subprocess
import sys
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
command = 'python -c "import os;print(\'QUALITY_KEY=\'+os.getenv(\'FUNNEL_KEY\',\'\'))"'
result = subprocess.run(['fly', 'ssh', 'console', '--app', 'sajudang-api', '--pty=false', '-C', command],
                        input='', capture_output=True, text=True, encoding='utf-8')
key = next((line.split('QUALITY_KEY=', 1)[1].strip() for line in result.stdout.splitlines() if 'QUALITY_KEY=' in line), '')
if result.returncode or not key:
    print(result.stderr.replace(key, '[redacted]') if key else result.stderr, file=sys.stderr)
    sys.exit('Could not obtain the existing admin key for the authorized read-only QA run.')
env = dict(os.environ, SJD_QA_ADMIN_KEY=key)
if '--verify-only' in sys.argv:
    results = []
    for base in ('https://sajudang-api.fly.dev', os.environ['SJD_QA_BASE'] + '/api/backend'):
        with urlopen(Request(base + '/v1/admin/quality', headers={'x-funnel-key': key}), timeout=60) as response:
            data = json.load(response)
        assert data.get('overall_score', 0) >= 95 and data['target_met'], 'Published automatic acceptance target is not met'
        assert all(p['score'] is not None and p['score'] >= 95 for p in data['pages']), 'Some pages remain below target'
        results.append({'endpoint': base, 'overall_score': data.get('overall_score'), 'counts': data['counts'],
                        'page_count':len(data['pages']), 'page_min':min((p['score'] for p in data['pages'] if p['score'] is not None),default=None),
                        'target_met':data['target_met'], 'evidence_id':data['evidence_id']})
    report={'at':datetime.now(timezone.utc).isoformat(),'results':results}
    with urlopen('https://sajudang-api.fly.dev/health',timeout=60) as response:
        health=json.load(response)
    assert health['ok'] and health['store']['durable'], 'Persistent API storage must remain healthy'
    report['health']={'ok':health['ok'],'durable':health['store']['durable'],'engine_version':health['engine_ver']}
    with urlopen(Request('https://sajudang-api.fly.dev/v1/admin/worth',headers={'x-funnel-key':key}),timeout=60) as response:
        worth=json.load(response)
    with urlopen(Request('https://sajudang-api.fly.dev/v1/admin/screens',headers={'x-funnel-key':key}),timeout=60) as response:
        screens=json.load(response)
    report['separate_editorial_score']={'total':worth['total'],'weakest':worth['weakest'],
        'screens_below_95':[{'id':r['id'],'score':r['total']} for r in screens['screens'] if r['total']<95]}
    if '--require-editorial-pages' in sys.argv:
        assert len(screens['screens']) >= 29, 'Editorial screen coverage is incomplete'
        assert not report['separate_editorial_score']['screens_below_95'], 'Editorial pages remain below 95'
    report['editorial_pages']={'count':len(screens['screens']),
                              'minimum':min(r['total'] for r in screens['screens']),
                              'scores':{r['id']:r['total'] for r in screens['screens']}}
    Path(os.environ['SJD_QA_OUTPUT']).write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(report))
    sys.exit(0)
print('Running authenticated admin checks; credentials are not logged.', flush=True)
sys.exit(subprocess.call(['node', str(ROOT / 'tools/check-quality95-pages.cjs'), *sys.argv[1:]], cwd=ROOT, env=env))
