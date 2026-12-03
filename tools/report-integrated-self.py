from pathlib import Path
from html import escape
import json,sys

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'output/integrated-self-20261013'
manifest=json.loads((OUT/'release-manifest.json').read_text(encoding='utf-8'))
browser=json.loads((OUT/'integrated-self-browser.json').read_text(encoding='utf-8'))
live=json.loads((OUT/'production-integrated-check.json').read_text(encoding='utf-8'))
context=json.loads((OUT/'production-context-check.json').read_text(encoding='utf-8'))
assert len(browser['checks'])==3 and not browser['errors']
assert len(live['checks'])==9 and live['teaser_version']==manifest['first_version']
assert context['fingerprint']==manifest['fingerprint'] and context['server_fingerprint_verified']
rows=json.loads((OUT/'live-samples.json').read_text(encoding='utf-8'))
sys.path.insert(0,str(Path(manifest['release'])/'services/api'))
from quality_revision import source_fingerprint
assert source_fingerprint(ROOT)==source_fingerprint(manifest['release'])==manifest['fingerprint']
baseline=json.loads((ROOT/'output/quality-score-20261013/live-samples.json').read_text(encoding='utf-8'))
before_first=sum(baseline[0]['first_chars']);after_first=sum(rows[0]['first_chars'])
old_browser=json.loads((ROOT/'output/whole-self-20261013/whole-self-browser.json').read_text(encoding='utf-8'))
before_free=sum(map(len,old_browser['checks'][0]['reasonB'].values()))
after_free=sum(map(len,browser['checks'][0]['reasonB'].values()))
rubric=[
 ('인물의 선명함',20,'겉모습·속마음·반복·관계의 오해·강점의 경계를 하나의 인물로 연결','20가지 순서 있는 사주 조합의 긴 설명, 실제 배치와 다른 기준의 공존 반영'),
 ('정보의 종합',20,'사주·MBTI·고민·선택한 답이 의미 있는 문장을 바꿀 것','사주 역할별 MBTI 교차 해석, 세부 고민과 상황별 해석, A/B 후속 본문 연결'),
 ('새로운 자기이해',15,'답을 되풀이하는 데서 나아가 반복의 이유와 관계의 차이를 설명','장마다 반복의 유지 이유·의도와 전달의 차이·강점의 비용을 분리해 확장'),
 ('충분한 해석 분량',15,'길이를 줄이지 않고 설명·조건·예외를 충분히 풀 것',f'확인 표본 첫풀이 {before_first:,}→{after_first:,}자, 무료 하단 6장 {before_free:,}→{after_free:,}자'),
 ('전체 전개',10,'중복을 줄이고 무료에서 생긴 질문을 유료에서 이어받을 것','시기별 동일 문단 제거, 40가지 선택 이유별 유료 후속 해석과 실제 미리보기'),
 ('쉽고 구체적인 표현',10,'가상의 사건 대신 이해 가능한 행동과 마음을 설명','평가 전 수정·거절 후 죄책감·내 기준과 상대에게 보인 신호 등 구체화, 모바일 문단 간격 개선'),
 ('해석의 정직함',5,'반대 경험·미입력·모르는 부분을 받아들일 것','다르다·둘 다 아니다 응답 시 해석과 판매 보류, 미입력 MBTI 추정 없음, 메모 전송 없음'),
 ('다음 단계의 가치',5,'개인 질문에 실제 답이 있으며 결제 전 확인 가능할 것','선택한 이유에 대응하는 심화 첫 문장을 미리보기로 제공, 유료 전체는 서버 권한 확인 후 제공'),
]
table=''.join('<tr><th>'+escape(n)+'</th><td>'+str(w)+'</td><td>'+escape(c)+'</td><td>'+escape(e)+'</td></tr>' for n,w,c,e in rubric)
data=json.dumps(rows,ensure_ascii=False).replace('<','\\u003c')
html='''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>첫풀이·무료풀이 — 95점 목표 구현과 운영 검증</title><style>body{max-width:1060px;margin:40px auto;padding:0 22px;background:#faf8f2;color:#243b31;font:17px/1.9 system-ui}h1,h2,h3{line-height:1.5}article{padding:24px;background:white;border:1px solid #c4cdbb;border-radius:12px;margin:20px 0}p+p{margin-top:20px}table{width:100%;border-collapse:collapse;font-size:15px}td,th{padding:14px;border:1px solid #b8c4b0;text-align:left;vertical-align:top}.table{overflow:auto}select{font:inherit;padding:10px;max-width:100%;margin:8px}.metric{font-size:24px;font-weight:700}small{display:block;line-height:1.8}img{max-width:100%;max-height:700px;border:1px solid #aaa}a{color:#24583e}.note{padding:18px;border-left:4px solid #b3a268;background:#efeedf}</style>
<h1>첫풀이·무료풀이 개편과 운영 검증</h1><p>2026-10-13 · <a href="https://saju.megaload.co.kr">운영 사이트</a> · v26 / 첫풀이 v17</p>
<p class="metric">첫풀이 FIRST_BEFORE → FIRST_AFTER자 · 무료 하단 6장 FREE_BEFORE → FREE_AFTER자</p>
<small>동일한 가상 생년월일 표본 기준입니다. 첫풀이는 INFP·월급 조건의 세 카드 합계이며 제목·이동 안내를 포함합니다. 무료는 320px 브라우저에서 이유 B를 고른 하단 6장의 표시 텍스트로, 제목·질문·시기 설명을 포함하고 상단 해석·접힌 원문·결제 안내는 제외했습니다. 모든 사람의 분량을 대표하는 평균은 아닙니다.</small>
<h2>95점 목표를 구현 조건으로 바꾼 기준</h2><p>직전 평가의 배점은 그대로 유지했습니다. 총점 목표는 95점 이상입니다. 아래는 각 기준에 대응한 구현과 확인 근거이며, 테스트 통과 개수를 콘텐츠 점수로 환산하지 않습니다.</p><div class="table"><table><thead><tr><th>항목</th><th>배점</th><th>목표</th><th>구현·확인</th></tr></thead><tbody>RUBRIC</tbody></table></div>
<p class="note">95점 달성을 객관적으로 인증한 보고서는 아닙니다. 개발자가 작성·수정한 글을 다시 평가해 임의로 95점을 맞추지 않았습니다. 실제 독자가 자신을 명확히 이해했는지, 유료를 구매할 가치가 있다고 느꼈는지는 아직 이용자 평가로 확인하지 않았습니다. 결제율이나 성격 적중률을 보장하지 않습니다.</p>
<h2>완료한 검증</h2><ul><li>관련 테스트 173개 통과. 마지막 시기 문단·캐시 수정 후 관련 23개 재검증.</li><li>20개 사주 조합과 16개 MBTI를 대상으로 각 성향 글자를 바꿀 때 핵심 해석이 달라지는지 검증.</li><li>운영 첫풀이 9조건과 캐시 재사용 원문 일치, 선택 이유별 후속 해석 18건의 미리보기와 잠금 확인.</li><li>운영 27개 고민 조건의 본문과 배포 소스 일치, 서버 소스 지문 확인.</li><li>320·390·1366px에서 하단 전체 A/B 반영, MBTI 변경, 답변 유지, 거절 반영, 결제 화면 연결, 가로 넘침 없음 확인.</li><li>미결제 요청으로 유료 본문이 열리지 않는 것 확인. 실제 결제 승인은 실행하지 않았습니다.</li></ul>
<small>최종 기능 검사에서는 화면 캡처를 분리했습니다. 앞선 운영 검사에서 PC 결제 화면 캡처가 시간 초과하여, 아래 이미지는 완료된 운영 화면 캡처와 최종 웹 후보의 모바일 캡처를 보관한 것입니다. 마지막 수정은 서버의 시기 문단 중복 제거와 첫풀이 캐시 갱신입니다.</small>
<h2>실제 운영 원문 비교</h2><label>표본<select id="sample"></select></label><label>가까운 이유<select id="branch"><option value="a">이유 A</option><option value="b" selected>이유 B</option></select></label><div id="reading"></div>
<h2>화면 기록</h2><a href="390-first-mbti.png"><img src="390-first-mbti.png" alt="운영 첫풀이 모바일 화면"></a> <a href="390-relationship-infp.png"><img src="390-relationship-infp.png" alt="운영 무료풀이 관계 해석"></a>
<p><a href="release-manifest.json">배포 기록</a> · <a href="production-integrated-check.json">첫풀이·후속 해석 검증</a> · <a href="production-context-check.json">운영 소스 검증</a> · <a href="integrated-self-browser.json">브라우저 본문과 검증</a></p>
<script>const rows=DATA;const pick=document.querySelector('#sample'),branch=document.querySelector('#branch');rows.forEach((r,i)=>{const o=document.createElement('option');o.value=i;o.textContent=r.birth.join('-')+' · '+r.concern+' · '+(r.mbti||'MBTI 없음');pick.append(o)});function section(title,ps){const a=document.createElement('article'),h=document.createElement('h3');h.textContent=title;a.append(h);ps.forEach(t=>{const p=document.createElement('p');p.textContent=t;a.append(p)});return a}function draw(){const r=rows[pick.value],box=document.querySelector('#reading');box.replaceChildren();r.first.forEach((s,i)=>box.append(section('첫풀이 '+(i+1),[s])));const n=r.reading.narrative;for(const [k,ps] of Object.entries(n.branches[branch.value]))box.append(section(n.titles[k],ps));n.disclosures.forEach(d=>box.append(section(d.label,[d.text])));r.reading.periods.forEach(p=>box.append(section(p.label+' · '+p.span,p.paragraphs)))}pick.onchange=branch.onchange=draw;draw();</script></html>'''
html=html.replace('FIRST_BEFORE',f'{before_first:,}').replace('FIRST_AFTER',f'{after_first:,}').replace('FREE_BEFORE',f'{before_free:,}').replace('FREE_AFTER',f'{after_free:,}').replace('RUBRIC',table).replace('DATA',data)
(OUT/'implementation-review.html').write_text(html,encoding='utf-8')
validation=dict(fingerprint=manifest['fingerprint'],tests_passed=173,final_targeted_tests=23,typecheck=True,production_build=True,first_before=before_first,first_after=after_first,free_lower_before=before_free,free_lower_after=after_free,score_target=95,independent_reader_score=None,actual_payment_executed=False,conversion_rate_measured=False,browser_widths=[c['width'] for c in browser['checks']])
(OUT/'validation.json').write_text(json.dumps(validation,ensure_ascii=False,indent=2),encoding='utf-8')
manifest['production_verified']=True
(OUT/'release-manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
print(json.dumps(validation,ensure_ascii=False))
