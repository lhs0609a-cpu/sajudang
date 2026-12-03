"use client";
import Link from "next/link";
import {useRef} from "react";
import AccountBar from "./AccountBar";
import BackgroundMusic from "./BackgroundMusic";
export default function SiteMenu(){
  const menu=useRef<HTMLDetailsElement>(null);
  return <header className="quiet-header"><Link className="quiet-brand" href="/">사주당</Link>
    <details ref={menu} onKeyDown={e=>{if(e.key==="Escape" && menu.current){menu.current.open=false;menu.current.querySelector("summary")?.focus()}}}>
      <summary>메뉴</summary><div className="quiet-menu" onClick={e=>{if((e.target as Element).closest("a, .account-bar button")&&menu.current)menu.current.open=false}}>
        <Link href="/lobby">상담자</Link><Link href="/daily">오늘의 사주</Link><Link href="/fortune">운세·궁합</Link><Link href="/journal">읽을거리</Link><AccountBar/><BackgroundMusic/>
      </div>
    </details></header>;
}
