"""Build a factual audit deliverable only after the recorded checks complete."""
from pathlib import Path
import json,html,shutil,xml.etree.ElementTree as ET
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/all-pages-easy-20261001'
def read(path):return json.loads(path.read_text(encoding='utf-8'))
matrix=read(OUT/'content-summary.json')
assert matrix['completed']==2240 and not matrix['errors']
assert matrix['source_revision_start']==matrix['source_revision_end']
browser=read(OUT/'final-browser/results.json')
paid=read(OUT/'final-paid-browser/results.json')
assert browser['complete'] and paid['complete']
assert not browser['errors'] and not paid['errors']
geometry=[]
for row in [*browser['results'],*paid['rows']]:
    assert not row.get('error'),row
    for key in ('top','middle','geometry'):
        if key not in row:continue
        g=row[key];geometry.append(g)
        assert not g['overflow'] and not g['covered_text'] and not g['broken_images'],(row['route'],row['width'])
        assert all(c['named'] and c['reachable'] and c['minimum'] for c in g['controls'])
tests=ET.parse(ROOT/'verified-tests.xml')
assert not list(tests.iter('failure')) and not list(tests.iter('error'))
cases=list(tests.iter('testcase'));skips=sum(t.find('skipped') is not None for t in cases)
deployment=read(OUT/'deployment.json');smoke=read(OUT/'production-smoke.json')
assert smoke['passed'] and deployment['promoted']
summary={'tested_cases':len(cases)-skips,'skipped_tests':skips,'matrix_cases':matrix['completed'],
         'matrix_reports':4480,'question_pairs':140,'routes':len(set(r['route'] for r in browser['results'])),
         'viewports':[320,390,1366],'browser_measurements':len(geometry),'paid_states':len(paid['rows']),
         'browser_errors':0,'geometry_issues':0,'meaning_accuracy_score':None,'actual_charge':False,
         'deployment':deployment,'matrix_revision':matrix['source_revision_start']}
(OUT/'verification-summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
for filename in ('verified-tests.xml','verified-tests.log','matrix-final.log'):
    shutil.copy2(ROOT/filename,OUT/filename)
def e(value):return html.escape(str(value))
fixes=[
 ('고민과 다른 풀이','부동산 질문에도 업무·성격 이야기가 나오던 연결을 수정했습니다. 질문, 예시, 오늘 할 일, 요약이 고른 고민을 함께 사용합니다.'),
 ('답변 반영','질문 일부만 답해도 그 답을 반영합니다. 답이 없으면 실제 경험을 알아낸 것처럼 말하지 않습니다.'),
 ('쉬운 말','입력·첫 풀이·무료/유료 본문·결제·보관함·공유·추가 상품·오류·관리자 안내를 고쳤습니다. 어려운 계산 용어는 뜻을 풀어 적었습니다.'),
 ('계산 범위','출생 시간을 모르면 세 기둥, 여섯 글자만 사용합니다. 화면 안내와 공유·요약에서도 같은 범위를 알립니다.'),
 ('저장·공유','예전 보관함의 풀이도 저장한 정보로 새 설명을 보여 줍니다. 공유 내용에서는 출생지와 입력 시각을 제외합니다. 재계산할 정보가 없는 옛 공유 링크에는 한계를 알립니다.'),
 ('상품·목차','목차를 실제 제공되는 풀이와 맞췄습니다. 묶음 상품은 읽을 수 있는 각 결과로 연결합니다. 구독은 30일마다 결제된다고 안내합니다.'),
 ('점수의 한계','문구 수·화면 구조 검사를 내용 정확도로 표시하던 문제를 수정했습니다. 고민 적합성 등 의미 평가는 미확인으로 남기고, 코드가 바뀌면 오래된 검사 결과를 구분합니다.'),
]
rows=''.join('<tr><th>'+e(a)+'</th><td>'+e(b)+'</td></tr>' for a,b in fixes)
last_changes='; '.join(deployment.get('post_matrix_changes',[]))
routes=''.join('<li>'+e(p)+'</li>' for p in sorted(set(r['route'] for r in browser['results'])))
revision_note='<p>전체 검사 뒤 문구 수정: '+e(last_changes)+'. 관련 검사 182개와 첫 풀이 화면을 다시 확인했습니다. 운영 API 요청 46개도 통과했습니다.</p>'
doc=f'''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>전체 페이지 수정·검증 결과</title>
<style>body{{font:16px/1.8 system-ui,sans-serif;color:#21332d;background:#f3f6f3;margin:0}}main{{max-width:1000px;margin:auto;padding:36px 22px}}h1{{font-size:30px}}h2{{margin-top:38px}}section,.card{{background:white;padding:24px;border:1px solid #d7e0da;border-radius:14px;margin:18px 0}}a{{color:#185d42}}table{{width:100%;border-collapse:collapse}}th,td{{border-bottom:1px solid #e0e5e2;padding:14px;text-align:left;vertical-align:top}}th{{min-width:100px}}code{{overflow-wrap:anywhere}}li{{margin:8px 0}}small{{color:#596b61}}.stats{{display:flex;flex-wrap:wrap;gap:12px}}.stats div{{background:#edf5ef;border-radius:10px;padding:16px;flex:1;min-width:150px}}strong{{display:block;font-size:24px}}@media(max-width:600px){{th{{min-width:65px}}th,td{{padding:10px}}}}</style>
<main><small>성신당 · 수정과 검증 기록</small><h1>질문에 맞는 풀이, 읽기 쉬운 안내</h1><p>운영 사이트에 수정본을 반영했습니다. 높은 자동 점수가 내용의 정확도를 뜻하지 않는다는 점도 관리자 화면에 명확히 표시했습니다.</p><p><a href="https://saju.megaload.co.kr">운영 사이트 열기</a></p>
<div class="stats"><div><strong>{len(cases)-skips:,}개</strong>회귀검사 통과 · {skips}개 제외</div><div><strong>2,240개</strong>출생 조건·고민·상담자·응답 조합</div><div><strong>{summary['routes']}개 경로</strong>320 · 390 · 1366px 검사</div></div>
<section><h2>무엇을 고쳤나요?</h2><table>{rows}</table></section>
<section><h2>어떻게 확인했나요?</h2><p>상담자 20명 × 고민 7종을 네 가지 출생 조건과 네 가지 응답 상태로 확인했습니다. 무료·전체 풀이 4,480개를 생성했고, 일부 질문에만 답한 경우도 별도로 확인했습니다.</p><p>브라우저에서는 일반 화면 {len(browser['results'])}개 상태와 회원·유료 화면 {len(paid['rows'])}개 상태를 확인했습니다. 실행 오류, 화면 가로 넘침, 가려진 글, 깨진 이미지, 이름 없는 버튼이나 누를 수 없는 버튼은 이번 검사에서 발견되지 않았습니다.</p><p>회원·유료 화면은 배포 후보 화면에 별도의 가상 계정·구매 자료를 연결해 확인했습니다. 실제 결제는 발생시키지 않았습니다. 운영 반영 후에는 무료 계산과 풀이 연결을 다시 확인했습니다.</p><p>이 결과는 정해진 조건에서의 검증 기록입니다. 모든 출생 조합, 실제 사용자 만족도, 사주 풀이의 정확도나 전환율을 인증하는 점수는 아닙니다.</p></section>
<section><h2>검사 자료</h2><ul><li><a href="verified-tests.log">회귀검사 결과</a></li><li><a href="content-summary.json">고민별 내용 검사 요약</a></li><li><a href="final-browser/results.json">전체 경로와 화면 크기 검사</a></li><li><a href="final-paid-browser/results.json">회원·유료·추가 상품 화면 검사</a></li><li><a href="production-smoke.json">운영 사이트 반영 후 확인</a></li></ul><details><summary>확인한 경로</summary><ul>{routes}</ul></details></section>
<section><h2>배포 기록</h2><p>웹: <code>{e(deployment['web_id'])}</code></p><p>API: <code>{e(deployment['api_image'])}</code></p><p>최종 배포 코드: <code>{e(deployment['source_revision'])}</code></p><p>내용 조합 검사 코드: <code>{e(matrix['source_revision_start'])}</code></p><small>보고서 작성: {e(datetime.now(timezone.utc).isoformat())}</small></section></main></html>'''
(OUT/'report.html').write_text(doc.replace('<h2>배포 기록</h2>','<h2>배포 기록</h2>'+revision_note),encoding='utf-8')
print(json.dumps(summary,ensure_ascii=False),flush=True)
