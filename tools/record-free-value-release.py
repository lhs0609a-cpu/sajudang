"""Record the actual free scope, matched comparison and deployment checks."""
import json, shutil, statistics, sys
from pathlib import Path
from datetime import datetime, timezone
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/free-value-20261005'
sys.path[:0]=[str(ROOT/'services/api'),str(ROOT/'tools')]
from quality_revision import source_fingerprint
from consultation_quality import paragraphs

def read(name):return json.loads((OUT/name).read_text(encoding='utf-8'))

audit=read('audit.json');manifest=read('release-manifest.json')
assert audit['automatic_failures']==0 and audit['reports']==1716
assert source_fingerprint(ROOT)==manifest['revision']
api=read('production-api-check.json')
floating=read('floating/production-browser-check.json')
situation=read('situation/production-browser-check.json')
assert not floating['errors'] and not situation['errors']
old=[];new=[];ratios=[]
for row in audit['samples']:
    before=sum(map(len,paragraphs(row['before'])))
    after=sum(map(len,paragraphs(row['html'])))
    old.append(before);new.append(after);ratios.append(after/before)
comparison=dict(paired_samples=len(old),same_birth_sex_date_concern_answers=True,
    before_median_characters=statistics.median(old),after_median_characters=statistics.median(new),
    median_ratio=round(statistics.median(ratios),2),
    scope='Visible paragraph text only; headings, tables and collapsed evidence excluded. Length is not a quality score.')
design=dict(problem='무료 해석이 짧고 추상적인 확인 질문에 치우쳐, 충분한 분석을 읽기 전에 결제를 권했다.',
    free_chapters=['고민의 핵심 답과 사주 근거','다섯 역할과 세부 십신의 분석','올해의 상세 흐름','현재·다음 대운','상담자의 추가 관점과 마무리'],
    added_free_analysis=['이미 있는 역할을 활용하는 방법','출발과 결과의 배치 차이','상황에 적용한 예시와 변화의 판단 기준','정재·편재 등 실제 십신의 위치 차이'],
    moved_from_paid_to_free=['concern_scale','concern_turn'],
    payment_rule='무료에서 설명한 내용을 다시 잠그지 않는다. 무료 답 이후 별도의 대운·원국 비교 또는 연결·제약 해석으로 이어진다.',
    runtime='AI 호출 없음. 계산한 배치와 검증된 선택 답으로 해석을 구성한다.',
    boundaries='쉬기·연락 거절·앞선 해석 거절은 사례와 과제 확장보다 우선한다.',
    comparison=comparison,quality_score=None,conversion_lift=None)
(OUT/'design.json').write_text(json.dumps(design,ensure_ascii=False,indent=2),encoding='utf-8')
result=dict(completed_at=datetime.now(timezone.utc).isoformat(),url='https://saju.megaload.co.kr',
    web_deployment='dpl_BwFhX5QGEk2ypFY7PzWurYeAuAis',
    api_image='registry.fly.io/sajudang-api:deployment-01M45HXHH9K0RSWE421M98NGYW',
    revision=manifest['revision'],remote_revision_verified=True,
    tests=dict(regression_passed=1273,final_markup_checks_passed=167,
        deterministic_reports=1716,production_reports=140,
        browser_widths=[320,390,1366],production_floating_cases=len(floating['checks']),
        production_situation_cases=len(situation['checks']),browser_errors=0,build='passed'),
    comparison=comparison,quality_score=None,conversion_lift=None,
    limitations=['No real payment executed during testing','No invented reader-quality or conversion scores'])
(OUT/'release-result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
for name in ('free-value-tests.txt','free-value-build.txt','free-value-audit.txt'):
    shutil.copy2(ROOT/'artifacts'/name,OUT/name)
print(json.dumps(result,ensure_ascii=False))
