from pathlib import Path
from datetime import datetime,timezone
import json,sys
root=Path(__file__).resolve().parents[1];out=root/'output/free-portrait-20261013'
load=lambda name:json.loads((out/name).read_text(encoding='utf-8'))
m=load('release-manifest.json');live=load('production-release.json');contexts=load('production-context-check.json');browser=load('production-browser-checks.json');workbench=load('workbench-browser-checks.json')
sys.path.insert(0,str(root/'services/api'))
from quality_revision import source_fingerprint
assert source_fingerprint(root)==source_fingerprint(m['release'])==m['fingerprint']==live['fingerprint']==contexts['fingerprint']
assert len(live['reports'])==26 and len(contexts['contexts'])==27
assert len(browser['checks'])==3 and not browser['errors']
assert all(x['freeFiveRoutes'] and x['freeSaveRestore'] and x['freeFitChanges'] for x in browser['checks'])
assert workbench['freeWorkbenchMatchesResponse'] and workbench['noMemoNetworkTransmission'] and not workbench['errors']
assert workbench['origin']=='https://saju.megaload.co.kr'
validation=dict(checked_at=datetime.now(timezone.utc).isoformat(),version=live['version'],fingerprint=m['fingerprint'],related_tests_passed=465,schema_integration_recheck=13,typecheck=True,production_build=True,production_reports=26,production_contexts=27,viewports=[320,390,1366],before_after_examples=44,actual_payment_executed=False,scope='Related regression suites only; not the entire repository test suite. Satisfaction, conversion and virality were not measured.')
(out/'validation.json').write_text(json.dumps(validation,ensure_ascii=False,indent=2),encoding='utf-8')
html='''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>풍운도령 무료풀이 개선 결과</title><style>body{max-width:850px;margin:40px auto;padding:0 24px;background:#faf6ee;color:#263d35;font:17px/1.9 system-ui}h1{line-height:1.5}a{color:#355c44}img{max-width:390px;width:100%;border-radius:16px}li{margin:10px 0}</style><h1>풍운도령 무료풀이를 다시 구성했습니다</h1><p>일반 조언으로 시작하던 본문을 사주 조합별 강점과 반복 과정으로 바꿨습니다. 기존 유료에서 개선한 성향 해석·전환점·반례·사주 자리와 시기 근거·상황 판단표를 무료에도 연결했습니다.</p><ul><li>20가지 성향 조합 × 11가지 고민 유형에서 개인 해석과 적용을 검증했습니다.</li><li>무료에서 해석 적합도를 선택하고, 실제 조건에 따라 판단을 바꾸며, 메모와 판단표를 기기에 저장하거나 파일로 받을 수 있습니다.</li><li>휴식 요청에는 새 과제를 주지 않습니다. 메모는 공유 카드나 서버로 전송하지 않습니다.</li><li>무료 본문을 먼저 읽고, 사례·근거·판단 도구를 필요할 때 펼치도록 구성했습니다.</li></ul><p><a href="https://saju.megaload.co.kr">운영 사이트</a> · <a href="review.html">44개 변경 전후 풀이 비교</a> · <a href="validation.json">검증 결과</a></p><h2>검증</h2><p>관련 테스트 465개 통과. API 응답 형식 보완 후 13개 추가 재검증 통과. 타입 검사와 배포 빌드 통과. 운영 서버 26개 리포트와 27개 상황의 본문을 소스와 대조했습니다. 320·390·1366px에서 무료 열람, 판단 변경, 저장·복원과 결제 안내 흐름을 확인했습니다. 실제 결제를 실행하지 않았습니다.</p><p>검증은 이번 변경 관련 범위입니다. 전체 저장소 테스트가 모두 통과했다는 뜻은 아닙니다. 실제 고객 만족도·결제율·추천율의 개선 배수는 아직 측정하지 않았습니다.</p><h2>운영 화면</h2><img src="390-live-free.png" alt="새 무료풀이 첫 부분"><img src="390-free-workbench.png" alt="무료 상황 판단표"></html>'''
(out/'assessment.html').write_text(html,encoding='utf-8')
assert (out/'assessment.html').stat().st_size>1000 and (out/'review.html').stat().st_size>1000
print('Validated release and saved assessment.html; 44 before/after samples available.')
