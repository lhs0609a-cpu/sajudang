"use client";
import {useEffect,useState} from 'react';

const STEPS=[
 ['핵심 풀이','.interpretation-card'],
 ['자세한 이유','.free-reading-detail,#reading-spine_depth'],
 ['방법 보기 · 선택','.practice-mission'],
 ['추가 질문과 가격','.next-reading'],
] as const;

/** Real destinations rather than decorative progress labels. No forced order. */
export default function ReadingNavigator(){
 const [available,setAvailable]=useState<string[]>([]);
 useEffect(()=>{setAvailable(STEPS.filter(([,selector])=>document.querySelector(selector)).map(([label])=>label));},[]);
 function go(selector:string){
  const target=document.querySelector<HTMLElement>(selector);if(!target)return;
  for(let node:HTMLElement|null=target;node;node=node.parentElement)if(node instanceof HTMLDetailsElement)node.open=true;
  target.tabIndex=-1;target.focus({preventScroll:true});target.scrollIntoView({block:'start',behavior:'auto'});
 }
 return <nav className="reading-navigator" aria-label="원하는 내용으로 바로 이동">
  <p>전부 읽지 않아도 됩니다. 궁금한 곳부터 고르세요.</p>
  <div>{STEPS.filter(([label])=>available.includes(label)).map(([label,selector])=><button type="button" key={label} onClick={()=>go(selector)}>{label}<span aria-hidden="true"> ↓</span></button>)}</div>
 </nav>;
}
