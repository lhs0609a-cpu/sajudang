import type {Reading,RecordValue,NarrativeKey} from '@/components/SelfKnowledgeReading';
export type RecognitionCheck={version:'recognition-v1';reason:'a'|'b';outcome:'eases'|'persists'|'mixed'|'unknown'};
export type RecognitionResult={headline:string;summary:string;insight:string;action:string;question:string;chapters:Record<NarrativeKey,string[]>};
export type RecognitionData={version:string;question:string;condition:string;options:{id:RecognitionCheck['outcome'];label:string}[];branches:Record<'a'|'b',Record<RecognitionCheck['outcome'],RecognitionResult>>};
export function cleanRecognition(raw:unknown,choice:unknown):RecognitionCheck|undefined{
 if(!raw||typeof raw!=='object'||(choice!=='a'&&choice!=='b'))return;
 const r=raw as RecognitionCheck;
 if(r.version==='recognition-v1'&&r.reason===choice&&['eases','persists','mixed','unknown'].includes(r.outcome))return {version:r.version,reason:r.reason,outcome:r.outcome};
}
export function recognitionResult(reading:Reading|null,value:RecordValue):RecognitionResult|undefined{
 if(value.answer!=='yes'&&value.answer!=='sometimes')return;
 const check=cleanRecognition(value.recognition,value.choice);
 if(!check||reading?.recognition?.version!==check.version)return;
 return reading.recognition.branches[check.reason]?.[check.outcome];
}
