"use client";
import {useState} from 'react';
import {readingEvent} from '@/lib/reading-retention';
export default function ReadingRetentionFeedback({onMismatch}:{onMismatch:()=>void}){
 const [fit,setFit]=useState<number|null>(null),[outcome,setOutcome]=useState<number|null>(null);
 return <section className="reading-feedback-options" aria-label="이번 해석에 대한 선택 의견">
  <h3>이번 설명은 내 상황을 짚었나요?</h3><p className="sm">답하지 않고 계속 읽어도 됩니다.</p>
  {['구체적으로 닮았어요','일부만 맞아요','누구에게나 할 말 같아요','내 경험과 달라요'].map((label,i)=><button type="button" key={i} className="btn gh" aria-pressed={fit===i} disabled={fit!==null} onClick={()=>{setFit(i);readingEvent('reading_feedback','d0',1,i);if(i===3)onMismatch();}}>{label}</button>)}
  <h3>지금 필요한 만큼 답을 얻었나요?</h3>
  {['무료 내용으로 충분해요','더 자세한 방법이 필요해요','아직 무엇을 해야 할지 모르겠어요'].map((label,i)=><button type="button" key={i} className="btn gh" aria-pressed={outcome===i} disabled={outcome!==null} onClick={()=>{setOutcome(i);readingEvent('reading_feedback','d0',2,i);}}>{label}</button>)}
  {outcome===0&&<p role="status">여기서 마쳐도 괜찮습니다. 필요할 때 같은 화면에서 다시 읽을 수 있어요.</p>}
  {fit===3&&<p role="status">맞지 않는 관점은 제외했습니다. 실제 이유도 다르다면 위에서 답을 바꾸거나 ‘모르겠어요’를 고를 수 있습니다.</p>}
 </section>;
}
