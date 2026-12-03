"use client";
import type {LockedCut} from '@shared/chart';
import {useRouter} from 'next/navigation';
import {useSession} from '@/lib/store';
import {saveReadingIntent} from '@/lib/reading-intent';
import {readingText} from '@/lib/reading-journey';
import {track} from '@/lib/track';

/** Offer only the actual chapter that continues the free section just read. */
export default function ReadingContinuation({after,cuts,lensId:given}:{after:string;cuts:LockedCut[];lensId?:string}){
 const s=useSession(),router=useRouter(),lensId=given??s.cur;
 const topic=s.topicPick;
 const resting=topic?.lensId===lensId && topic.concern===s.concern && (topic.choice5==='pause'||topic.choice4==='overloaded');
 const id=after==='spine_depth'?(resting?'concern_scale':'concern_pattern'):'concern_turn';
 const cut=cuts.find(c=>c.id===id && (c.reader_teaser||c.teaser));
 if(!cut)return null;
 const question=cut.reader_question??cut.reader_title??cut.title;
 return <aside className="reading-continuation" data-chapter={cut.id}>
   <p className="conversion-kicker">{after==='spine_depth'?'그렇다면, 이 고민은 어디서 달라질까?':'그렇다면, 다음 시기에는 무엇이 달라질까?'}</p>
   <h3>{question}</h3>
   <details><summary>이 질문의 자세한 풀이 보기 · 유료</summary>
     <p>{cut.reader_deliverable??'아래는 이 항목에서 실제로 이어지는 첫 문장입니다.'}</p>
     <blockquote>{readingText(cut.reader_teaser??cut.teaser??'')}</blockquote>
     <p className="sm">{cut.need_tier_name}에 포함 · 약 {cut.chars.toLocaleString()}자</p>
     <button className="btn" onClick={()=>{
       if(s.chartId)saveReadingIntent({chartId:s.chartId,lensId,concern:s.concern,question,title:cut.reader_title??cut.title,tier:cut.need_tier_name,tierId:cut.need_tier,chapterId:cut.id});
       track('price_click','d0');
       router.push(`/pay?step=d1&direct=1&tier=${encodeURIComponent(cut.need_tier)}`);
     }}>포함된 내용과 가격 확인하기</button>
   </details>
   <p className="sm">무료 풀이는 아래에서 계속 이어집니다.</p>
 </aside>;
}
