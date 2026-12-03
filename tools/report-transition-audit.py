"""Publish checked continuity evidence, separately from human satisfaction."""
from pathlib import Path
import json,re

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/transition-20261002/final'
reports={name:json.loads((OUT/name/'results.json').read_text(encoding='utf-8'))
         for name in ('all-pages','salary-rest','character-journeys')}
for name,data in reports.items():
    assert data['complete'],name
    assert not data['errors'],(name,data['errors'])
    assert not any(r.get('error') for r in data['rows']),name
    assert not any(r.get('geometry',{}).get('overflow') for r in data['rows']),name
assert len(reports['all-pages']['rows'])==88
assert len(reports['salary-rest']['rows'])==8
assert len(reports['character-journeys']['rows'])==24
log=(ROOT/'transition-verified-tests.log').read_text(encoding='utf-16')
assert '923 passed' in log and ' failed' not in log
rows=reports['salary-rest']['rows']
sample=next(r for r in rows if r['width']==390 and r['route']=='/report/pungun?tab=c2')
assert '수입을 늘리는' in sample['visible'] and '쉬고 싶' in sample['visible']
assert '아직 세부 상황을 듣지 못' not in sample['visible']
assert '오늘 해볼 일 하나' not in sample['visible']
(OUT/'문제상황-수정후-본문.txt').write_text(sample['visible'],encoding='utf-8')
inventory=[]
for r in reports['all-pages']['rows']:
    inventory.append(f"{r['width']}px  {r['route']}  화면 표시·가로 넘침 확인")
(OUT/'화면별-점검.txt').write_text('\n'.join(inventory)+'\n페이지 오류 경계: apps/web/app/error.tsx 소스 검토. 실제 운영 장애를 발생시키는 시험은 하지 않음.\n',encoding='utf-8')
report='''읽기 흐름과 답변 전달 수정 — 2026-10-02

수정한 원인
1. 초반에 사주 용어, 비교 예시, 행동 지시가 먼저 나오던 순서.
2. 수입을 늘리고 싶다는 답보다 월급이라는 수입 종류가 풀이를 결정하던 분기.
3. 상세 풀이 화면에서 저장된 답이 나중에 복원돼도 요청에 반영되지 않던 오류.
4. 본문에서 만든 공유 링크에 선택한 답이 빠지던 오류.
5. 쉬고 싶다는 답 뒤에도 실행 카드, 요약의 할 일 제목이 나오던 흐름.

수정 내용
- 고른 고민 → 그 고민에 관한 해석 → 펼쳐 보는 계산 근거 순서.
- 경험 동의 없이 첫 풀이를 끝까지 읽기. 맞지 않는 설명은 선택해서 보류.
- 실행 방법은 닫힌 선택 영역. 휴식 또는 설명 보류 상태에서는 과제 카드 숨김.
- 무료 본문 중간의 구매 안내 이동. 추가 질문과 그림 입력은 선택해서 펼치기.
- 요약·공유의 글자 조합 설명은 원할 때 펼치기.
- 20명 캐릭터의 말투 변환 유지.

검증 범위
- 화면 목록 43개 중 주소가 있는 42개 + 약관 세부 탭 2개를 모바일/PC로 확인: 88개 화면 상태.
- 오류 경계 1개는 소스로 검토. 실제 결제·환불이나 운영 장애를 발생시키지 않음.
- 문제의 월급/수입 늘리기/지침/휴식 조합: 4개 화면 × 2개 크기.
- 캐릭터 20명과 추가 상황을 포함한 24개 순차 읽기 경로.
- 관련 자동 검사 923개 통과, TypeScript 검사와 배포 빌드 통과.
- 브라우저는 배포 후보 프런트엔드와 격리된 합성 API를 연결한 검사.

판단의 한계
위 결과는 연결 오류, 렌더링, 선택 반영과 회귀 검사를 확인한 기록이다.
실제 이용자 10만 명의 만족도 조사나 사주 전문가의 내용 승인 결과가 아니다.
관리자 검토 기록을 임의로 합격 처리하지 않았다.
'''
(OUT/'수정-검증-기록.txt').write_text(report,encoding='utf-8')
print(json.dumps({'checked':True,'pages':88,'reported_case':8,'journeys':24,'tests':923,'output':str(OUT)},ensure_ascii=False))
