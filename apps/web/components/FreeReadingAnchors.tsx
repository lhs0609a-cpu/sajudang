"use client";
import {useEffect} from 'react';

const ALLOWED=new Set(['self-knowledge-note','free-core','free-analysis','free-loop','free-strength','free-mbti','free-year','free-period','free-perspective','free-casebook','free-reading-reason','free-reading-choice','free-reading-exception','free-reading-practice']);
export default function FreeReadingAnchors({revision}:{revision:string}){
 useEffect(()=>{
  let reached:HTMLElement|null=null;
  let reachedHash='';
  const go=()=>{
   const anchor=window.location.hash.slice(1);
   if(!ALLOWED.has(anchor))return;
   const target=document.getElementById(anchor);if(!target)return;
   if(target===reached&&anchor===reachedHash)return;
   if(target instanceof HTMLDetailsElement)target.open=true;
   let parent=target.parentElement;
   while(parent){if(parent instanceof HTMLDetailsElement)parent.open=true;parent=parent.parentElement;}
   const disclosure=target.querySelector<HTMLDetailsElement>(':scope > details');
   if(disclosure)disclosure.open=true;
   target.scrollIntoView({block:'start',behavior:'auto'});target.focus({preventScroll:true});
   reached=target;reachedHash=anchor;
  };
  // Chapters can arrive after the route effect, or be replaced by restored state.
  // Follow each new target once, without pulling readers back as they keep reading.
  const observer=new MutationObserver(go);
  observer.observe(document.body,{childList:true,subtree:true});
  const onHash=()=>{reached=null;go();};
  const frame=requestAnimationFrame(go);window.addEventListener('hashchange',onHash);
  return ()=>{cancelAnimationFrame(frame);observer.disconnect();window.removeEventListener('hashchange',onHash);};
 },[revision]);
 return null;
}
