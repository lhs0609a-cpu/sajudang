/** Only explicit choices are sent for continuation; private notes stay on this device. */
import {cleanRecognition,type RecognitionCheck} from './self-recognition';
import {cleanProblem,type CurrentProblem} from './current-problem';
export type SelfResponse={id:string;answer:'yes'|'sometimes'|'no'|'unsure';choice?:'a'|'b'|'neither';context?:'close'|'evaluation'|'recent'|'other';recognition?:RecognitionCheck;problem?:CurrentProblem};
const current=new Map<string,SelfResponse>();
export function rememberSelfResponse(chart:string,id:string,value:{answer?:string;choice?:string;context?:string;recognition?:RecognitionCheck;problem?:CurrentProblem}){
 const key='sd.self.current:'+chart;
 if(!value.answer&&!value.problem){current.delete(chart);try{localStorage.removeItem(key);}catch{}return;}
 const response={id,answer:value.answer??'unsure',choice:value.choice,context:value.context,problem:cleanProblem(value.problem),recognition:['yes','sometimes'].includes(value.answer??'')?cleanRecognition(value.recognition,value.choice):undefined} as SelfResponse;
 current.set(chart,response);try{localStorage.setItem(key,JSON.stringify(response));}catch{}
}
export function loadSelfResponse(chart:string):SelfResponse|undefined{
 try{
  const v=current.get(chart)??JSON.parse(localStorage.getItem('sd.self.current:'+chart)||'null');
  if(!v||typeof v.id!=='string'||!/^[a-f0-9]{20}$/.test(v.id)||!['yes','sometimes','no','unsure'].includes(v.answer))return;
  return {id:v.id,answer:v.answer,problem:cleanProblem(v.problem),choice:['a','b','neither'].includes(v.choice)?v.choice:undefined,context:v.answer==='sometimes'&&['close','evaluation','recent','other'].includes(v.context)?v.context:undefined,recognition:['yes','sometimes'].includes(v.answer)?cleanRecognition(v.recognition,v.choice):undefined};
 }catch{return;}
}
