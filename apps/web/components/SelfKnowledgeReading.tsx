"use client";
import {useEffect,useState} from 'react';
import {useSession} from '@/lib/store';
import MbtiChoice from './MbtiChoice';
import {rememberSelfResponse} from '@/lib/self-response';
import SelfKnowledgeChapters,{SELF_CHAPTERS} from './SelfKnowledgeChapters';
import type {PersonalApplication} from './PersonalReadingMap';
import SelfRecognitionCheck from './SelfRecognitionCheck';
import CurrentProblemReading from './CurrentProblemReading';
import ReadingExposure from './ReadingExposure';
import {cleanProblem,type CurrentProblem,type ProblemSpec} from '@/lib/current-problem';
import {cleanRecognition,recognitionResult} from '@/lib/self-recognition';
import type {RecognitionCheck,RecognitionData} from '@/lib/self-recognition';
type Answer='yes'|'sometimes'|'no'|'unsure';
type Choice='a'|'b'|'neither';
type Context='close'|'evaluation'|'recent'|'other';
type Difference='opposite'|'motive'|'unknown';
type Opening={version:string;headline:string;scene:string;action:string;scope:string;basis:string;question:string;evidence_ids:string[]};
export type RecordValue={answer?:Answer;choice?:Choice;context?:Context;difference?:Difference;recognition?:RecognitionCheck;problem?:CurrentProblem;note:string};
export type NarrativeKey='value'|'loop'|'relationship'|'strength'|'mbti';
export type Reading={opening?:Opening;problem?:ProblemSpec;recognition?:RecognitionData|null;application?:PersonalApplication|null;inputs?:string[];id:string;headline:string;summary:string;outer:string;inner:string;value:string;angle:string;reflection:string;loop:string;basis:string;narrative?:{version:string;first:string[][];overview:string[];disclosures:{slot:number;label:string;text:string}[];contrast:string;topic:string;titles:Record<NarrativeKey,string>;branches:Record<'a'|'b',Record<NarrativeKey,string[]>>;scope:Record<string,string>};story?:Record<'a'|'b',{loop:string;relationship:string;strength:string;question:string}>;mbti?:{type:string;bridge:string;axes:{code:string;title:string;text:string;question:string}[]}|null;periods?:{id:string;label:string;span:string;gz:string;title:string;text:string;paragraphs?:string[]}[];depth:{title:string;insight:string;question:string;options:{id:'a'|'b';label:string;text:string}[]}};
const OPTIONS: [Answer,string][]=[['yes','내 모습과 가까워요'],['sometimes','때에 따라 달라요'],['no','내 모습과 달라요'],['unsure','아직 모르겠어요']];
const CONTEXTS:[Context,string,string][]=[
 ['close','가까운 사람 앞에서','가까운 사람 앞에서 더 나타난다고 답했습니다. 모두에게 같은 모습이 아니라는 점이 중요합니다. 아래에서 고르는 이유도 그 관계에서의 마음으로 읽겠습니다. 가까운 사람을 잃을까 두려운지까지는 이 답만으로 정하지 않습니다.'],
 ['evaluation','평가받거나 보여줄 때','평가받는 상황에서 더 나타난다고 답했습니다. 평소의 나와 누군가의 판단을 앞둔 나는 다를 수 있습니다. 이 모습을 일상 전체의 자신감이나 성격으로 넓히지 않고, 평가 앞에서 무엇이 걸리는지 살펴봅니다.'],
 ['recent','예전보다 요즘에만','예전부터 늘 그랬던 것이 아니라 요즘 더 나타난다는 답입니다. 원래 성격이라고 굳히기 전에 지금의 여유나 주변 조건이 달라졌는지 비교할 필요가 있습니다. 달라진 원인은 아직 확인하지 않았습니다.'],
 ['other','다른 상황이거나 아직 구분하기 어려워요','특정한 상황을 아직 정하지 않았습니다. 가까운 관계나 평가 때문이라고 대신 결론내리지 않겠습니다. 아래에서 마음의 이유만 먼저 비교해도 됩니다.'],
];
const DIFFERENCES:[Difference,string,string][]=[
 ['opposite','나는 보통 반대로 행동해요','보통 반대로 행동한다고 확인했습니다. 앞에서 제안한 반복 방식은 내 설명에서 제외합니다. 반대로 행동한다는 사실만으로 숨겨진 두려움이 있다고 덧붙이지 않겠습니다. 나에게 자연스러운 반응이 무엇인지 내 말로 남길 수 있습니다.'],
 ['motive','행동은 비슷하지만 이유가 달라요','겉으로 보이는 행동과 그 이유가 다르다고 확인했습니다. 앞선 해석이 행동은 닮게 묘사했어도 속마음을 짚었다고 볼 수 없습니다. 아래 기록에는 왜 그렇게 하는지 직접 적어보세요. 그 이유를 사주로 다시 덮어쓰지 않습니다.'],
 ['unknown','어느 부분인지 아직 설명하기 어려워요','다르다는 느낌은 있지만 이유를 아직 정하지 않았습니다. 설명할 수 없다고 해서 원래 해석이 맞는 것은 아닙니다. 지금은 이 해석을 보류한 상태로 남깁니다.'],
];
function read(key:string):RecordValue{
 try{
  const v=JSON.parse(localStorage.getItem(key)||'null');
  if(v&&typeof v.note==='string'&&(!v.answer||OPTIONS.some(([a])=>a===v.answer)))return {
   answer:v.answer,note:v.note.slice(0,400),problem:cleanProblem(v.problem),
   choice:['yes','sometimes'].includes(v.answer)&&['a','b','neither'].includes(v.choice)?v.choice:undefined,
   context:v.answer==='sometimes'&&CONTEXTS.some(([id])=>id===v.context)?v.context:undefined,
   difference:v.answer==='no'&&DIFFERENCES.some(([id])=>id===v.difference)?v.difference:undefined,
   recognition:['yes','sometimes'].includes(v.answer)?cleanRecognition(v.recognition,v.choice):undefined,
  };
 }catch{}
 return {note:''};
}
export default function SelfKnowledgeReading({html,mode='free'}:{html:string;mode?:'first'|'free'}){
 const chart=useSession(s=>s.chartId);
 const [reading,setReading]=useState<Reading|null>(null),[value,setValue]=useState<RecordValue>({note:''});
 const [draft,setDraft]=useState(''),[status,setStatus]=useState(''),[key,setKey]=useState('');
 const [fromFirst,setFromFirst]=useState(false);
 useEffect(()=>{try{setFromFirst(sessionStorage.getItem('sd.first-read:'+chart)==='1');}catch{}},[chart]);
 useEffect(()=>{
  const node=new DOMParser().parseFromString(html,'text/html').querySelector<HTMLElement>('[data-self-id]');
  if(!node){setReading(null);setKey('');return;}
  const d=node.dataset;
  let payload;try{payload=JSON.parse(d.selfReading||'null');}catch{}
  if(!payload?.depth||!Array.isArray(payload.depth.options)||payload.depth.options.length!==2){setReading(null);setKey('');return;}
  const next:Reading={...payload,id:d.selfId||'',headline:d.selfHeadline||'',summary:d.selfSummary||''};
  const storageKey=chart&&next.id?'sd.self.v1:'+chart+':'+next.id:'';
  setReading(next);setKey(storageKey);setStatus('');
  const refresh=(event?:Event)=>{const detail=(event as CustomEvent|undefined)?.detail;const saved=detail?.key===storageKey?detail.value:storageKey?read(storageKey):{note:''};saved.problem=cleanProblem(saved.problem,next.problem?.topic);setValue(saved);setDraft(saved.note);if(chart)rememberSelfResponse(chart,next.id,saved);};
  const onStorage=(event:StorageEvent)=>{if(event.key===storageKey||event.key===null)refresh();};
  refresh();window.addEventListener('sd:self-change',refresh);window.addEventListener('storage',onStorage);
  return ()=>{window.removeEventListener('sd:self-change',refresh);window.removeEventListener('storage',onStorage);};
 },[html,chart]);
 function save(next:RecordValue){
  next={...next,problem:cleanProblem(next.problem,reading?.problem?.topic),recognition:next.context===value.context&&['yes','sometimes'].includes(next.answer??'')?cleanRecognition(next.recognition,next.choice):undefined};
  setValue(next);
  if(chart&&reading)rememberSelfResponse(chart,reading.id,next);
  if(!key){setStatus('이 화면에서만 반영됩니다.');return;}
  try{localStorage.setItem(key,JSON.stringify(next));setStatus('이 기기에 저장했습니다.');}
  catch{setStatus('저장하지 못했습니다. 지금 화면에는 반영했습니다.');}
  window.dispatchEvent(new CustomEvent('sd:self-change',{detail:{key,value:next}}));
 }
 if(!reading)return mode==='free'?<article dangerouslySetInnerHTML={{__html:html}}/>:null;
 const opening=reading.opening;
 const displayHeadline=opening?.headline??reading.headline;
 const displayScene=opening?.scene??reading.inner;
 const selected=reading.depth.options.find(o=>o.id===value.choice);
 const context=CONTEXTS.find(([id])=>id===value.context),difference=DIFFERENCES.find(([id])=>id===value.difference);
 const fits=value.answer==='yes'||value.answer==='sometimes';
 const observed=recognitionResult(reading,value);
 const conclusion=observed?observed.summary:value.answer==='no'?(difference?.[2]||'이 해석은 내 모습과 다릅니다. 어떤 점이 다른지는 아직 정하지 않았습니다.'):
  selected?(value.answer==='sometimes'?'이 모습은 상황에 따라 다릅니다. ':'이 모습이 나와 가깝다고 답했습니다. ')+(context?(context[0]==='other'?'나타나는 상황은 아직 특정하지 않았습니다. ':context[1]+' 더 나타난다고 답했습니다. '):'')+'내가 고른 이유는 “'+selected.label+'”입니다.':
  value.choice==='neither'?'모습은 일부 닮았지만, 제시된 두 이유는 내 마음과 다릅니다. 이유를 새로 정하지 않았습니다.':
  value.answer==='sometimes'?'이 모습은 상황에 따라 달라집니다. 어떤 마음에서 나오는지는 아직 확인하지 않았습니다.':
  value.answer==='yes'?'겉으로 보이는 모습은 나와 가깝습니다. 그 행동의 이유까지 확인한 것은 아닙니다.':'아직 이 해석을 내 성향으로 확정하지 않았습니다.';
 const currentProblem=value.answer==='no'&&value.problem&&(value.problem.reason==='a'||value.problem.reason==='b')?{...value.problem,detail_reason:value.problem.reason,resonance:'different' as const}:value.problem;
 const problemForm=mode==='free'&&reading.problem?<CurrentProblemReading spec={reading.problem} value={currentProblem} excludePerspective={value.answer==='no'} onChange={problem=>save({...value,problem,note:draft})}/>:null;
 if(mode==='free'&&reading.problem&&(value.problem||(!value.choice&&!value.recognition)))return <section id="free-reading-reason" tabIndex={-1} className="self-knowledge-tool" data-self-tool={reading.id} data-voice-fixed>
  <p className="conversion-kicker">첫풀이 다음 · 내 상황에 적용하기</p>
  {!cleanProblem(value.problem,reading.problem.topic)&&<section><h2>{value.answer==='no'?'맞지 않았던 성향 해석은 내려놓습니다':fromFirst?'같은 행동도 이유에 따라 다음 선택이 달라집니다':displayHeadline}</h2><ReadingExposure screen="d0" stage={2} identity={reading.id}><p>{value.answer==='no'?'직접 겪는 상황과 이유에서 다시 시작할 수 있습니다.':fromFirst?'첫풀이에서 본 모습을 지금 고민과 비교해보세요. 아래에서는 상황마다 다른 이유와 첫 행동을 읽습니다.':displayScene}</p></ReadingExposure></section>}
  {problemForm}
  <p role="status" className="self-save-status">{status}</p>
  <details className="portrait-basis"><summary>사주에서 제안한 모습과 근거</summary><p>{displayHeadline}</p><p>{opening?.basis??reading.basis}</p><p>현재 고민에서는 직접 고른 상황과 이유를 먼저 적용합니다.</p></details>
  <section id="free-period" tabIndex={-1}><details><summary>현재·다음 시기의 주제 읽기 · 무료</summary><p>계산한 시기에서 제안하는 비교 주제입니다. 실제 경험과 다르면 적용하지 않습니다. 앞서 다르다고 답한 해석을 시기 탓으로 되살리지 않습니다.</p>{reading.periods?.map(period=><article key={period.id}><h3>{period.label} · {period.span}</h3><p>{period.title}</p>{(period.paragraphs??[period.text]).map((text,i)=><p key={i}>{text}</p>)}<small>계산한 글자: {period.gz}</small></article>)}</details></section>
  <section id="self-knowledge-note" tabIndex={-1} className="self-knowledge-note"><details><summary>내 말로 남기기 · 선택</summary><p>맞는 점과 다른 점, 요즘에만 달라진 모습도 남길 수 있습니다.</p><label htmlFor={'self-note-'+reading.id}>내 경험 메모</label><textarea id={'self-note-'+reading.id} value={draft} maxLength={400} onChange={e=>setDraft(e.target.value)}/><button type="button" onClick={()=>save({...value,note:draft})}>내 기록 저장</button><button type="button" onClick={()=>{if(key){try{localStorage.removeItem(key);}catch{setStatus('기록을 지우지 못했습니다. 다시 시도해주세요.');return;}}setValue({note:''});setDraft('');if(chart)rememberSelfResponse(chart,reading.id,{});window.dispatchEvent(new CustomEvent('sd:self-change',{detail:{key,value:{note:''}}}));setStatus('이 해석의 답과 기록을 지웠습니다.');}}>답과 기록 지우기</button><p>답과 기록은 이 기기에 저장됩니다. 직접 적은 메모는 전송하지 않습니다.</p></details></section>
  <ReadingExposure screen="d0" stage={6} identity={reading.id}><p className="sm">무료풀이의 끝입니다. 필요하면 아래에서 더 읽을 내용과 가격을 확인할 수 있습니다.</p></ReadingExposure>
 </section>;
 return <section className="self-knowledge-tool" data-self-tool={reading.id} data-voice-fixed>
  {mode==='free'&&reading.narrative&&!selected&&value.answer!=='no'&&value.choice!=='neither'&&<article className="self-reading-opening free-portrait-reading"><p className="conversion-kicker">첫풀이에서 이어지는 나의 이야기</p><h2>{reading.headline}</h2><p>{reading.outer}</p><p className="self-reading-scope">같은 행동을 하는 이유는 서로 다를 수 있습니다. 가까운 이유를 고르면, 관계에서 보이는 모습부터 나를 돕는 힘까지 그 답에 맞춰 이어집니다.</p></article>}
  <div>
  {mode==='free'&&<p>{reading.inner}</p>}
  {problemForm}
  <div className="self-recognition">
   <p className="conversion-kicker">내 경험과 비교하기 · 답변은 선택</p>
   <h3>{mode==='first'?'내 모습과 가까운가요?':'첫풀이에서 짚은 모습, 지금은 어떻게 느끼나요?'}</h3>
   {mode==='free'&&<p>{reading.headline}</p>}
   <div className="self-answer-options" role="group" aria-label="내 모습과 비교">
    {OPTIONS.map(([answer,label])=><button key={answer} type="button" aria-pressed={value.answer===answer} onClick={()=>save(value.answer===answer?{...value,note:draft}:{note:draft,answer})}>{label}</button>)}
   </div>
   {mode==='first'&&<><p className="self-answer-reply" role="status">{value.answer==='sometimes'?'무료풀이에서 현재 상황과 이유를 비교하고, 달라지는 모습은 내 말로 남길 수 있습니다.':value.answer==='yes'?'무료풀이에서 비슷한 행동 뒤의 두 이유를 비교하고, 내 쪽에 가까운 해석을 읽습니다.':value.answer==='no'?'앞선 해석을 내 성향으로 확정하지 않겠습니다. 무료풀이에서 다른 모습을 남길 수 있습니다.':'답은 나중에 골라도 됩니다. 무료풀이에서 서로 다른 이유를 비교해보세요.'}</p><p role="status">{status}</p></>}
  </div>
  </div>
  {mode==='free'&&<>
   <MbtiChoice/>
   {reading.story&&<nav className="free-reading-index self-story-index" aria-label="내 마음을 읽는 순서">{SELF_CHAPTERS.map(([id,label])=><a key={id} href={'#'+id}>{label}</a>)}</nav>}
   <article className="self-depth-body free-portrait-reading" data-response-branch={[value.answer||'unanswered',value.context||'',value.choice||'',value.difference||''].join(':')}>
    <section id="free-reading-reason" tabIndex={-1}>
     <h2>{value.answer==='no'?'나와 다른 설명은 내려놓겠습니다':selected?'이제, 내가 고른 이유에서 읽습니다':reading.depth.title}</h2>
     {value.answer==='no'?<p>행동을 닮게 묘사했어도, 내 마음과 다르면 나를 잘 읽었다고 할 수 없습니다. 어느 부분이 다른지 구분해 내 기록에 반영할 수 있습니다.</p>:
      <>{!selected&&<p>{reading.depth.insight}</p>}<h3>{value.answer==='sometimes'?'이 모습이 드러나는 범위부터 좁힙니다':value.answer==='yes'?'닮은 모습과 그 이유는 따로 확인합니다':'아직 나의 이야기로 정하지 않고 읽습니다'}</h3>
       <p>{value.answer==='sometimes'?'때에 따라 다르다는 답은 중요합니다. 어디서나 같은 성격이라는 설명으로 넓히지 않고, 특정 관계나 상황에서만 나타나는 모습으로 읽겠습니다.':value.answer==='yes'?'이 모습이 가깝다는 답을 반영했습니다. 다만 같은 행동을 해도 속마음까지 같지는 않습니다. 아래에서 실제로 더 가까운 이유를 고르면, 그 답에 해당하는 해석만 이어집니다.':'사주에서 제안한 해석입니다. 두 이유를 읽고 떠오르는 경험이 없다면, 맞는 쪽을 억지로 고르지 않아도 됩니다.'}</p></>}
    </section>
    <section id="free-reading-choice" tabIndex={-1}>
     {value.answer==='no'?<><h3>어떤 점이 다른가요?</h3><div className="self-followup-options" role="group" aria-label="해석과 다른 부분">{DIFFERENCES.map(([id,label])=><button key={id} aria-pressed={value.difference===id} onClick={()=>save({...value,note:draft,difference:id})}>{label}</button>)}</div><p className="self-personal-insight">{difference?.[2]||'이유를 고르지 않아도 다르다는 답은 그대로 남습니다. 다른 성향을 무작정 붙여 맞는 답을 찾지는 않겠습니다.'}</p></>:
     <>
      {value.answer==='sometimes'&&<><h3>언제 더 가까운 모습인가요?</h3><div className="self-context-options" role="group" aria-label="이 모습이 나타나는 상황">{CONTEXTS.map(([id,label])=><button key={id} aria-pressed={value.context===id} onClick={()=>save({...value,note:draft,context:id})}>{label}</button>)}</div>{context&&<p className="self-context-reading">{context[2]}</p>}</>}
      <h3>{reading.depth.question}</h3>
      {fits?<>
       <div className="self-followup-options" role="group" aria-label="내 행동에 더 가까운 이유">{reading.depth.options.map(option=><button key={option.id} aria-pressed={value.choice===option.id} onClick={()=>save({...value,note:draft,choice:option.id})}>{option.label}</button>)}<button aria-pressed={value.choice==='neither'} onClick={()=>save({...value,note:draft,choice:'neither'})}>둘 다 아니거나 아직 모르겠어요</button></div>
       {selected?<section className="self-personal-insight" aria-live="polite"><p className="conversion-kicker">내가 고른 이유에서 이어지는 풀이</p><h3>{selected.label}</h3><p>{observed?.summary??selected.text}</p></section>:value.choice==='neither'?<p className="self-personal-insight">제시한 두 이유는 선택하지 않았습니다. 행동이 비슷하다는 답을 속마음까지 맞혔다는 뜻으로 받아들이지 않겠습니다. 실제 이유는 아래에 직접 남기거나 아직 모르는 상태로 둘 수 있습니다.</p>:<p>가까운 이유를 고르면, 두 해석 중 내 답에 해당하는 설명이 펼쳐집니다. 어느 쪽도 맞지 않아도 됩니다.</p>}
      </>:<div className="self-unconfirmed-comparison"><p>아직 확인하지 않은 두 가지 가능성입니다.</p><ul>{reading.depth.options.map(o=><li key={o.id}>{o.label}</li>)}</ul><p>이 모습이 내 이야기인지부터 생각해보세요. 위에서 ‘가깝다’ 또는 ‘때에 따라 다르다’를 고르면 두 이유를 더 자세히 비교할 수 있습니다. 아직 모르겠다면 원래 해석을 아래에서 펼쳐 읽어도 됩니다.</p></div>}
     </>}
    </section>
    <section id="free-reading-exception" tabIndex={-1}>
     <h3>이번 답으로 알게 된 것과, 아직 모르는 것</h3><p className="self-confirmed-summary">{conclusion}</p>
     <p>{selected?'이것은 방금 고른 답에 대한 해석입니다. 다른 상황에서도 같은지, 언제부터 그랬는지는 아직 확인하지 않았습니다. 한 번의 답으로 나 전체를 설명하지 않습니다.':'답이 정해지지 않은 부분은 빈칸으로 남겨둡니다. 나중에 다른 모습이 떠오르면 위의 답을 바꿀 수 있습니다.'}</p>
     <a className="free-practice-link" href="#self-knowledge-note">내 말로 정리하고 저장하기 · 무료</a>
    </section>
    <details className="portrait-basis"><summary>이 해석을 고른 사주 근거</summary><p>{reading.basis}</p><p>사주에서 제안한 해석과 내가 직접 고른 답은 구분합니다. 사주만으로 실제 경험이나 마음의 이유가 확인되는 것은 아닙니다.</p></details>
   </article>
   <SelfRecognitionCheck reading={reading} value={value} onChange={next=>save({...next,note:draft})}/>
   {reading.story&&<SelfKnowledgeChapters reading={reading} value={value}/>}
   <details className={value.answer==='no'?'self-rejected-reading':'self-original-reading'}><summary>{value.answer==='no'?'내 모습과 다르다고 답한 원래 해석':observed?'풀이 전체와 근거 다시 읽기':'답하기 전의 해석과 다른 가능성도 보기'}</summary><div dangerouslySetInnerHTML={{__html:html.replace(/\sid="(?:free-reading-reason|free-reading-choice|free-reading-exception)"/g,'')}}/></details>
   <section id="self-knowledge-note" tabIndex={-1} className="self-knowledge-note">
    <h3>내가 확인한 내 모습</h3><p>{conclusion}</p>
    <label htmlFor={'self-note-'+reading.id}>내 말로 적기 · 선택</label>
    <textarea id={'self-note-'+reading.id} value={draft} maxLength={400} placeholder="내가 고른 이유에서 맞는 점, 다른 상황에서는 달라지는 점을 적어보세요." onChange={e=>setDraft(e.target.value)}/>
    <button type="button" onClick={()=>save({...value,note:draft})}>내 기록 저장</button>
    <button type="button" onClick={()=>{if(key){try{localStorage.removeItem(key);}catch{setStatus('기록을 지우지 못했습니다. 다시 시도해주세요.');return;}}setValue({note:''});setDraft('');window.dispatchEvent(new Event('sd:self-change'));setStatus('이 해석의 답과 기록을 지웠습니다.');}}>답과 기록 지우기</button>
    <p>답과 기록은 이 기기에 저장됩니다. 다음 풀이를 열 때 선택한 답을 함께 반영합니다. 직접 적은 메모는 전송하지 않습니다.</p><p role="status">{status}</p>
   </section>
  </>}
 </section>;
}
