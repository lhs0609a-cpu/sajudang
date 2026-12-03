"use client";
import {useSession} from '@/lib/store';
const TYPES=['ISTJ','ISFJ','INFJ','INTJ','ISTP','ISFP','INFP','INTP','ESTP','ESFP','ENFP','ENTP','ESTJ','ESFJ','ENFJ','ENTJ'];
export default function MbtiChoice(){
 const value=useSession(s=>s.axis4),set=useSession(s=>s.set);
 return <section className="self-mbti-choice" data-voice-fixed>
  <label htmlFor="self-mbti">내가 알고 있는 MBTI</label>
  <select id="self-mbti" value={value||''} onChange={e=>set({axis4:e.target.value||null,hookReview:null})}>
   <option value="">모르겠어요 · 유형 없이 읽기</option>{TYPES.map(t=><option key={t} value={t}>{t}</option>)}
  </select>
  <p>선택하거나 바꾸면 첫풀이와 아래 성향 비교에도 반영됩니다. 유형보다 직접 확인한 내 경험을 우선합니다.</p>
 </section>;
}
