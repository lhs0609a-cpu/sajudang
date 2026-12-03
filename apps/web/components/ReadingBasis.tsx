"use client";

import type { ReportResponse } from '@shared/chart';
import { track } from '@/lib/track';
import { useSession } from '@/lib/store';
import { usePathname, useRouter } from 'next/navigation';

export default function ReadingBasis({basis}:{basis:ReportResponse['reading_basis']}) {
  const screen = useSession(s=>s.screen);
  const pathname = usePathname();
  const router = useRouter();
  if (!basis) return null;
  return <section className="reading-basis" aria-label={basis.title}>
    <p className="conversion-kicker">{basis.title}</p>
    
    {(basis.input_answers?.length || basis.answers.length)>0 && <p className="reading-basis-answers"><span>직접 고른 상황</span>{(basis.input_answers?.map(a=>a.label) ?? basis.answers).join(' · ')}</p>}
    {(pathname==='/pay' || pathname.startsWith('/report/')) && <button type="button" className="btn gh" onClick={()=>router.push('/?step=a5b&next='+encodeURIComponent(window.location.pathname+window.location.search))}>고른 상황 바꾸기</button>}
    <details onToggle={event=>{if(event.currentTarget.open && screen) track('reading_expand',screen,{stage:6});}}>
      <summary>사용한 정보와 계산 근거 보기</summary>
      <ul><li>{basis.birth}</li><li>{basis.timing}</li></ul>
      <p>{basis.scope}</p>
      <p>생년월일·시간에서 계산한 배치와 세부 고민을 함께 비교해 우선 결론을 정합니다. 같은 조건이면 같은 해석을 내며, 아래에서 선택한 근거를 확인할 수 있습니다.</p>
      {basis.perspective && <p><strong>이번 상담에서 우선하는 관점</strong> · {basis.perspective}</p>}
      {basis.role_evidence && <ul>{basis.role_evidence.map(row=><li key={row}>{row}</li>)}</ul>}
      {basis.limitations && <ul>{basis.limitations.map(row=><li key={row}>{row}</li>)}</ul>}
      {basis.action_source && <p>선택해서 펼치는 방법 안내는 {basis.action_source}을 우선해 정했습니다.</p>}
      <p>각 해석 아래에서 계산 근거를 펼쳐 볼 수 있습니다. 태어난 시간을 모르면 그 부분을 제외합니다.</p>
    </details>
  </section>;
}
