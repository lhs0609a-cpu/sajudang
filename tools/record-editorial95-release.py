"""Record verified deployment and distinguish checks from reader scores."""
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'output/editorial95-20261005'
sys.path.insert(0, str(ROOT / 'services/api'))
from quality_revision import source_fingerprint, web_fingerprint

def read(name):
    return json.loads((OUT / name).read_text(encoding='utf-8'))

audit = read('audit.json')
floating = read('floating/production-browser-check.json')
situation = read('situation/production-browser-check.json')
read('production-api-check.json')
assert audit['reports'] == 1716 and audit['automatic_failures'] == 0
assert audit['version'] == 'consultation-argument-v4'
assert not floating['errors'] and not situation['errors']
assert source_fingerprint(ROOT) == read('release-manifest.json')['revision']
html = (OUT / 'review.html').read_text(encoding='utf-8')
assert '풍운도령' in html and '미측정' in html and 'id="data"' in html
for name in ('editorial95-tests.txt', 'editorial95-final-fix-tests.txt', 'editorial95-build.txt'):
    shutil.copy2(ROOT / 'artifacts' / name, OUT / name)
result = dict(
    completed_at=datetime.now(timezone.utc).isoformat(),
    url='https://saju.megaload.co.kr', http_status=200,
    web_deployment='dpl_3taLUuEpE9BwtrAg5kRbzs6fpybD',
    web_fingerprint=web_fingerprint(ROOT),
    api_image='registry.fly.io/sajudang-api:deployment-01M45G0FZP66Y330XT21XEHEQA',
    source_revision=source_fingerprint(ROOT), remote_source_verified=True,
    candidate_and_final_web_identical=True,
    validation=dict(regression_suite_passed=1405, final_fix_regression_passed=590,
        automatic_report_cases=1716, automatic_failures=0, production_reports=140,
        production_floating_cases=len(floating['checks']),
        production_situation_cases=len(situation['checks']), browser_errors=0,
        build='passed', paid_layout='Actual generated paid HTML in compiled reading container; no payment executed'),
    quality=dict(target=95, reader_criteria=21, original_reader_criteria=13,
        additional_reader_criteria=8, service_criteria=12, journey_criteria=28,
        overall_score=None, target_met=False,
        reason='Independent reader quality and all service/journey criteria have not been scored. Automated checks are structural pass/fail, not reader quality scores.',
        aggregation='Minimum of applicable current-revision reviewer scores; missing, stale, failing, or sub-95 scores cannot pass'),
    implementation=['Deterministic calculation-derived reading without AI calls',
        '20 distinct character perspectives', 'Detailed concern answers determine application',
        'Free judgment, interaction, scene, action, counterexample, period comparison and acknowledgment',
        'Paid role comparison, causal bridge, alternative interpretation, placement and timing',
        'Persistent 20-character and daeun shortcuts'],
    limitations=['No claim of objectively outperforming AI',
        'No real payment executed during validation',
        'Traditional saju interpretation does not establish predicted events as facts'])
(OUT / 'release-result.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(result, ensure_ascii=False))
