"use client";
import type {Reading,RecordValue} from './SelfKnowledgeReading';
import {recognitionResult} from '@/lib/self-recognition';

export default function SelfRecognitionCheck({reading,value,onChange}:{reading:Reading;value:RecordValue;onChange:(value:RecordValue)=>void}){
 const data=reading.recognition;
 const reason=value.choice;
 if(!data||!['yes','sometimes'].includes(value.answer??'')||(reason!=='a'&&reason!=='b'))return null;
 const result=recognitionResult(reading,value);
 return <section className="personal-reading-map self-recognition-check" aria-label="실제 경험으로 해석 좁히기" data-voice-fixed>
  <p className="conversion-kicker">같은 이유를 고른 사람도 여기서 달라집니다</p>
  <h3>{data.question}</h3>
  <p>실제로 있었던 때를 떠올려 골라주세요. 경험이 없으면 모른다고 남겨도 됩니다. 답하면 아래 풀이도 함께 달라집니다.</p>
  <div className="self-followup-options" role="group" aria-label="조건이 달라진 뒤의 내 반응">
   {data.options.map(o=><button type="button" key={o.id} aria-pressed={!!result&&value.recognition?.outcome===o.id} onClick={()=>onChange({...value,recognition:{version:'recognition-v1',reason,outcome:o.id}})}>{o.label}</button>)}
  </div>
  {result&&<div aria-live="polite" data-recognition-outcome={value.recognition?.outcome}><h3>{result.headline}</h3><p>{result.insight}</p><p>다음에 구분할 질문 · {result.question}</p><button type="button" className="btn gh" onClick={()=>onChange({...value,recognition:undefined})}>이 경험에 대한 답 지우기</button></div>}
 </section>;
}
