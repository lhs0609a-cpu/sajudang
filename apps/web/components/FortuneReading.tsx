"use client";
import {useEffect,useState} from 'react';
import Link from 'next/link';
import {api} from '@/lib/api';
import {useSession} from '@/lib/store';
type Row={year?:number;age?:number;month?:number;name?:string;axis?:string;date?:string;state?:string;gz?:string;start?:string;end?:string;term?:string;reading?:string;explanation?:string;basis?:string;question?:string;action?:string;contacts?:string[]|string};
type Result={title:string;note?:string;rows:Row[]};

export default function FortuneReading({product}:{product:string}){
 const s=useSession(),relationship=['compatibility','couple_compatibility'].includes(product);
 const needsInput=relationship||product==='taekil';
 const [result,setResult]=useState<Result>(),[error,setError]=useState(''),[busy,setBusy]=useState(false);
 const [birth,setBirth]=useState(''),[sex,setSex]=useState<'F'|'M'|''>(''),[consent,setConsent]=useState(false),[dates,setDates]=useState('');
 const [retry,setRetry]=useState(0);
 useEffect(()=>{
   setResult(undefined);setError('');
   if(!s.chartId||needsInput)return;
   let alive=true;setBusy(true);
   api.fortuneCalculate({session_id:s.sessionId,chart_id:s.chartId,product_id:product,year:new Date().getFullYear()})
    .then(r=>{if(alive)setResult(r)}).catch(e=>{if(alive)setError(e.message)}).finally(()=>{if(alive)setBusy(false)});
   return()=>{alive=false};
 },[s.chartId,s.sessionId,product,needsInput,retry]);
 async function calculate(){
   if(!s.chartId)return;
   setBusy(true);setError('');setResult(undefined);
   try{
     const request:Parameters<typeof api.fortuneCalculate>[0]={session_id:s.sessionId,chart_id:s.chartId,product_id:product};
     if(relationship){
       if(!consent||!birth||!sex)throw new Error('상대방의 동의를 확인하고 날짜와 성별을 선택해 주세요.');
       const [year,month,day]=birth.split('-').map(Number);
       request.partner={year,month,day,sex,hour:null,minute:null,hour_known:false,birth_city:'서울'};
     }else request.dates=dates.split(/[\s,]+/).filter(Boolean);
     setResult(await api.fortuneCalculate(request));
   }catch(e){setError(e instanceof Error?e.message:'분석을 불러오지 못했습니다.')}finally{setBusy(false)}
 }
 if(!s.chartId)return <><h1>내 사주부터 입력해 주세요</h1><Link className="btn" href="/?step=a5">무료 풀이에서 시작하기</Link></>;
 return <>
   {needsInput&&<form className="conversion-card" onSubmit={e=>{e.preventDefault();void calculate()}}>
     <h1>{relationship?'같은 마음인데, 왜 기대는 엇갈릴까?':'같은 결정, 다른 날짜. 무엇이 달라질까?'}</h1>
     {relationship?<>
       <p>상대의 출생일을 받아 두 사주를 비교합니다. 이 입력은 분석 요청에만 사용하며 상대 계산한 사주로 저장하지 않습니다. 시간은 추측하지 않고 제외합니다.</p>
       <label htmlFor="partner-birth">상대의 양력 생년월일</label><input id="partner-birth" type="date" min="1900-01-01" max="2100-12-31" required value={birth} onChange={e=>setBirth(e.target.value)}/>
       <label htmlFor="partner-sex">상대의 성별</label><select id="partner-sex" required value={sex} onChange={e=>setSex(e.target.value as 'F'|'M'|'')}><option value="">선택해 주세요</option><option value="F">여성</option><option value="M">남성</option></select>
       <label><input type="checkbox" checked={consent} required onChange={e=>setConsent(e.target.checked)}/>상대방에게 이 분석에 출생 정보를 사용하는 동의를 받았습니다.</label>
     </>:<><label htmlFor="candidate-dates">비교할 날짜 · 최대 14개</label><p>예: 2026-10-03, 2026-10-08. 입력한 순서로 비교합니다. 좋은 날의 순위를 매기는 결과는 아닙니다.</p><textarea id="candidate-dates" rows={3} value={dates} onChange={e=>setDates(e.target.value)} required placeholder="YYYY-MM-DD, YYYY-MM-DD"/></>}
     <button className="btn" disabled={busy}>{busy?'계산 중…':'구매한 분석 불러오기'}</button>
   </form>}
   {error&&<div role="alert" className="warn"><p>{error}</p>{!needsInput&&<button className="btn gh" onClick={()=>setRetry(n=>n+1)}>다시 불러오기</button>}<Link href="/me">구매 내역 확인하기</Link></div>}
   {busy&&<p role="status">입력과 글자 관계를 계산하고 있습니다…</p>}
   {result&&<><h1>{result.title}</h1><p className="store-lead">{result.note}</p>
     {!result.rows.length&&<p>이번 계산에서 표시할 항목이 없습니다. 그 밖의 삶이나 관계가 없다는 뜻은 아닙니다.</p>}
     <div className="fortune-result-list">{result.rows.map((x,i)=><article key={i}>
       <p className="fortune-result-index">{String(i+1).padStart(2,'0')}{x.state?` · ${x.state}`:''}</p>
       <h2>{x.year?`${x.year}년`:x.month?`${x.month}월 절입부터`:x.age!==undefined?`${x.age}살부터`:x.name??x.axis??x.date}</h2>
       {(x.month||relationship)&&<img loading="lazy" style={{width:'100%',height:'clamp(130px,30vw,240px)',objectFit:'cover',borderRadius:12}} alt={x.month?`${x.month}월 절기 풍경`:(x.axis??'두 사람의 관계')+' 삽화'} src={x.month?`/choices/reading/month-${x.month}.webp`:`/choices/reading/pair-${x.axis?.includes('재성')?2:x.axis?.includes('관성')?3:x.axis?.includes('인성')?5:x.axis?.includes('비겁')?4:x.axis?.includes('지지')?(x.reading?.includes('충')?1:x.reading?.includes('육합')?5:4):0}.webp`}/>}
       {x.gz&&<p className="src">계산한 글자 · {x.gz}</p>}
       {x.start&&<p className="sm">{x.term} · {new Date(x.start).toLocaleString('ko-KR',{timeZone:'Asia/Seoul'})}부터{x.end?` ${new Date(x.end).toLocaleString('ko-KR',{timeZone:'Asia/Seoul'})} 전까지`:''} · 한국 시각</p>}
       <p>{x.reading}</p>{x.explanation&&<p>{x.explanation}</p>}
       {x.question&&<div className="reading-reason"><strong>내 경험에 대어 볼 질문</strong><p>{x.question}</p></div>}
       {x.action&&<details className="reading-suggestion"><summary>이 설명을 생활에 대어 보고 싶다면 · 선택</summary><p>{x.action}</p></details>}
       {(x.basis||x.contacts?.length)&&<details><summary>왜 이렇게 읽었나요?</summary><p>{x.basis}</p>{(Array.isArray(x.contacts)?x.contacts:x.contacts?[x.contacts]:[]).map((c,n)=><p key={n}>{c}</p>)}</details>}
     </article>)}</div></>}
 </>;
}
