"use client";
import {useRouter} from 'next/navigation';
import {useEffect} from 'react';
import type {Shared} from '@shared/chart';
import {track} from '@/lib/track';
export default function SharedSentenceCard({card}:{card:Shared}){
 const router=useRouter();
 useEffect(()=>{track('share_land','s1');},[]);
 function start(){track('referral_start','s1');try{sessionStorage.setItem('sd.referral','1');sessionStorage.removeItem('sd.referral-read');}catch{}router.push('/');}
 return <main className="shared-sentence-page">
  <a className="sentence-brand" href="/">성신당 星辰堂</a><p className="conversion-kicker">누군가 당신에게 남긴 한 문장</p><h1>이 문장, 그 사람과 닮았나요?</h1>
  <article className="sentence-preview"><p className="conversion-kicker">{card.card_label??'사주에서 남은 문장'}</p><blockquote>{card.headline}</blockquote>{card.three_lines.map((line,i)=><p key={i}>{line}</p>)}</article>
  <p className="sentence-question">{card.prompt??'어떤 부분이 닮았고, 어떤 부분은 다르게 보이나요?'}</p><p>친구와 닮은 부분을 이야기해 보세요. 내 출생 정보로 읽으면 어떤 문장이 남을지도 확인할 수 있어요.</p>
  <button className="btn" onClick={start}>나는 어떤 문장일까 · 무료로 읽기</button><p className="sm">무료 풀이를 읽고 내 문장도 골라 보낼 수 있어요. 공유나 결제는 필수가 아니에요.</p>
  <details><summary>이 카드에 담긴 정보</summary><p>보낸 사람이 선택한 문장만 공개돼요. 이름·생년월일·출생지·사주 글자·개인 고민은 담지 않았어요.</p>{card.caveats.map((line,i)=><p key={i}>{line}</p>)}</details><footer><a href="/legal">이용 안내</a></footer>
 </main>;
}
