"""Publish sanitized QA evidence for the authenticated admin dashboard.

Usage: py tools/publish-quality95.py --scorecard output/quality-95-review/scorecard.json
Run export-quality95.py first after refreshing the relevant QA results.
"""
import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'services/api'))
from quality_revision import source_fingerprint


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--scorecard', type=Path, required=True)
    args = parser.parse_args()
    raw = args.scorecard.read_bytes()
    card = json.loads(raw)
    rubric = ROOT / 'seed/quality95-rubric.json'
    digest = hashlib.sha256(rubric.read_bytes()).hexdigest()
    if card.get('rubric_sha256') != digest:
        parser.error('Rubric mismatch: export new results before publishing.')
    metrics = {}
    for key, row in card.get('population_validation', {}).get('scores', {}).items():
        metrics[key] = row.get('score')
    for key, row in card.get('tests', {}).items():
        metrics[key] = round(100 * row['passed'] / row['checked'], 2) if row.get('checked') else None
    journey = card.get('journeys', {})
    checks = journey.get('results', [])
    metrics['journeys'] = round(100 * sum(r.get('passed') is True for r in checks) / len(checks), 2) if checks and journey.get('complete') else None
    loading = card.get('loading', {})
    metrics['load_timing'] = loading.get('score') if loading.get('complete') else None
    # Source paths, personal inputs, raw API responses and access keys are never published.
    pages = [{'name': p['name'], 'evidence': p.get('evidence', []),
              'authenticated':p.get('authenticated',False), 'additional_checks':p.get('additional_checks',[])} for p in card.get('pages', [])]
    if card.get('source_sha256') != source_fingerprint(ROOT):
        parser.error('Source changed or source fingerprint missing: rerun and export QA before publishing.')
    data = {'version': 2, 'source_sha256':card['source_sha256'], 'rubric_sha256': digest, 'evidence_id': hashlib.sha256(raw).hexdigest(),
            'measured_at': card.get('measured_at'),
            'published_at': datetime.now(timezone.utc).isoformat(), 'revision': card.get('revision'),
            'source_routes': card.get('source_routes', []), 'pages': pages, 'metrics': metrics, 'loading': loading,
            'browser_complete': bool(pages) and all(p.get('complete') for p in card.get('pages', []))
            and any('browser' in r.get('metrics', {}) for r in card.get('quality', []))
            and all(r['metrics']['browser'] is not None for r in card.get('quality', []) if 'browser' in r.get('metrics', {}))}
    target = ROOT / 'seed/quality95-evidence.json'
    temporary = target.with_suffix('.tmp')
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
    temporary.replace(target)
    print(f'Published {len(pages)} route states; {len(metrics)} checks. No customer data included.')


if __name__ == '__main__':
    main()
