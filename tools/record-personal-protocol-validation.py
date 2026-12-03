from pathlib import Path
from datetime import datetime,timezone
import json
root=Path(__file__).resolve().parents[1];out=root/'output/purchase-personal-20261016'
before=json.loads((root/'output/purchase-score-20261016/measurements.json').read_text(encoding='utf-8'))['summary']
after=json.loads((out/'measurements.json').read_text(encoding='utf-8'))['summary']
runtime=json.loads((out/'runtime-verification.json').read_text(encoding='utf-8'))
browser=json.loads((out/'production/browser-checks.json').read_text(encoding='utf-8'))
m=json.loads((out/'release-manifest.json').read_text(encoding='utf-8'))
assert runtime['runtime']['fingerprint']==m['fingerprint']
assert not browser['errors'] and len(browser['checks'])==3
m.update(deployed=True,api_image='registry.fly.io/sajudang-api:deployment-01M50ZWNJH471GZZVGSMTMG4H2',verified_at=datetime.now(timezone.utc).isoformat(),origin=browser['origin'])
(out/'release-manifest.json').write_text(json.dumps(m,indent=2),encoding='utf-8')
result=dict(target_quality_score=95,target_quality_score_verified=False,quality_score=None,user_purchase_intent=None,
  verification=dict(targeted_pytest_passed=226,role_reason_outcome_topic_combinations_checked=640,production_browser_widths=[x['width'] for x in browser['checks']],runtime=runtime['runtime'],actual_payment_executed=False),
  before=before,after=after,
  limitations=['Counts and duplicate ratios are descriptive metrics, not a quality or conversion score.','Exact paragraph matching is sensitive to paragraph boundaries; some reduction comes from combining an outcome sentence with its interpretation.','All initial sample limitations still apply.','40 saved generated cases compared; core excerpts and selected full paid/free texts read, not every paragraph manually reviewed.'])
(out/'validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'deployed':True,'tests':226,'target_verified':False,'fingerprint':m['fingerprint']}))
