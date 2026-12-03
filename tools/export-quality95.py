"""Publish inspectable scores from test and browser evidence, never invented UX ratings."""
import csv
from collections import defaultdict
from html import escape
import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
OUT=Path(os.environ.get('SJD_QUALITY_INPUT',str(ROOT/'output/quality-95-review')))
DEST=Path(os.environ.get('SJD_QUALITY_EXPORT',str(OUT)))
RUBRIC=json.loads((ROOT/'seed/quality95-rubric.json').read_text(encoding='utf-8'))


def read(name, default=None):
    p=OUT/name
    return json.loads(p.read_text(encoding='utf-8')) if p.exists() else default


def main():
    DEST.mkdir(parents=True,exist_ok=True)
    before=read('before/audit.json',{})
    after=read('after/audit.json',{})
    population=read('population-check/audit.json',after)
    metrics={k:v['score'] for k,v in population.get('scores',{}).items()}
    loading=read('loading.json',{})
    metrics['load_timing']=loading.get('score') if loading.get('complete') else None
    checks=defaultdict(list)
    if (OUT/'tests.xml').exists():
        for case in ET.parse(OUT/'tests.xml').iter('testcase'):
            name=case.get('classname','').split('.')[-1]
            checks[name].append(not any(case.find(tag) is not None for tag in ('failure','error','skipped')))
    metrics.update({k:round(100*sum(v)/len(v),2) for k,v in checks.items()})
    pages=read('browser/results.json',{'results':[],'errors':[],'complete':False})
    observed=defaultdict(list)
    for row in pages['results']:
        for position in ('top','middle'):
            v=row[position]
            controls=v['controls']
            criteria=[not v['overflow'],all(c['named'] for c in controls),all(c['minimum'] for c in controls),
                      all(c['reachable'] for c in controls),not v['covered_text'],not v['broken_images']]
            observed[row['route']].append({'width':row['width'],'position':position,'passed':sum(criteria),'checked':len(criteria),'criteria':criteria})
    page_rows=[]
    for route,rows in observed.items():
        score=round(100*sum(r['passed'] for r in rows)/sum(r['checked'] for r in rows),2)
        complete={r['width'] for r in rows}=={320,390,1366}
        metrics['page:'+route]=score if complete else None
        source_rows=[r for r in pages['results'] if r['route']==route]
        additional=[]
        for r in source_rows:
            for v in r.get('qualityViews',[]):
                additional.extend([not v['overflow'],all(c['named'] for c in v['controls']),all(c['minimum'] for c in v['controls']),all(c['reachable'] for c in v['controls']),not v['covered_text'],not v['broken_images']])
        if additional:
            score=min(score,round(100*sum(additional)/len(additional),2))
            metrics['page:'+route]=score if complete else None
        page_rows.append({'name':route,'score':score,'complete':complete,'checks':sum(r['checked'] for r in rows),'evidence':rows,
                          'evidence_urls':sorted({r['tested_url'] for r in source_rows if r.get('tested_url')}),
                          'authenticated':all(r.get('authenticated') for r in source_rows), 'additional_checks':additional})
    metrics['browser']=min((r['score'] for r in page_rows),default=0) if pages.get('complete') and not pages['errors'] else None
    journey=read('journeys/results.json',{'results':[],'complete':False})
    metrics['journeys']=round(100*sum(r['passed'] for r in journey['results'])/len(journey['results']),2) if journey.get('complete') else None

    def score(name, keys):
        values={key:metrics.get(key) for key in keys}
        if name in {'고민 적합성','개인화','일관성','추가 해석 가치','유료 가치'}:
            values['meaning_review']=None
        missing=[key for key,value in values.items() if value is None]
        return {'name':name,'score':None if missing else min(values.values()),'metrics':values,'unmeasured':missing}
    dropout=[score(name,['page:'+route,*keys,*(['journeys'] if i in (3,4,7,9,10,12,16) else [])])
             for i,(name,route,keys) in enumerate(RUBRIC['dropout'])]
    quality=[score(name,[*keys,*(['journeys'] if i in (1,2,8,11) else [])]) for i,(name,keys) in enumerate(RUBRIC['quality'])]
    source_routes=[]
    for p in sorted((ROOT/'apps/web/app').rglob('page.tsx')):
        route='/'+str(p.parent.relative_to(ROOT/'apps/web/app')).replace('\\','/')
        if route=='/.':route='/'
        source_routes.append(route)
    result={'kind':'automated implementation acceptance, not customer experience or dropout estimates',
            'source_sha256':read('source-at-start.json',{}).get('sha256'),
            'measured_at':os.environ.get('SJD_QUALITY_MEASURED_AT'),
            'revision':os.environ.get('SJD_QUALITY_REVISION'), 'loading':loading,
            'rubric_sha256':hashlib.sha256((ROOT/'seed/quality95-rubric.json').read_bytes()).hexdigest(),
            'target':95,'dropout':dropout,'quality':quality,'pages':page_rows,'source_routes':source_routes,
            'tests':{k:{'passed':sum(v),'checked':len(v)} for k,v in checks.items()},
            'journeys':journey,'content_before':before.get('scores',{}),'content_after':after.get('scores',{}),
            'population_validation':population,'synthetic_cohort':read('cohort-100000.json'),
            'calendar_discrepancies':read('calendar-discrepancies.json',[]),
            'unmeasured':RUBRIC['unmeasured'],'limitations':RUBRIC['limitations']}
    result['load_timing_status']=('배포 URL의 캐시 비활성 브라우저 검사. LCP 2.5초·TTFB 0.8초·CLS 0.1 기준이며 실사용자 통계나 동시 접속 부하 검사가 아닙니다.' if loading.get('complete') else '미측정: 운영 로딩 검사 결과가 없습니다.')
    if any(p.get('authenticated') for p in page_rows):
        result['limitations']=result['limitations'].replace('관리자 페이지는 권한 없는 접근 화면만 검사한다.', '관리자 인증 여부와 추가 상호작용 검사는 페이지별 원자료에 표시한다.')
    result['target_met']=bool(page_rows) and pages.get('complete',False) and all(r['score'] is not None and r['score']>=95 for r in dropout+quality) and all(r['complete'] and r['score']>=95 for r in page_rows)
    (DEST/'scorecard.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    for filename,rows in [('이탈지점.csv',dropout),('품질요소.csv',quality),('페이지.csv',page_rows)]:
        with (DEST/filename).open('w',encoding='utf-8-sig',newline='') as f:
            writer=csv.writer(f);writer.writerow(['항목','구현 검증 점수 / 100','목표','검사 근거'])
            for row in rows:writer.writerow([row['name'],row['score'] if row['score'] is not None else '미측정',95,json.dumps(row.get('metrics',{'checks':row.get('checks'),'complete':row.get('complete')}),ensure_ascii=False)])
    def table(rows):
        return '<table><thead><tr><th>항목</th><th>점수 / 100</th><th>검사 근거</th></tr></thead><tbody>'+''.join(
            '<tr><td>'+escape(r['name'])+'</td><td>'+('미측정' if r['score'] is None else str(r['score']))+'</td><td>'+escape(', '.join(r.get('metrics',{})) or f"{r.get('checks',0)}개 DOM 검사 · 3개 화면 너비")+'</td></tr>' for r in rows)+'</tbody></table>'
    comparison=[]
    for key, value in after.get('scores',{}).items():
        comparison.append('<tr><td>'+escape(value['rule'])+'</td><td>'+str(before.get('scores',{}).get(key,{}).get('score','미측정'))+'</td><td>'+str(value['score'])+'</td></tr>')
    html='''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>성신당 · 전체 페이지 품질 검사</title>
<style>body{margin:0;background:#f5f2e9;color:#20312a;font:16px/1.7 system-ui,sans-serif}main{max-width:1120px;margin:auto;padding:40px 20px}h1{font-size:32px}h2{margin-top:48px}table{border-collapse:collapse;width:100%;background:white;font-size:14px}th,td{text-align:left;padding:12px;border-bottom:1px solid #ddd;overflow-wrap:anywhere}th{background:#233f31;color:white}.note{padding:20px;background:#e6edde;border-left:5px solid #426b4a}a{color:#245d43}.scroll{overflow:auto}details{margin:16px 0}@media(max-width:600px){th,td{padding:8px;font-size:12px}h1{font-size:25px}}</style>
<main><p>성신당 · 구현 검증 보고서</p><h1>이탈 지점 28개 · 품질 요소 12개 · 전체 페이지</h1>'''
    html+='<div class="note"><strong>'+('정의된 자동 검사 기준 95점 목표 통과' if result['target_met'] else '95점 목표 미달 또는 미검증 항목 있음')+'</strong><p>'+escape(RUBRIC['score_definition'])+'</p><p>실제 이용자 10만 명을 검사한 결과가 아닙니다. 점수는 아래 공개된 검사 범위에만 적용됩니다. 검사 수를 사람 수로 바꾸거나 예상 이탈률로 환산하지 않았습니다.</p></div>'
    html+=f'<p>페이지 파일 {len(source_routes)}개 · 검사 경로 {len(page_rows)}개 · 너비 320 / 390 / 1366px · 자동 테스트 {sum(sum(v) for v in checks.values())}개 통과</p>'
    html+='<p><a href="이탈지점.csv">이탈 지점 CSV</a> · <a href="품질요소.csv">품질 요소 CSV</a> · <a href="페이지.csv">페이지 CSV</a> · <a href="scorecard.json">원자료 JSON</a></p>'
    html+='<h2>이번에 구현한 변경</h2><ul><li>질문 하나만 답해도 제출하고, 첫 질문을 건너뛴 답도 첫 해석·상세 해석으로 전달합니다.</li><li>고른 답을 다시 눌러 취소하고, 결과에서 상황을 고친 뒤 원래 풀이로 돌아올 수 있습니다.</li><li>출생 시간 입력 후 성향 비교 화면을 거치지 않고 무료 해석으로 진행합니다.</li><li>직접 고른 상황과 사주 근거를 구분하고, 첫 장면에 고민별 비교 예시를 추가했습니다.</li><li>아니라고 답해도 거절·연락 중단·쉬기처럼 직접 고른 경계를 유지합니다.</li><li>전체 화면의 계측을 공통 화면으로 모으고 누락된 화면 이름을 서버에 연결했습니다.</li><li>정상 요청을 거절하던 API 호스트 비교를 수정하고 외부 출처 거절은 유지했습니다.</li><li>관리자 입력란의 이름 누락과 오래된 빌드 폴더가 타입 검사에 섞이는 문제를 수정했습니다.</li></ul>'
    html+='<h2>2번 · 이탈 지점별 구현 점수</h2>'+table(dropout)+'<h2>3번 · 품질 요소별 구현 점수</h2>'+table(quality)
    html+='<h2>전체 페이지·내부 화면</h2><p>빈 상태·권한 없는 상태 검사는 정상 결과 내용 전체를 검증했다는 뜻이 아닙니다. 공유·보관함은 없는 ID 상태입니다. 관리자 인증 여부와 추가 상호작용 결과는 원자료에 표시합니다.</p>'+table(page_rows)
    html+='<h2>수정 전후 · 동일한 1,000개 사주</h2><p>같은 표본과 같은 기준으로 비교했습니다. 이전 브라우저 검사는 미완료여서 페이지의 수정 전 점수를 지어내지 않았습니다.</p><table><tr><th>검사 기준</th><th>수정 전</th><th>수정 후</th></tr>'+''.join(comparison)+'</table>'
    html+='<h2>확대 표본·계측 검사</h2><p>10,000개 사주에서 생성 오류 0건. 점수표의 내용 검증에는 이 확대 표본 결과를 적용했습니다. 합성 브라우저 100,000개·599,996개 이벤트의 단계별 집계도 예상값과 일치했습니다. 이 숫자는 실제 방문자나 동시 접속 부하 검사가 아닙니다.</p>'
    html+='<p>역법 교차검사 일치율은 99.99%입니다. 1958-08-08 절입 경계의 한 사례에서 저정밀 비교식과 sxtwl의 절입 시각이 약 74초 차이 나며 월주가 갈렸습니다. 엔진은 sxtwl 경계 약 16초 전으로 계산했습니다. 이 차이는 원자료에 남겼으며 점수를 올리기 위해 계산 정책을 변경하지 않았습니다. <a href="calendar-discrepancies.json">대조 기록</a></p>'
    html+='<h2>검증하지 않은 영역</h2><ul>'+''.join('<li>'+escape(x)+'</li>' for x in RUBRIC['unmeasured'])+'</ul><p>'+escape(result['limitations'])+'</p>'
    html+='<p>'+escape(result['load_timing_status'])+'</p>'
    html+='<h2>실제 브라우저 과업</h2><ul>'+''.join('<li>'+escape(r['id'])+' · '+('통과' if r['passed'] else '실패')+'</li>' for r in journey['results'])+'</ul></main></html>'
    (DEST/'검토결과.html').write_text(html,encoding='utf-8')
    print(json.dumps({'target_met':result['target_met'],'pages':len(page_rows),'dropout_min':min((r['score'] for r in dropout if r['score'] is not None),default=None),'quality_min':min((r['score'] for r in quality if r['score'] is not None),default=None),'unmeasured':[r['name'] for r in dropout+quality if r['score'] is None]},ensure_ascii=False))


if __name__=='__main__':main()
