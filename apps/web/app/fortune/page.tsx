"use client";
import {useEffect,useState} from "react";
import {useRouter} from "next/navigation";
import Shell from "@/components/Shell";
import {api} from "@/lib/api";
import {useSession} from "@/lib/store";
import {openCheckout} from "@/lib/toss";
import Image from "next/image";


type Offer={id:string;name:string;price:number;summary?:string;includes?:string[];requires_partner?:boolean};
export default function FortuneStore(){
 const s=useSession(); const router=useRouter(); const [data,setData]=useState<{products:Offer[];bundles:Offer[]}>({products:[],bundles:[]}); const [busy,setBusy]=useState<string|null>(null); const [msg,setMsg]=useState<string>();
 useEffect(()=>{api.fortuneProducts().then(setData).catch(e=>setMsg(e.message))},[]);
 async function buy(p:Offer){
  if(!s.chartId){router.push('/?step=a1');return;} setBusy(p.id); setMsg(undefined);
  try{const o=await api.payPrepare({session_id:s.sessionId,chart_id:s.chartId,lens_id:s.cur,tier:'one',concern:s.concern,product_id:p.id});
   if(!o.enabled||!o.client_key) throw new Error("현재 결제 준비가 끝나지 않았어요. 잠시 뒤 다시 시도해 주세요.");
   await openCheckout({clientKey:o.client_key,orderId:o.order_id,amount:o.amount,orderName:p.name,customerKey:o.customer_key});
  }catch(e:any){setMsg(e.message||"결제를 시작하지 못했어요.")}finally{setBusy(null)}
 }
 const card=(p:Offer)=><article key={p.id} className="fortune-product"><Image src={`/images/fortune/${p.id}.webp`} alt="" width={86} height={86} sizes="(max-width: 600px) 64px, 86px" className="fortune-product-art" /><div className="fortune-product-copy"><p className="fortune-product-kicker">{p.includes ? "여러 풀이 묶음" : "한 가지 풀이"}</p><h2>{p.name}</h2><p>{p.summary||`${p.includes?.length||0}개 분석을 한 번에 엽니다.`}</p><strong>{p.price.toLocaleString()}원</strong></div><div className="fortune-product-actions"><button className="btn" disabled={!!busy} onClick={()=>buy(p)}>{busy===p.id?'결제창 여는 중':`${p.price.toLocaleString()}원 결제하기`}</button>{!p.includes&&<button className="btn gh" onClick={()=>router.push(`/fortune/result?product=${p.id}`)}>구매한 결과·필요한 입력 보기</button>}</div></article>;
 return <Shell screen="c4" title="추가 해석 상점"><main className="fortune-store"><h1>운세와 궁합</h1><p className="store-lead">읽고 싶은 풀이를 선택하세요.</p><p className="conversion-note">궁합에는 상대방의 동의를 받은 생년월일이 필요합니다. 태어난 시간은 몰라도 됩니다. 택일에는 직접 고른 후보 날짜를 입력합니다.</p>{msg&&<p className="conversion-note" role="status">{msg}</p>}<section><h2>개별 분석</h2><div className="fortune-products">{data.products.map(card)}</div></section><section><h2>묶음 상품</h2><div className="fortune-products">{data.bundles.map(card)}</div></section>{!data.products.length&&!msg&&<p>상품을 불러오는 중입니다…</p>}</main></Shell>
}
