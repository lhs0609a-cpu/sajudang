"use client";
import type {Reading,RecordValue} from './SelfKnowledgeReading';
import {recognitionResult} from '@/lib/self-recognition';

/** A compact, answer-dependent payoff before the longer free chapters. */
export type PersonalApplication = Record<'a'|'b',{
  reason:string;distinction:string;action:string;question:string;criterion:string;
}>;

export default function PersonalReadingMap({reading,value}:{reading:Reading;value:RecordValue}){
  const choice=(value.answer==='yes'||value.answer==='sometimes')&&(value.choice==='a'||value.choice==='b')?value.choice:null;
  const application=choice?reading.application?.[choice]:null;
  const observed=recognitionResult(reading,value);
  if(!application||value.answer==='no'||value.choice==='neither')return null;
  const context=value.answer==='sometimes'&&value.context?reading.narrative?.scope[value.context]:null;
  return <section className="personal-reading-map" aria-label="내 답으로 달라진 풀이" data-voice-fixed aria-live="polite">
    <p className="conversion-kicker">내 답으로 달라진 풀이</p>
    <h2>{observed?.headline??application.reason}</h2>
    <dl>
      <div><dt>같은 행동이어도 내 이유는</dt><dd>{observed?.summary??application.distinction}</dd></div>
      <div><dt>지금 해볼 한 가지 · 무료</dt><dd>{observed?.action??application.action}</dd></div>
    </dl>
    {context&&<details><summary>이 답을 적용할 상황</summary><p>{context}</p></details>}
    <details><summary>사주에서 읽은 근거와 내가 확인한 답</summary><p>{reading.basis}</p><p>위의 이유는 직접 고른 답입니다. 사주가 마음을 알아맞힌 사실로 바꾸지 않습니다.</p></details>
    <p className="personal-reading-map-question">이어서 살펴볼 질문 · {observed?.question??application.question}</p>
  </section>;
}
