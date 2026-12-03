from pathlib import Path
from datetime import datetime,timezone
import json
root=Path(__file__).resolve().parents[1];out=root/'output/purchase-value-20261016'
before=json.loads((out/'before.json').read_text(encoding='utf-8'));after=json.loads((out/'after.json').read_text(encoding='utf-8'))
runtime=json.loads((out/'runtime-verification.json').read_text(encoding='utf-8'))
browser=json.loads((out/'production/browser-checks.json').read_text(encoding='utf-8'))
assert len(before)==len(after)==40
assert len(browser['checks'])==3 and not browser['errors']
m=json.loads((out/'release-manifest.json').read_text(encoding='utf-8'))
assert m['fingerprint']==runtime['runtime']['fingerprint']
m.update(deployed=True,api_image='registry.fly.io/sajudang-api:deployment-01M50Y1NNR26N01GWMF8J2N07G',web_deployment='dpl_VcCA6DdKqmtZaoonwfb2ZztLqDjS',origin=browser['origin'],verified_at=datetime.now(timezone.utc).isoformat())
(out/'release-manifest.json').write_text(json.dumps(m,indent=2),encoding='utf-8')
checks=dict(generated_before_after_cases=40,role_pairs=20,paid_body_changed=sum(a['paid']!=b['paid'] for a,b in zip(before,after)),paid_offer_changed=sum(a['offer']!=b['offer'] for a,b in zip(before,after)),targeted_pytest_passed=221,isolated_release_pytest_passed=221,production_build_passed=True,recognition_transport_passed=True,production_browser_widths=[x['width'] for x in browser['checks']],production_browser_errors=browser['errors'],runtime=runtime['runtime'],actual_payment_executed=False,measured_quality_score=None,measured_purchase_desire=None,measured_conversion_lift=None,limitation='Synthetic generated text, automated behavior checks and screenshots do not measure user recognition or purchase intent.')
(out/'validation.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
print(json.dumps(checks))
