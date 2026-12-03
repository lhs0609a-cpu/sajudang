"use client";
import {useEffect,useState,useRef} from 'react';
import type {ReportResponse} from '@shared/chart';
import {useRouter} from 'next/navigation';
import {useSession} from '@/lib/store';
import {saveReadingIntent,clearReadingIntent} from '@/lib/reading-intent';
import {track} from '@/lib/track';
import {readingText} from '@/lib/reading-journey';
import NextSeats from './NextSeats';
import type {Reading,RecordValue} from './SelfKnowledgeReading';
import {api} from '@/lib/api';
import {recognitionResult,cleanRecognition} from '@/lib/self-recognition';
import {cleanProblem,problemSelection} from '@/lib/current-problem';
import ReadingExposure from './ReadingExposure';
import ReadingShareCard from './ReadingShareCard';
import {readingEvent} from '@/lib/reading-retention';

export default function FreeReadingJourney({report}: {report: ReportResponse}) {
  const router=useRouter(), s=useSession();
  const selfId=report.cuts.map(c=>c.reader_html??c.html).join('').match(/data-self-id="([^"]+)"/)?.[1];
  const [legacyRejected,setRejected]=useState(false);
  const [self,setSelf]=useState<RecordValue>({note:''}),[reading,setReading]=useState<Reading|null>(null);
  const [personal,setPersonal]=useState<{key:string;report:ReportResponse}|null>(null);
  const [refreshError,setRefreshError]=useState(false),[retry,setRetry]=useState(0);
  const cache=useRef(new Map<string,ReportResponse>());
  const topic=s.topicPick?.chartId===s.chartId&&s.topicPick?.lensId===s.cur&&s.topicPick?.concern===s.concern?s.topicPick:null;
  const topicKey=JSON.stringify(topic?{choice:topic.choice,choice2:topic.choice2,choice3:topic.choice3,choice4:topic.choice4,choice5:topic.choice5}:null);
  const check=cleanRecognition(self.recognition,self.choice);
  const problem=cleanProblem(self.problem,reading?.problem?.topic);
  const problemReady=problemSelection(reading?.problem,problem).reason;
  const rejected=problem?false:legacyRejected;
  const responseKey=JSON.stringify([s.chartId,s.cur,s.concern,s.axis4,selfId,self.answer,self.choice,self.context,check,problem,topicKey]);
  useEffect(()=>{
    const node=new DOMParser().parseFromString(report.cuts.map(c=>c.reader_html??c.html).join(''),'text/html').querySelector<HTMLElement>('[data-self-reading]');
    try{setReading(node?JSON.parse(node.dataset.selfReading||'null'):null);}catch{setReading(null);}
    const refresh=(event?:Event)=>{try{
      const key='sd.self.v1:'+s.chartId+':'+selfId;
      const detail=(event as CustomEvent|undefined)?.detail;
      const answer=detail?.key===key?detail.value:JSON.parse(localStorage.getItem(key)||'null');
      setSelf(answer||{note:''});
      setRejected(!!selfId&&(answer?.answer==='no'||answer?.choice==='neither'));
    }catch{setRejected(false);}};
    refresh();window.addEventListener('sd:self-change',refresh);window.addEventListener('storage',refresh);
    return ()=>{window.removeEventListener('sd:self-change',refresh);window.removeEventListener('storage',refresh);};
  },[selfId,s.chartId,report]);
  useEffect(()=>{
    if(!reading?.narrative||!s.chartId)return;
    const cached=cache.current.get(responseKey);
    if(cached){setPersonal({key:responseKey,report:cached});return;}
    if(!report.self_response_applied&&!self.answer&&!self.choice&&!problem&&!check&&!retry){setPersonal({key:responseKey,report});return;}
    let alive=true;setRefreshError(false);
    const controller=new AbortController();
    const timer=setTimeout(()=>{
      const started=performance.now();readingEvent('reading_request','d0',0);
      api.report({chart_id:s.chartId!,lens_id:s.cur,tier:'free',session_id:s.sessionId,concern:s.concern,axis4:s.axis4,
        extras:{topic:JSON.parse(topicKey),self_knowledge:{id:selfId,answer:self.answer,choice:self.choice,context:self.context,recognition:check,problem}}},controller.signal)
        .then(result=>{if(alive){if(cache.current.size>=8)cache.current.clear();cache.current.set(responseKey,result);setPersonal({key:responseKey,report:result});readingEvent('reading_request','d0',1,undefined,Math.round(performance.now()-started));}})
        .catch(()=>{if(alive){setRefreshError(true);readingEvent('reading_request','d0',2,undefined,Math.round(performance.now()-started));}});
    },180);
    return ()=>{alive=false;clearTimeout(timer);controller.abort();};
  },[responseKey,reading?.narrative?.version,retry]);
  const pending=!!reading?.narrative&&personal?.key!==responseKey;
  const active=personal?.key===responseKey?personal.report:report;
  const journey=active.free_journey;
  if (!journey) return <NextSeats />;
  const paid=journey.paid;
  const cut=paid && active.locked.find(c=>c.id===paid.chapter_id);
  const timing = cut?.id === 'daeun_now';
  const selected=(self.answer==='yes'||self.answer==='sometimes')&&(self.choice==='a'||self.choice==='b')?reading?.story?.[self.choice]:null;
  const selectedReason=reading?.depth?.options.find(o=>o.id===self.choice);
  const observed=recognitionResult(reading,self);
  const reflection=problem?undefined:observed?.question??selected?.question;
  return <section id="free-next-offer" tabIndex={-1} className="free-reading-journey" aria-label="무료 풀이 다음 질문">
    <header><p className="conversion-kicker">여기까지가 무료 풀이의 답이에요</p>
      <h2>{rejected ? '맞지 않는 해석으로 더 읽으라고 권하지 않겠습니다' : journey.resting ? '오늘은 여기서 쉬어가도 괜찮아요' : problemReady ? '내 상황에서 두 선택을 비교하려면' : selfId&&!selected ? '답을 정하지 않고 선택 방법을 비교하려면' : !cut ? '더 궁금한 관점으로 이어서 읽어보세요' : timing ? '이 기준을 지금 시기에 적용하면' : selfId ? '내가 왜 이런 선택을 반복하는지 더 알고 싶다면' : '이제, 실제 선택을 가를 차례예요'}</h2>
      {cut && !pending && !rejected && !journey.resting && paid?.free_answer && <p className="reading-free-takeaway"><span className="conversion-kicker">{problemReady||selected?'내 답에서 확인한 출발점':selfId?'사주에서 읽어본 모습':'무료에서 짚은 핵심'}</span><strong>{paid.free_answer}</strong></p>}
      <p>{rejected ? '이번 해석과 다른 내 모습을 기록해두세요. 다른 관점을 읽을 수 있지만, 그것도 직접 경험한 나보다 앞서지는 않습니다.' : journey.resting ? '결정하거나 다음 풀이를 고를 필요는 없어요. 다시 읽고 싶을 때 아래에서 이어갈 수 있어요.' : !cut ? '무료 시기 풀이와 다른 상담자의 관점을 아래에서 살펴볼 수 있어요.' : paid?.next_reason ?? '이 기준을 적용할 때 어떤 조건에서 선택이 달라지는지, 아래 실제 본문에서 먼저 확인해 보세요.'}</p>
    </header>
    {reflection&&reflection!==paid?.question&&!rejected&&<section className="reading-personal-next" data-personal-next data-voice-fixed><p className="conversion-kicker">무료풀이에서 내게 남은 질문</p><h3>{reflection}</h3><p>내가 고른 이유 · {selectedReason?.label}</p>{s.axis4&&<p>함께 비교한 성향 · {s.axis4}</p>}<p>이 질문을 가지고 심화풀이의 실제 첫 문장을 읽어보세요. 아래에서는 고른 고민의 선택과 그 뒤의 상황을 더 자세히 비교합니다.</p></section>}
    {pending&&!rejected&&<p role="status">{refreshError?'내 답을 이어받는 데 문제가 생겼습니다. 다시 연결한 뒤 미리보기를 확인할 수 있습니다.':'선택한 답에 이어지는 실제 심화풀이를 불러오고 있습니다.'}{refreshError&&<button className="btn gh" onClick={()=>setRetry(x=>x+1)}>다시 연결하기</button>}</p>}
    {pending&&refreshError&&!rejected&&!journey.resting&&active.sells&&<section className="reading-paid-next reading-price-recovery" data-offer-state="recovery"><h3>기본 상품과 가격은 계속 확인할 수 있어요</h3><p>선택한 답의 미리보기는 아직 확인하지 못했어요. 이전 답을 새 결과로 표시하지 않습니다. {report.lens.price?`기본 해석 ${report.lens.price.toLocaleString()}원.`:''}</p><button className="btn gh" onClick={()=>{clearReadingIntent();router.push('/pay?step=d1');}}>기본 상품과 가격 확인하기</button></section>}
    {cut && active.sells && !pending && !rejected && !journey.resting && <section className="reading-paid-next" aria-label="이 질문의 유료 상세">
      <p className="conversion-kicker">{problemReady?'내가 고른 상황에서 이어지는 다음 질문':selfId&&!selected?'답변 없이도 읽는 상황별 비교 풀이':'내 사주에서 이어지는 다음 질문'}</p>
      {selfId?<ReadingExposure screen="d0" stage={4} identity={responseKey}><h3>{paid?.question}</h3></ReadingExposure>:<h3>{paid?.question}</h3>}
      {!problem&&!timing&&!observed&&selected&&reading?.application?.[self.choice as 'a'|'b']&&<p className="reading-free-takeaway"><span className="conversion-kicker">무료에서 받은 한 가지</span>{reading.application[self.choice as 'a'|'b'].action}<br/><span>심화에서는 해본 뒤 부담이 줄었을 때, 그대로일 때, 답을 받지 못했을 때를 나눠 읽습니다.</span></p>}
      {!!paid?.answer_points?.length && <ul className="reading-paid-answers" aria-label="상세 풀이에서 확인할 답">{paid.answer_points.map(point=><li key={point}>{point}</li>)}</ul>}
      {(cut.reader_teaser || cut.teaser) && <blockquote className="reading-answer-preview">
        <p className="conversion-kicker">결제 후 읽게 될 실제 본문 미리보기</p>
        <p>{readingText(cut.reader_teaser ?? cut.teaser ?? '')}</p>
      </blockquote>}
      {cut.reader_deliverable!==paid?.next_reason&&<p>{cut.reader_deliverable ?? '이 질문에 이어지는 실제 본문의 첫 부분이에요.'}</p>}
      <p className="sm">{cut.need_tier_name}에 포함{cut.need_tier==='one'&&report.lens.price ? ` · ${report.lens.price.toLocaleString()}원` : ''} · 다음 화면에서 전체 포함 항목을 확인할 수 있어요.</p>
      <button className="btn" onClick={()=>{
        if (s.chartId) saveReadingIntent({chartId:s.chartId,lensId:s.cur,concern:s.concern,
          question:paid!.question,title:cut.reader_title ?? cut.title,tier:cut.need_tier_name,
          tierId:cut.need_tier,includedInSubscription:cut.included_in_subscription,chapterId:cut.id,excerpt:readingText(cut.reader_teaser??cut.teaser??''),deliverable:cut.reader_deliverable,reflection,mbti:s.axis4||undefined});
        track('price_click','d0');
        if(selfId)readingEvent('reading_price','d0',0);
        router.push(`/pay?step=d1&direct=1&tier=${encodeURIComponent(cut.need_tier)}`);
      }}>{problemReady ? '내 상황의 선택·실행 방법과 가격 보기' : timing ? '내 시기의 상세 풀이와 가격 보기' : selfId ? '나를 더 깊이 읽는 풀이와 가격 보기' : '두 선택의 판단 기준과 가격 보기'}</button>
    </section>}
    <details className="conversion-details reading-other-paths"><summary>무료 시기 풀이와 다른 상담자도 살펴보기</summary>
      <a className="btn gh" href="#free-period" onClick={()=>track('reading_expand','d0',{n:2})}>{journey.timing_question} · 무료</a>
      <NextSeats suggestions={journey.characters} />
    </details>
    <div id="free-reading-feedback"/>
    {selfId&&<details><summary>풀이 공유하기 · 선택</summary><ReadingShareCard lensId={s.cur}/></details>}
  </section>;
}
