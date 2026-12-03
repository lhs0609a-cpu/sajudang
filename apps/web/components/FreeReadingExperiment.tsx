"use client";
import {useEffect,useRef,useState} from 'react';
import {analyticsId,track} from '@/lib/track';
import {FREE_EXPERIMENT_ID,freeReadingVariant,specificReading,enrollmentOpen} from '@/lib/free-reading-experiment';

export default function FreeReadingExperiment({html}:{html:string}) {
  const [arm,setArm]=useState<number|null>(null),ref=useRef<HTMLDivElement>(null);
  const reading=specificReading(html);
  useEffect(()=>{setArm(freeReadingVariant(analyticsId()));},[]);
  useEffect(()=>{
    if(arm===null||!reading||!ref.current)return;
    let sent=false,visible=false;
    // Same fixed marker for both arms: reading longer must not change entry
    // into the denominator. Hidden tabs do not count as visible exposure.
    const update=()=>{if(!sent&&visible&&!document.hidden){sent=true;track('free_reading_exposed','d0',{n:FREE_EXPERIMENT_ID});}};
    const observer=new IntersectionObserver(([e])=>{visible=e.isIntersecting;update();});
    observer.observe(ref.current);document.addEventListener('visibilitychange',update);
    return()=>{observer.disconnect();document.removeEventListener('visibilitychange',update);};
  },[arm,html,!!reading]);
  if(!reading||!enrollmentOpen())return null;
  return <><div ref={ref} style={{height:1}} data-free-experiment={arm??'loading'}/>
    {arm===1&&<section className="conversion-card specific-reading-closeup" aria-label="이 사주에서 읽은 구체적인 장면">
      <p className="conversion-kicker">이 사주에서 먼저 짚은 두 가지 마음</p>
      <h2>{reading.verdict}</h2>
      <h3>{reading.motive.title}</h3><p>{reading.motive.paragraphs[0]}</p>
      <h3>{reading.scene.title}</h3><p>{reading.scene.paragraphs[0]}</p>
      <h3>이 장면이 반복된다면, 여기서 차이가 납니다</h3><p>{reading.cost.paragraphs[0]}</p>
      <p className="sm">계산한 사주 조합에서 읽은 해석입니다. 아래에서 근거와 다른 조건까지 확인하고, 실제 경험과 다른 부분은 구분해 주세요.</p>
      <a className="btn gh" href="#free-core" onClick={()=>track('free_evidence_open','d0',{n:FREE_EXPERIMENT_ID})}>왜 이렇게 읽었는지와 바꿀 선택까지 읽기</a>
    </section>}
  </>;
}

export function FreeReadingFeedback(){
  const [specific,setSpecific]=useState<number|null>(null),[desire,setDesire]=useState<number|null>(null);
  const ref=useRef<HTMLElement>(null);
  useEffect(()=>{
    if(!ref.current)return;
    const observer=new IntersectionObserver(([e])=>{if(e.isIntersecting&&!document.hidden){track('free_feedback_view','d0',{n:FREE_EXPERIMENT_ID});observer.disconnect();}});
    observer.observe(ref.current);return()=>observer.disconnect();
  },[]);
  if(!enrollmentOpen())return null;
  return <section ref={ref} className="conversion-card" data-free-feedback aria-label="무료 풀이 의견 · 선택">
    <h3>이번 풀이, 내 이야기로 느껴졌나요?</h3>
    <p className="sm">답하지 않고 계속 읽어도 됩니다. 응답은 익명으로 집계하며 풀이 내용이나 가격을 바꾸지 않아요.</p>
    <div className="reading-feedback-options">{['구체적으로 닮았어요','일부만 맞았어요','누구에게나 할 말 같아요','내 경험과 달랐어요'].map((label,i)=><button className="btn gh" key={i} disabled={specific!==null} aria-pressed={specific===i} onClick={()=>{setSpecific(i);track('free_specificity','d0',{n:FREE_EXPERIMENT_ID,yes:i});}}>{label}</button>)}</div>
    <h3>이어서 더 자세한 해석을 읽고 싶은가요?</h3>
    <div className="reading-feedback-options">{['더 읽고 싶어요','아직 모르겠어요','무료 내용으로 충분해요'].map((label,i)=><button className="btn gh" key={i} disabled={desire!==null} aria-pressed={desire===i} onClick={()=>{setDesire(i);track('free_purchase_intent','d0',{n:FREE_EXPERIMENT_ID,yes:i});}}>{label}</button>)}</div>
    {(specific!==null||desire!==null)&&<p role="status" className="sm">의견을 남겼어요. 다음 질문과 가격은 아래에서 확인할 수 있습니다.</p>}
  </section>;
}
