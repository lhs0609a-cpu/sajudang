"use client";
import { useEffect, useRef, useState } from "react";
import { createPortal } from "react-dom";
import type { Features } from "@shared/chart";
import { LENSES } from "@/lib/lenses";
import { COUNSELOR_GUIDES } from "@/lib/counselor-guide";
import { Pillars } from "./Chart";
import css from "./CounselorPicker.module.css";

const cast = LENSES.filter(person => person.released);

export default function CounselorPicker({selected, choose, features, editBirth}:{
  selected:string; choose:(id:string)=>void; features:Features|null; editBirth:()=>void;
}) {
  const rail=useRef<HTMLDivElement>(null);
  const dialog=useRef<HTMLDialogElement>(null);
  const [paused,setPaused]=useState(false);
  const [panel,setPanel]=useState<"chart"|"cast">("chart");
  const [mounted,setMounted]=useState(false);
  useEffect(()=>setMounted(true),[]);
  useEffect(()=>{
    const el=rail.current;
    if(!el || paused || window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    let direction=1;
    const tick=window.setInterval(()=>{
      if(document.hidden || dialog.current?.open || el.matches(":hover, :focus-within")) return;
      if(el.scrollLeft+el.clientWidth>=el.scrollWidth-1) direction=-1;
      if(el.scrollLeft<=0) direction=1;
      el.scrollLeft+=direction;
    },45);
    return ()=>clearInterval(tick);
  },[paused]);
  function pick(id:string) {
    choose(id);
    setPaused(true);
    dialog.current?.close();
    const el=rail.current;
    const button=el?.querySelector<HTMLButtonElement>(`[data-person="${id}"]`);
    if(el && button) el.scrollLeft+=button.getBoundingClientRect().left-el.getBoundingClientRect().left-(el.clientWidth-button.clientWidth)/2;
  }
  function portraits() {
    return cast.map(person=><button type="button" data-person={person.id} key={person.id} aria-pressed={person.id===selected} onClick={()=>pick(person.id)}>
      <img src={`/char/${person.id}/bust.webp`} alt="" width="54" height="54"/><span>{person.name}</span><small>{COUNSELOR_GUIDES[person.id].title}</small>
    </button>);
  }
  function open(next:typeof panel) {setPanel(next);dialog.current?.showModal();}
  return <>
    <label htmlFor="entry-counselor">상담자</label>
    <select id="entry-counselor" className="fld" value={selected} onChange={e=>pick(e.target.value)}>
      {cast.map(person=><option key={person.id} value={person.id}>{person.name} · {COUNSELOR_GUIDES[person.id].title}</option>)}
    </select>
    <div className={css.rail} ref={rail} aria-label="초상으로 상담자 선택" onPointerDown={()=>setPaused(true)}>{portraits()}</div>
    <button type="button" className={css.pause} onClick={()=>setPaused(!paused)}>{paused?"자동 이동 재생":"자동 이동 멈춤"}</button>
    {mounted && createPortal(<>
      <nav className={css.dock} aria-label="상담 바로가기">
        <button onClick={()=>open("chart")}>내 명식 · 대운</button><button onClick={()=>open("cast")}>상담자 {cast.length}명</button>
      </nav>
      <dialog className={css.dialog} ref={dialog} aria-labelledby="picker-title">
        <header><h2 id="picker-title">{panel==="cast"?"상담자 선택":"내 명식과 대운"}</h2><button onClick={()=>dialog.current?.close()}>닫기</button></header>
        {panel==="cast"?<div className={css.grid}>{portraits()}</div>:features?<><Pillars f={features}/><h3>대운 흐름</h3>
          <ol className={css.cycles}>{features.daeun.map(d=><li key={d.index}><b>{d.start_age}세부터</b> {d.gz} · {d.ten_god}</li>)}</ol></>:
          <button className="btn" onClick={()=>{dialog.current?.close();editBirth();}}>출생 정보 입력하기</button>}
      </dialog></>,document.body)}
  </>;
}
