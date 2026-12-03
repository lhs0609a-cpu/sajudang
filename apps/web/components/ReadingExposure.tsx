"use client";
import {useEffect,useRef,type ReactNode} from 'react';
import {readingEvent} from '@/lib/reading-retention';
import {track} from '@/lib/track';
// Small markers record reaching a location, never reading or understanding it.
export default function ReadingExposure({screen,stage,endStage,identity,children,event='reading_value',legacyHook}:{screen:'a7'|'d0'|'d1';stage:number;endStage?:number;identity:string;children:ReactNode;event?:'reading_value'|'reading_price';legacyHook?:number}){
 const ref=useRef<HTMLDivElement>(null);
 useEffect(()=>{
  if(!ref.current)return;
  const seen=new Set<number>(),visible=new Set<number>();
  const record=()=>{if(document.hidden)return;for(const value of visible){if(seen.has(value))continue;seen.add(value);readingEvent(event,screen,value);if(event==='reading_price'&&value===1)track('price_view','d1');if(value===stage&&legacyHook!==undefined)track('hook_shown','a7',{stage:legacyHook});}};
  const observer=new IntersectionObserver(entries=>{for(const item of entries){const value=Number((item.target as HTMLElement).dataset.exposureMarker);if(item.isIntersecting)visible.add(value);else visible.delete(value);}record();},{threshold:0});
  ref.current.querySelectorAll(':scope > [data-exposure-marker]').forEach(node=>observer.observe(node));
  document.addEventListener('visibilitychange',record);
  return()=>{observer.disconnect();document.removeEventListener('visibilitychange',record);};
 },[screen,stage,endStage,identity,event,legacyHook]);
 const marker=(value:number)=><span aria-hidden="true" data-exposure-marker={value} style={{display:'block',height:1,width:1,pointerEvents:'none'}}/>;
 return <div ref={ref} data-reading-exposure={stage}>{marker(stage)}{children}{endStage!==undefined&&marker(endStage)}</div>;
}
