"""Build the implementation review from measured artifacts, not model scores."""
import collections,gzip,hashlib,json,re
from pathlib import Path
from html import escape

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/core-reading-improvements-20261019'

def read(path):return json.loads(path.read_text(encoding='utf-8-sig'))

def main():
    result=read(OUT/'engine/results.json')
    rows=[]
    for path in sorted((OUT/'engine').glob('texts-*.jsonl.gz')):
        with gzip.open(path,'rt',encoding='utf-8') as stream:rows.extend(json.loads(line) for line in stream)
    assert len(rows)==10000 and len({tuple(r['pillars']) for r in rows})==10000
    assert result['engine_failure']==0
    visible=collections.Counter(r['free_selected'].split('\n이 설명이 맞는 범위')[0] for r in rows)
    before=collections.Counter()
    for path in sorted((ROOT/'output/conversion-audit-20261019/engine').glob('texts-*.jsonl.gz')):
        with gzip.open(path,'rt',encoding='utf-8') as stream:
            for line in stream:
                r=json.loads(line);s=r['free_selected']
                core=s.split('\n사주에서 제안하는 비교 관점')[0]
                action=s.split('지금 해볼 한 가지 · 무료\n')[-1].split('\n이 설명이 맞는 범위')[0]
                before[core+'\n'+action]+=1
    browser=read(OUT/'browser/findings.json');flow=read(OUT/'reading95/browser-checks.json')
    assert not browser['errors'] and not flow['errors']
    checks=browser['checks']
    assert all(not c['base']['brokenAnchors'] and c['afterRead']['mainOfferPresent'] and c['mismatch']['replyPresent'] and c['storage']['failureNoticeVisible'] for c in checks)
    sysfiles=['apps/web/components/'+name+'.tsx' for name in ['CurrentProblemReading','SelfKnowledgeReading','FreeReadingJourney','FreeReadingDetail','FreeReadingAnchors','HookSegments','ReadingExposure','ReadingRetentionPanel']]
    sysfiles+=['services/api/engine/'+name+'.py' for name in ['self_current_problem','self_problem_extensions','self_problem_editorial','self_first_reading','self_knowledge_paid','rule_report','rule_reading','first_reading_teaser']]
    sysfiles+=['apps/web/app/pay/page.tsx','apps/web/lib/api.ts','apps/web/lib/track.ts','services/api/reading_retention.py','services/api/routers/events.py','services/api/schemas/api.py','packages/shared-types/chart.ts']
    hashes={name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in sysfiles}
    findings=[
      ('F01','답변 없이 읽는 흐름','미응답·모름에도 실제 상황별 심화 본문과 가격을 안내. 선택·비용·실행 순서·대화·멈출 기준을 유료 본문에 구현. 거절·휴식 경계는 유지.'),
      ('F02','끊어진 이동 링크','무료 시기 풀이와 개인 메모 구간 복구. 앵커 이동 시 접힌 본문도 펼침.'),
      ('F03','반복되는 본문','사주 역할과 배치에 근거한 비교 관점을 본문에 노출. 직접 경험이 다르다는 답은 관점을 제외. 사주마다 임의의 문구를 붙이지 않음.'),
      ('F04','상황 선택의 범위','상황 하나뿐이던 7개 주제에 각각 새 사례 추가. 11개 주제 모두 최소 2개 상황, 전체 23개 상황·46개 이유.'),
      ('F05','첫풀이 두 번째 카드','공통 안내 대신 실제 월지·일지의 중심 역할을 비교하는 내용으로 변경. 제목과 본문 일치.'),
      ('F06','첫풀이 내용 반복','첫풀이의 계속 읽기 링크로 들어오면 짧은 연결 문장과 새로운 상황 비교를 먼저 제시. 직접 무료 진입은 맥락 유지.'),
      ('F07','부정 의견 소실','내 경험과 다르다는 응답에서 상황·이유를 지우지 않음. 제외 안내와 의견 확인 문구 유지.'),
      ('F08','실행되지 않는 안내','무료 메모 복구. 때에 따라 다름 응답의 안내를 실제 제공하는 상황 비교·개인 기록에 맞춤.'),
      ('F09','저장 실패 숨김','공통 무료 경로에서도 성공·실패 상태 표시. 저장 실패 시 현재 화면 반영과 기기 저장을 구분. 메모는 서버로 보내지 않음.'),
      ('F10','노출 지표 혼동','첫 실제 본문, 답변 없이 읽은 비교, 마지막 구간 노출 분리. 3초 화면 노출을 읽기 완료·이해·만족으로 계산하지 않음.'),
      ('F11','실제 구매 관찰 부족','새 버전 26101901의 무료 진입과 승인 주문을 익명 브라우저로 연결. 풍운 단건·전체 풀이만 포함하고 다른 상품·갱신·QA 제외. 환불·7일 관찰·조회 상한 표시. 실제 전환율 개선은 배포 후 관찰 필요.'),
      ('F12','불필요한 재요청','미응답 초기 결과 재사용, 최근 답변별 결과 캐시, 바뀐 요청 취소. 실패 시 재시도와 다른 답의 결과를 혼동하지 않도록 키 비교.'),
      ('F13','읽기 전 보조 조작 과다','설문·공유를 다음 결정 뒤로 이동하고 선택 펼침으로 제공. 답변·구매를 필수로 만들지 않음.'),
    ]
    summary=dict(population=len(rows),unique_four_pillars=10000,engine_errors=0,
        visible_core_before=len(before),visible_core_after=len(visible),largest_same_visible_core=max(visible.values()),
        initial_offer=sum(bool(r.get('initial_offer')) for r in rows),selected_offer=sum(bool(r.get('offer')) for r in rows),
        first_full_text_unique=result['distinctness']['first_hash']['unique'],
        actual_purchases=0,actual_conversion_uplift=None,quality_score=None,issues=[dict(id=i,title=t,implementation=d) for i,t,d in findings],source_hashes=hashes)
    assert summary['initial_offer']==10000 and summary['selected_offer']==10000
    (OUT/'validation.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
    styles='body{max-width:1000px;margin:30px auto;padding:18px;font:16px/1.8 system-ui;color:#202725}table{width:100%;border-collapse:collapse}td,th{border:1px solid #ccd4cd;padding:10px;text-align:left}td:first-child{white-space:nowrap}.note{padding:18px;background:#fff2cb}a{color:#17653c}pre{white-space:pre-wrap}img{max-width:100%}'
    html=f'<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>첫풀이·무료풀이 핵심 개선 검증</title><style>{styles}</style><h1>첫풀이·무료풀이 핵심 개선</h1><p>2026-10-19 · 로컬 구현과 검증 · 기존 사용자 작업 보존</p>'
    html+='<p class="note">품질 95점이나 구매 전환율 상승을 확정한 보고서가 아닙니다. 실제 엔진 생성·동작 검증 결과와 구현 내용을 정리했습니다. 실사용자 결제는 발생시키지 않았습니다.</p>'
    html+='<h2>설계</h2><p>첫풀이 세 장에서 사주 근거에 따른 비교를 읽고, 무료에서 상황과 이유를 선택하거나 답하지 않고 비교합니다. 그 뒤 실제 심화 내용과 가격을 확인합니다. 선택한 경험은 사주 해석보다 우선하며, 모름·거절·휴식을 다른 동기로 바꾸지 않습니다.</p><p>내용은 근거에 따른 차이를 드러내고, 이동·저장·재요청은 사용자의 선택을 보존하도록 설계했습니다. 관찰 지표는 노출·의견·승인 주문을 구분합니다.</p>'
    html+='<h2>서로 다른 사주 1만 건 재검증</h2><ul>'
    for text in [f'사주팔자 조합 10,000개 모두 다름 · 생성 오류 0건',f'선택 후 펼쳐진 핵심 본문 종류: 이전 {len(before):,}개 → 개선 후 {len(visible):,}개',f'동일 핵심 본문 최대 그룹: {max(visible.values()):,}명',f'첫풀이 3장 전문 종류: {summary["first_full_text_unique"]:,}개',f'미응답 기본 심화 안내: 10,000 / 10,000 · 선택 후 안내: 10,000 / 10,000']:
        html+='<li>'+escape(text)+'</li>'
    html+='</ul><p>관련 해석 근거가 같으면 문장이 같을 수 있습니다. 1만 개 사주가 1만 개 성격이나 문장을 뜻하지는 않습니다. 핵심 본문은 펼쳐진 해석·장면·비교 관점·첫 행동이며, 접힌 범위 설명을 제외했습니다. 새 사례가 추가되어 일부 입력의 선택 상황은 이전 검사와 달라졌습니다.</p>'
    html+='<h2>13개 문제별 구현</h2><table><thead><tr><th>항목</th><th>문제</th><th>구현</th></tr></thead><tbody>'
    html+=''.join('<tr>'+''.join('<td>'+escape(v)+'</td>' for v in row)+'</tr>' for row in findings)+'</tbody></table>'
    html+='<h2>검증 자료</h2><p>320·390·1366px에서 링크, 미응답 안내, 답변 복원·변경, 부정 의견 유지, 메모 저장·삭제, 저장 실패를 확인했습니다. 실제 결제 요청은 실행하지 않았습니다.</p><ul>'
    for label,url in [('통합 테스트 기록','pytest.txt'),('브라우저 회귀 결과','browser/findings.json'),('첫풀이 → 무료 흐름','reading95/browser-checks.json'),('엔진 검사 원본','engine/results.json'),('수치·소스 해시','validation.json')]:html+=f'<li><a href="{url}">{label}</a></li>'
    html+='</ul><h2>모바일 화면</h2><img src="browser/390-selected-offer.png" alt="개선된 실제 본문 미리보기와 가격 안내"><h2>배포 후 남은 확인</h2><p>운영 PG 설정, 실제 방문자의 새 버전 노출, 최소 7일 관찰이 끝난 승인 주문을 확인해야 실제 구매 전환율을 말할 수 있습니다. 익명 브라우저 집계에는 기기 변경과 추적 차단에 따른 한계가 있으며, 이 검증은 인과효과나 만족도 점수를 확정하지 않습니다.</p></html>'
    (OUT/'review.html').write_text(html,encoding='utf-8')
    print(json.dumps({k:v for k,v in summary.items() if k not in ('issues','source_hashes')},ensure_ascii=True))

if __name__=='__main__':main()
