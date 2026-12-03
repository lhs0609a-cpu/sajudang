"use client";
import {create} from 'zustand';
import {useSession} from './store';
import {topicAnswers} from './topic-answers';
import {clearReadingIntent} from './reading-intent';
import type {ReportResponse} from '@shared/chart';

export type Member={id:string;username:string;session_id:string};
export const useMember=create<{user:Member|null;ready:boolean;saveError:string|null;authError:string|null}>(()=>({user:null,ready:false,saveError:null,authError:null}));
const BASE='/api/backend/v1/account';
let hydratePromise:Promise<void>|null=null;
export async function memberCall<T=any>(path:string,body?:unknown,method?:string):Promise<T>{
  const controller=new AbortController();
  const timeout=setTimeout(()=>controller.abort(),20000);
  try {
  const response=await fetch(BASE+path,{method:method??(body?'POST':'GET'),headers:{'Content-Type':'application/json'},body:body?JSON.stringify(body):undefined,cache:'no-store',signal:controller.signal});
  const data=await response.json();
  if(!response.ok)throw Object.assign(new Error(data.detail||'보관함을 불러오지 못했습니다.'),{status:response.status});
  return data;
  } catch(error) {
    if(controller.signal.aborted)throw new Error(body?'응답 확인이 늦어졌습니다. 요청이 처리됐을 수 있으니 보관함이나 로그인 상태를 먼저 확인해 주세요.':'연결이 오래 걸립니다. 입력은 유지되니 다시 불러와 주세요.');
    throw error;
  } finally {clearTimeout(timeout);}
}
export function acceptMember(user:Member){
  let previous=useMember.getState().user?.id,unavailable=false;
  try{previous=previous??localStorage.getItem('sd.member-id')??undefined;}catch{unavailable=true;}
  if((previous && previous!==user.id)||(!previous&&unavailable)){useSession.getState().reset();saved.clear();clearReadingIntent();}
  try{localStorage.setItem('sd.member-id',user.id);}catch{/* Authentication remains valid in memory. */}
  useSession.getState().set({sessionId:user.session_id});
  useMember.setState({user,ready:true,saveError:null,authError:null});
}
export function clearMember(){
  clearReadingIntent();
  try{localStorage.removeItem('sd.member-id');}catch{}
  try{sessionStorage.removeItem('sd.reading-intent');Object.keys(sessionStorage).filter(key=>key.startsWith('sd.checkout')).forEach(key=>sessionStorage.removeItem(key));}catch{}
  useSession.getState().reset();useMember.setState({user:null,ready:true,saveError:null,authError:null});
  saved.clear();
}
export function hydrateMember(){
  if (hydratePromise) return hydratePromise;
  useMember.setState({authError:null});
  hydratePromise=memberCall<{user:Member}>('/me')
    .then(data=>acceptMember(data.user))
    .catch(error=>useMember.setState({ready:true,authError:error.status===401?null:error.message}))
    .finally(()=>{hydratePromise=null;});
  return hydratePromise;
}
const saved=new Map<string,Promise<unknown>>();
export async function saveCurrentReading(report?:ReportResponse){
  const member=useMember.getState().user,s=useSession.getState();
  if(!member || !s.chartId || !s.year || !s.month || !s.day)return;
  if(report && report.chart_id!==s.chartId)return;
  // Account linking must not silently open a paid report before the reader does.
  const lens=report?.lens.id??s.cur,concern=report?.concern??s.concern,tier=report?.tier??'free';
  const topic=s.topicPick?.concern===concern&&s.topicPick?.lensId===lens
    ? topicAnswers(s.topicPick)
    : undefined;
  const key=[member.id,s.chartId,lens,concern,s.axis4,s.name,tier,JSON.stringify(topic??{}),new Date().toDateString()].join(':');
  if(saved.has(key))return saved.get(key);
  const task=memberCall('/save',{birth:{year:s.year,month:s.month,day:s.day,hour:s.hourKnown?s.hour:null,minute:s.hourKnown?s.minute:null,hour_known:s.hourKnown,sex:s.sex,birth_city:s.city},lens_id:lens,concern,axis4:s.axis4,name:s.name,tier,topic})
    .then(result=>{useMember.setState({saveError:null});window.dispatchEvent(new Event('sd:reading-saved'));return result;})
    .catch(error=>{saved.delete(key);useMember.setState({saveError:error.message});throw error;});
  saved.set(key,task);return task;
}
export async function downloadReading(id:string){
  const response=await fetch(BASE+'/download/'+encodeURIComponent(id),{cache:'no-store'});
  if(!response.ok){const error=await response.json();throw new Error(error.detail||'다운로드하지 못했습니다.');}
  const url=URL.createObjectURL(await response.blob());const a=document.createElement('a');a.href=url;a.download='성신당-보관한-풀이.html';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
}
