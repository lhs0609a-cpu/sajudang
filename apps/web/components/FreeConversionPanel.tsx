"use client";
import {useEffect,useState} from 'react';
import {API_BASE} from '@/lib/api';
type Group={variant:number;exposed:number;mature:number;immature:number;buyers:number;conversion:number|null;ci95:(number|null)[];gross:number;refunds:number;net:number;steps:Record<string,number>;feedback:Record<string,number[]>};
type Result={groups:Group[];decision:string;note:string;limits:string;sample_ratio_warning:boolean;scan_capped:boolean;enrollment_end:string;final_review_after:string;minimum_detectable_goal:string};
export default function FreeConversionPanel({accessKey,token}:{accessKey:string;token:string}){
 const [data,setData]=useState<Result|null>(null),[error,setError]=useState('');
 useEffect(()=>{
  const controller=new AbortController();
  const load=async()=>{try{
   const headers:Record<string,string>={};if(accessKey)headers['x-funnel-key']=accessKey;if(token)headers['x-admin-token']=token;
   const response=await fetch(`${API_BASE}/v1/experiments/free-reading`,{headers,signal:controller.signal});
   if(!response.ok)throw Error('무료 풀이 실험 집계를 불러오지 못했습니다.');
   setData(await response.json());setError('');
  }catch(e){if(!controller.signal.aborted)setError(e instanceof Error?e.message:'조회 실패');}};
  void load();const timer=setInterval(()=>{if(!document.hidden)void load();},60000);
  return()=>{controller.abort();clearInterval(timer);};
 },[accessKey,token]);
 const pct=(v:number|null)=>v===null?'관찰 전':(v*100).toFixed(2)+'%';
 return <section className="conversion-card" data-free-conversion-panel><h2>무료 풀이 → 실제 구매 검증</h2>
  <p>A는 현재 본문, B는 같은 사주의 구체적인 속사정·생활 장면·손해 지점을 앞에 제시합니다. 내용·가격·상품은 같으며 익명 브라우저에 50:50 고정 배정합니다.</p>
  {error&&<p role="status">{error}</p>}
  {data&&<><p><strong>{data.decision==='ready_for_review'?'검토 가능 · 자동 승자 없음':data.decision==='not_evaluable'?'검증 불충분 · 승자 판단 금지':'수집 중 · 개선 효과 미확정'}</strong></p>
   <div style={{overflowX:'auto'}}><table><thead><tr><th>군</th><th>실제 노출</th><th>7일 관찰 완료</th><th>서버 승인 구매자</th><th>구매율 · 95% 구간</th><th>환불액</th><th>순매출</th></tr></thead><tbody>{data.groups.map(g=><tr key={g.variant}><td>{g.variant===0?'A · 현재 본문':'B · 구체적 장면 먼저'}</td><td>{g.exposed}</td><td>{g.mature}</td><td>{g.buyers}</td><td>{pct(g.conversion)} ({g.ci95.map(pct).join('–')})</td><td>{g.refunds.toLocaleString()}원</td><td>{g.net.toLocaleString()}원</td></tr>)}</tbody></table></div>
   <h3>본문 이후의 행동 · 노출 브라우저 기준</h3><p className="sm">행동은 현재까지의 7일 내 누적이며 관찰 중인 브라우저도 포함합니다. 구매율 표와 분모가 다릅니다.</p>
   <div style={{overflowX:'auto'}}><table><thead><tr><th>군</th><th>선택 질문 가격 클릭</th><th>설문 노출</th><th>구체적으로 닮음 / 응답</th><th>더 읽고 싶음 / 응답</th><th>결제 시작*</th><th>결제 차단*</th></tr></thead><tbody>{data.groups.map(g=><tr key={g.variant}><td>{g.variant===0?'A':'B'}</td><td>{g.steps.free_offer_click}</td><td>{g.steps.free_feedback_view}</td><td>{g.feedback.free_specificity[0]} / {g.feedback.free_specificity.reduce((a,b)=>a+b,0)}</td><td>{g.feedback.free_purchase_intent[0]} / {g.feedback.free_purchase_intent.reduce((a,b)=>a+b,0)}</td><td>{g.steps.pay_start}</td><td>{g.steps.checkout_blocked}</td></tr>)}</tbody></table></div>
   <p className="sm">* 결제 시작·차단은 노출 이후 전체 사이트 행동입니다. 구매 지표는 풍운도령 단건 또는 전체 해석의 서버 승인 주문만 사용합니다. 자발적 설문 응답은 전체 독자의 의견을 대표하지 않습니다.</p>
   <p>{data.minimum_detectable_goal}</p><p>{data.note}</p><p className="sm">모집 종료 {data.enrollment_end.slice(0,10)} · 최종 검토 {data.final_review_after.slice(0,10)} 이후. {data.limits}</p>
   {(data.sample_ratio_warning||data.scan_capped)&&<p role="alert">배정 비율 또는 주문 집계 범위에 문제가 있어 효과 판단을 중단해야 합니다.</p>}
  </>}
 </section>;
}
