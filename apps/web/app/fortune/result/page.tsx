"use client";
import {Suspense} from "react";
import {useSearchParams} from "next/navigation";
import Shell from "@/components/Shell";
import {ArtImage} from "@/components/ReadingArtwork";
import FortuneReading from '@/components/FortuneReading';
function FortuneResultInner(){
 const q=useSearchParams(); const product=q.get('product')||'annual_flow';
 return <Shell screen="d3" title="상세 분석 결과"><main className="fortune-store"><ArtImage art="archive" className="fortune-result-art" /><p className="eyebrow">구매한 상세 풀이</p><FortuneReading key={product} product={product}/></main></Shell>;
}
export default function FortuneResult(){return <Suspense fallback={<Shell screen="d3" title="상세 분석 결과"><main className="fortune-store"><p>결과를 불러오는 중입니다…</p></main></Shell>}><FortuneResultInner/></Suspense>}
