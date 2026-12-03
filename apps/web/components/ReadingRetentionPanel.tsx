"use client";
import {useEffect,useState} from 'react';
import {API_BASE} from '@/lib/api';
type Transition={key:string;entered:number;mature:number;pending:number;reached_observed:number;mature_reached:number;nonarrival:number;nonarrival_percent:number|null};
type Data={attributed_commerce?:{mature_free_readers:number;pending:number;buyers:number;conversion:number|null;refund_buyers:number;net:number;scan_capped:boolean};version:number;note:string;transitions:Transition[];groups:(Transition&{dimension:string;value:number})[];feedback:Record<string,{respondents:number;counts:number[]}>;requests:{started:number;succeeded:number;failed:number;p95_ms:number|null};commerce:{mature_price_viewers:number;pay_start:number;checkout_blocked:number;payment_approved:number}};
const labels:Record<string,string>={first_to_free:'첫풀이 진입 → 무료 진입',free_to_value:'무료 진입 → 핵심 내용 노출',offer_to_price:'유료 미리보기 노출 → 가격 화면'};
Object.assign(labels,{a1_to_a5:'시작 → 고민 선택',a5_to_a5b:'고민 → 세부 상황',a5b_to_a3:'세부 상황 → 생일',a3_to_a4:'생일 → 시간',a4_to_a7:'시간 → 첫풀이',card1_to_card2:'첫 카드 → 둘째 카드',card2_to_card3:'둘째 카드 → 셋째 카드',free_end_to_offer:'무료 끝 → 추가 풀이 안내',offer_to_price_click:'추가 풀이 안내 → 가격 클릭',price_to_terms:'금액 노출 → 결제 조건'});
type Detail=Data&{journey_transitions?:Transition[];checkout_diagnostics?:Record<string,number>;requests_by_screen?:Record<string,Record<string,number>>};
export default function ReadingRetentionPanel({accessKey,token}:{accessKey:string;token:string}){
 const [data,setData]=useState<Detail|null>(null),[error,setError]=useState('');
 useEffect(()=>{
  const controller=new AbortController();
  async function load(){try{
   const headers:Record<string,string>={};if(accessKey)headers['x-funnel-key']=accessKey;if(token)headers['x-admin-token']=token;
   const r=await fetch(`${API_BASE}/v1/reading-retention`,{headers,signal:controller.signal});
   if(!r.ok)throw Error('읽기 흐름 집계를 불러오지 못했습니다.');setData(await r.json());setError('');
  }catch(e){if(!controller.signal.aborted)setError(e instanceof Error?e.message:'조회 실패');}}
  void load();const timer=setInterval(()=>{if(!document.hidden)void load();},60000);
  return()=>{controller.abort();clearInterval(timer);};
 },[accessKey,token]);
 return <section className="conversion-card"><h2>첫풀이·무료풀이 미도달과 만족도</h2><p>버전별 관찰 자료입니다. 개선 효과나 읽기 완료율을 뜻하지 않습니다.</p>{error&&<p role="status">{error}</p>}
 {data&&<><p>읽기 버전 {data.version} · 풍운도령 · 최근 30일 진입 · 7일 관찰</p><div style={{overflowX:'auto'}}><table><thead><tr><th>구간</th><th>진입</th><th>관찰 완료</th><th>관찰 중</th><th>관찰 완료 중 도달</th><th>미도달</th></tr></thead><tbody>{[...data.transitions,...(data.journey_transitions??[])].map(r=><tr key={r.key}><td>{labels[r.key]??r.key}</td><td>{r.entered}</td><td>{r.mature}</td><td>{r.pending}</td><td>{r.mature_reached}</td><td>{r.nonarrival_percent===null?'관찰 전':`${r.nonarrival}개 · ${r.nonarrival_percent}%`}</td></tr>)}</tbody></table></div>
 <details><summary>요청·결제 단계별 진단</summary>{Object.entries(data.requests_by_screen??{}).map(([screen,values])=><p key={screen}>{screen==='a7'?'첫풀이':'무료풀이'} 요청 {values['0']??0} · 성공 {values['1']??0} · 실패 {values['2']??0}</p>)}{Object.entries(data.checkout_diagnostics??{}).map(([key,count])=><p key={key}>{key} · {count}개 브라우저</p>)}</details>
 <h3>자발적 응답 · 전체 독자 만족도로 환산하지 않음</h3><p>구체적으로 닮음 / 일부만 맞음 / 일반적 / 다름: {data.feedback['1'].counts.join(' / ')} · 응답 브라우저 {data.feedback['1'].respondents}개</p><p>무료로 충분 / 상세 방법 필요 / 아직 불명확: {data.feedback['2'].counts.join(' / ')} · 응답 브라우저 {data.feedback['2'].respondents}개</p>
 <h3>재해석 연결 상태</h3><p>요청 {data.requests.started} · 성공 {data.requests.succeeded} · 실패 {data.requests.failed} · 성공 응답 p95 {data.requests.p95_ms===null?'관찰 전':`${data.requests.p95_ms}ms`}</p>
 {data.attributed_commerce&&<><h3>이번 버전 무료풀이 → 서버 승인 구매</h3><p>7일 관찰 완료 {data.attributed_commerce.mature_free_readers}개 · 관찰 중 {data.attributed_commerce.pending}개 · 구매 {data.attributed_commerce.buyers}개 · 전환율 {data.attributed_commerce.conversion===null?'관찰 전':(100*data.attributed_commerce.conversion).toFixed(2)+'%'} · 환불 브라우저 {data.attributed_commerce.refund_buyers}개 · 순매출 {data.attributed_commerce.net.toLocaleString()}원</p><p className="sm">풍운 단건 또는 전체 풀이 승인 주문만 포함합니다. 익명 브라우저 연결 기준이며 실제 사람 수나 개선의 인과효과가 아닙니다.{data.attributed_commerce.scan_capped?' 주문 조회 상한에 도달해 일부 주문이 빠졌을 수 있습니다.':''}</p></>}
 <h3>가격 조회 이후 사이트 전체 결제 행동</h3><p>7일 관찰 완료 {data.commerce.mature_price_viewers}개 브라우저 · 결제 시작 {data.commerce.pay_start} · 결제 차단 {data.commerce.checkout_blocked} · 서버 승인 {data.commerce.payment_approved}</p><p className="sm">다른 상품 구매가 포함될 수 있어 이 풀이의 구매 전환율로 해석하지 않습니다.</p>
 <details><summary>기기·재방문·유입별 첫풀이 → 무료 진입</summary>{data.groups.map(g=><p key={`${g.dimension}:${g.value}`}>{g.dimension==='device'?['모바일','태블릿','데스크톱'][g.value]:g.dimension==='source'?['직접·내부','검색','소셜','기타','확인 불가'][g.value]:g.value?'읽기 재방문':'읽기 첫 방문'} · 관찰 완료 {g.mature}개 중 도달 {g.mature_reached}개 · 미도달 {g.nonarrival_percent===null?'관찰 전':`${g.nonarrival_percent}%`}</p>)}</details><p className="sm">{data.note}</p></>}
 </section>;
}
