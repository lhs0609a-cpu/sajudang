"use client";
import Link from "next/link";
import Shell from "@/components/Shell";
import CompanionCat from "@/components/CompanionCat";

export default function ErrorPage({reset}:{error:Error & {digest?:string};reset:()=>void}){
  return <Shell title="페이지 오류"><header className="editorial-heading salon-recovery"><h1>페이지를 불러오지 못했어요</h1><p>페이지를 다시 열어보세요. 결제 중이었다면 구매 내역에서 승인 여부를 먼저 확인해 주세요.</p></header><button className="btn mt" onClick={reset}>페이지 다시 열기</button><Link className="btn gh" href="/me">구매 내역 확인하기</Link></Shell>;
}
