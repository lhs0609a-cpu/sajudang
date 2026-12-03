"""Recompute admin acceptance scores from published, inspectable QA evidence.

Never executes shell commands from HTTP. Publish new evidence with
tools/publish-quality95.py after running the browser and regression checks.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUBRIC = ROOT / 'seed/quality95-rubric.json'
EVIDENCE = ROOT / 'seed/quality95-evidence.json'


def number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value) and 0 <= value <= 100


def measure(rubric, evidence, routes=None):
    metrics = {k: v if number(v) else None for k, v in evidence.get('metrics', {}).items()}
    browser = {}
    authenticated = set()
    for page in evidence.get('pages', []):
        rows = page.get('evidence', [])
        expected = {(w, p) for w in (320, 390, 1366) for p in ('top', 'middle')}
        valid = (len(rows) == 6 and {(r.get('width'), r.get('position')) for r in rows} == expected
                 and all(len(r.get('criteria', [])) == 6 and all(type(c) is bool for c in r['criteria']) for r in rows))
        value = round(100 * sum(sum(r['criteria']) for r in rows) / 36, 2) if valid else None
        additional = page.get('additional_checks', [])
        if additional:
            value = min(value, round(100 * sum(additional) / len(additional), 2)) if value is not None and all(type(v) is bool for v in additional) else None
        if page.get('authenticated'):
            authenticated.add(page['name'])
            if page['name'] == '/admin' and len(additional) != 72:
                value = None
        browser[page['name']] = value
        metrics['page:' + page['name']] = value
    metrics['browser'] = min(browser.values()) if browser and all(v is not None for v in browser.values()) and evidence.get('browser_complete') else None
    # A missing measurement is never a passing score, even if other checks pass.
    def score(name, keys):
        values = {k: metrics.get(k) for k in dict.fromkeys(keys)}
        # Existence, length and DOM checks cannot measure whether prose answers
        # a reader's concern. Never rename those pass rates as semantic quality.
        if name in ('고민 적합성','개인화','일관성','추가 해석 가치','유료 가치'):
            values['meaning_review']=None
        missing = [k for k, v in values.items() if v is None]
        value = None if missing or not values else min(values.values())
        failed=any(v is not None and v<rubric['target'] for v in values.values())
        return {'name': name, 'score': value, 'metrics': values, 'unmeasured': missing,
                'status': 'fail' if failed else 'unmeasured' if value is None else 'pass'}

    dropout = []
    for i, (name, route, keys) in enumerate(rubric['dropout']):
        row = score(name, ['page:' + route, *keys, *(['journeys'] if i in (3, 4, 7, 9, 10, 12, 16) else [])])
        dropout.append({**row, 'route': route})
    quality = [score(name, [*keys, *(['journeys'] if i in (1, 2, 8, 11) else [])]) for i, (name, keys) in enumerate(rubric['quality'])]
    source_routes = sorted(set(routes if routes is not None else evidence.get('source_routes', [])))
    # Page files include query-driven screens and dynamic routes. Aggregate all
    # recorded states of that file instead of pretending its bare URL was tested.
    for route in source_routes:
        if route in browser:
            continue
        pattern = '^' + re.sub(r'\\\[[^]]+\\\]', '[^/]+', re.escape(route)) + '$'
        matching = [value for path, value in browser.items() if re.match(pattern, path.split('?')[0])]
        if matching:
            browser[route] = min(matching) if all(v is not None for v in matching) else None
            metrics['page:' + route] = browser[route]
    page_routes = sorted(set(browser) | set(source_routes))
    pages = []
    for route in page_routes:
        dimensions = []
        for i, (name, keys) in enumerate(rubric['quality']):
            # Shared regression evidence and route-specific DOM evidence are both
            # visible. These are not twelve independently observed UX outcomes.
            dimensions.append(score(name, ['page:' + route, *[k for k in keys if k != 'browser'],
                                            *(['journeys'] if i in (1, 2, 8, 11) else [])]))
        file_pattern = '^' + re.sub(r'\\\[[^]]+\\\]', '[^/]+', re.escape(route)) + '$'
        related = [r for r in dropout if r['route'] == route or
                   (route in source_routes and re.match(file_pattern, r['route'].split('?')[0]))]
        checks = dimensions + related
        complete = all(r['score'] is not None for r in checks)
        pages.append({'name': route, 'score': min(r['score'] for r in checks) if complete else None,
                      'dom_score': browser.get(route), 'quality': dimensions,
                      'status': 'fail' if any(r['status']=='fail' for r in checks) else 'unmeasured' if not complete else 'pass',
                      'scope': '로그인한 관리자 화면 검사' if route in authenticated else '로그인 전 화면만 검사' if route.startswith('/admin') else '없는 ID 상태만 검사' if route.startswith(('/s/', '/library/')) else '기록된 화면 상태의 DOM 검사',
                      'dropout': related})
    all_rows = dropout + quality + pages
    return {'target': rubric['target'], 'definition': rubric['score_definition'],
            'overall_score': min(r['score'] for r in all_rows) if all_rows and all(r['score'] is not None for r in all_rows) else None,
            'loading': evidence.get('loading'),
            'page_definition': '페이지 점수는 해당 경로의 DOM 검사, 공통 회귀 검사, 연결된 이탈 지점 검사 중 최저점입니다. 12개 요소의 공통 근거는 페이지별 독립 관찰이 아닙니다. 미검사 경로는 미측정으로 남습니다.',
            'dropout': dropout, 'quality': quality, 'pages': pages, 'source_routes': source_routes,
            'browser_criteria': rubric['browser_criteria'], 'limitations': rubric['limitations'].replace('관리자 페이지는 권한 없는 접근 화면만 검사한다.', '관리자 인증 여부와 검사한 상태는 페이지별 범위에 표시한다.') if authenticated else rubric['limitations'],
            'unmeasured': rubric['unmeasured'], 'measured_at': evidence.get('measured_at'),
            'published_at': evidence.get('published_at'), 'computed_at': datetime.now(timezone.utc).isoformat(),
            'revision': evidence.get('revision'), 'evidence_id': evidence.get('evidence_id'),
            'target_met': bool(all_rows) and all(r['status'] == 'pass' for r in all_rows),
            'counts': {s: sum(r['status'] == s for r in all_rows) for s in ('pass', 'fail', 'unmeasured')}}


def dashboard():
    rubric = json.loads(RUBRIC.read_text(encoding='utf-8'))
    warning = None
    try:
        evidence = json.loads(EVIDENCE.read_text(encoding='utf-8'))
    except (FileNotFoundError, ValueError):
        evidence = {}
        warning = '검사 결과가 없습니다. 품질 검사 후 결과를 발행해야 합니다.'
    if evidence and evidence.get('rubric_sha256') != hashlib.sha256(RUBRIC.read_bytes()).hexdigest():
        evidence = {'source_routes': evidence.get('source_routes', [])}
        warning = '평가 기준이 변경되었습니다. 이전 점수는 사용하지 않습니다. 다시 검사해 주세요.'
    from quality_revision import source_fingerprint
    current_revision=source_fingerprint()
    if evidence and evidence.get('source_sha256') != current_revision:
        evidence={'source_routes':evidence.get('source_routes',[]),
                  'measured_at':evidence.get('measured_at'),'revision':evidence.get('revision')}
        warning='이 검사 결과는 현재 코드와 같은 버전인지 확인되지 않았습니다. 이전 점수는 표시하지 않습니다.'
    app = ROOT / 'apps/web/app'
    routes = None
    if app.exists():
        routes = ['/' + '/'.join(p.parent.relative_to(app).parts) for p in app.rglob('page.tsx')]
    result = measure(rubric, evidence, routes)
    result['warning'] = warning
    result['source_sha256']=current_revision
    result['inventory_source'] = 'source' if routes is not None else 'published'
    result['refresh_help'] = '새 검사는 QA 도구로 실행한 뒤 tools/publish-quality95.py --scorecard <scorecard.json>으로 발행합니다. 새로고침은 발행된 근거로 점수를 재계산하며 브라우저 검사를 실행하지 않습니다.'
    return result
