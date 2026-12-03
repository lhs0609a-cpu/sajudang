"use client";
import {useEffect,useRef,useState} from 'react';
import {createPortal} from 'react-dom';
import {problemSelection,changeProblemReason,type CurrentProblem,type ProblemSpec} from '@/lib/current-problem';
import {readingEvent} from '@/lib/reading-retention';
import ReadingExposure from './ReadingExposure';
import ReadingRetentionFeedback from './ReadingRetentionFeedback';
export default function CurrentProblemReading({spec,value,onChange,excludePerspective=false}:{spec:ProblemSpec;value?:CurrentProblem;excludePerspective?:boolean;onChange:(v:CurrentProblem|undefined)=>void}){
 const {checked,situation,reason}=problemSelection(spec,value);
 const identity=[spec.topic,checked?.situation,checked?.reason].join(':');
 const resultHeading=useRef<HTMLHeadingElement>(null);
 const previousIdentity=useRef(identity);
 const [feedbackHost,setFeedbackHost]=useState<HTMLElement|null>(null);
 useEffect(()=>{setFeedbackHost(document.getElementById('free-reading-feedback'));},[]);
 useEffect(()=>{
  if(previousIdentity.current!==identity&&reason)resultHeading.current?.focus({preventScroll:true});
  previousIdentity.current=identity;
 },[identity,reason]);
 const constraint=spec.constraints?.find(c=>c.id===checked?.constraint);
 function change(v:CurrentProblem|undefined,stage:number,unknown=false){readingEvent('reading_choice','d0',stage,unknown?1:0);onChange(v);}
 return <section id="free-reading-choice" tabIndex={-1} className="personal-reading-map current-problem-reading" data-current-problem-form aria-label="현재 고민부터 확인하기">
  <p className="conversion-kicker">현재 고민에서 출발하는 무료풀이</p><h2>{reason?'내 답에서 읽은 해석':spec.question}</h2>
  {!reason&&<p>상황과 이유를 고르면 내 답에 맞춰 읽습니다. 답하기 어렵다면 아래에서 상황별 풀이와 첫 행동을 먼저 읽어도 됩니다.</p>}
  <nav className="reading-route" aria-label="무료풀이 안에서 이동"><a href="#free-reading-choice">상황·이유</a><a href="#free-next-offer">다음 풀이·가격 안내</a></nav>
  <details open={!checked}><summary>{situation?`현재 상황 · ${situation.label} · 바꾸기`:'현재 상황 고르기 · 선택'}</summary><div className="self-followup-options" role="group" aria-label="현재 막힌 상황">
   {spec.options.map(o=><button type="button" key={o.id} aria-pressed={checked?.situation===o.id} onClick={()=>change({version:'problem-v1',topic:spec.topic,situation:o.id},1)}>{o.label}</button>)}
   <button type="button" aria-pressed={checked?.situation==='unknown'} onClick={()=>change({version:'problem-v1',topic:spec.topic,situation:'unknown'},1,true)}>해당하는 상황이 없거나 아직 모르겠어요</button>
  </div></details>
  {situation&&<details open={!reason}><summary>{reason?`고른 이유 · ${reason.label} · 바꾸기`:situation.question}</summary><div className="self-followup-options" role="group" aria-label="현재 상황의 이유">
   {situation.reasons.map(r=><button type="button" key={r.id} aria-pressed={checked?.reason===r.id} onClick={()=>change(changeProblemReason(checked!,r.id),2)}>{r.label}</button>)}
   <button type="button" aria-pressed={checked?.reason==='unknown'} onClick={()=>change(changeProblemReason(checked!,'unknown'),2,true)}>둘 다 아니거나 아직 모르겠어요</button>
  </div></details>}
  <div aria-live="polite" data-current-problem-result={reason?.id??'unconfirmed'}>
   {reason?<><h3 ref={resultHeading} tabIndex={-1}>{situation!.label}</h3><p className="conversion-kicker">직접 고른 이유 · {reason.label}</p>
    <ReadingExposure screen="d0" stage={3} identity={identity}><p className="sm">여기서 짚을 건 방금 고른 답이에요. 가장 최근에 같은 일이 있었던 날을 떠올려 보세요.</p><p>{reason.insight}</p></ReadingExposure>
    {reason.depth&&<><h3>실제 장면에서 확인할 차이</h3><p>{reason.depth.scene}</p>
     <section className="current-problem-perspective"><h3>내 사주에서 제안하는 비교 관점</h3>
      {excludePerspective||checked?.resonance==='different'?<p>이 사주 관점은 내 모습과 다르다는 답을 반영해 제외했습니다. 직접 고른 상황과 이유를 먼저 읽습니다.</p>:<><p>{reason.depth.perspective}</p><p>{reason.depth.comparison}</p><p>{reason.depth.check}</p><button type="button" className="btn gh" onClick={()=>change({...checked!,detail_reason:reason.id,resonance:'different'},4)}>이 사주 관점은 나와 달라요</button></>}
      <details><summary>이 관점을 고른 근거</summary><p className="sm">{reason.depth.basis}</p></details>
     </section></>}
    <h3>다음번엔 무엇을 바꿀 건가요?</h3><p>{constraint?.action??((excludePerspective||checked?.resonance==='different')?(reason.base_action??reason.action):reason.action)}</p>
    {constraint&&<p>{constraint.insight}</p>}
    {!!spec.constraints?.length&&<details><summary>실행을 막는 현실 조건이 있나요? · 선택</summary><p>답하지 않아도 해석을 읽을 수 있습니다. 고르면 첫 행동과 상세 실행 순서가 바뀝니다.</p><div className="self-followup-options" role="group" aria-label="현실 조건">
     {spec.constraints.map(c=><button type="button" key={c.id} aria-pressed={checked?.constraint===c.id} onClick={()=>change({...checked!,detail_reason:reason.id,constraint:c.id},3,c.id==='unknown')}>{c.label}</button>)}
    </div></details>}
    {reason.depth&&<details><summary>이 설명을 적용할 범위</summary><p>{reason.depth.boundary}</p></details>}
    {feedbackHost&&createPortal(<details><summary>이번 풀이에 의견 남기기 · 선택</summary><ReadingRetentionFeedback key={identity} onMismatch={()=>change({...checked!,detail_reason:reason.id,resonance:'different'},4)}/></details>,feedbackHost)}
   </>:checked&&<p>아직 확인하지 않은 이유는 비워둡니다. 맞지 않는 상황이나 마음을 억지로 고를 필요는 없습니다. 위에서 상황과 이유를 바꾸거나 답을 지우고 기본 해석을 읽을 수 있습니다.</p>}
  </div>
  {!reason&&spec.options[0]&&<section className="free-reading-example"><h3>답하기 전에 읽는 무료 예시</h3><p>“{spec.options[0].label}”에서 “{spec.options[0].reasons[0].label}”에 해당한다면</p><p>{spec.options[0].reasons[0].insight}</p><p><strong>첫 행동 · </strong>{excludePerspective?(spec.options[0].reasons[0].base_action??spec.options[0].reasons[0].action):spec.options[0].reasons[0].action}</p><p className="sm">아직 내 답으로 선택한 내용은 아닙니다. 다른 상황은 아래에서 펼쳐보세요.</p></section>}
  {!reason&&<details className="free-reading-comparison" key={situation?.id??'all'} onToggle={e=>{if(e.currentTarget.open)readingEvent('reading_choice','d0',6,0);}}>
   <summary>답하지 않고 상황별 풀이 먼저 읽기 · 무료</summary>
   <p>아래는 비교해 볼 가능성입니다. 읽기만 해서는 내 답으로 저장되지 않습니다.</p>
   {(situation?[situation]:spec.options).map(option=><details className="free-reading-case" key={option.id}>
    <summary>{option.label}</summary>
    {option.reasons.map(example=><article key={example.id}>
     <h4>{example.label}</h4>
     <ReadingExposure screen="d0" stage={5} identity={identity+option.id+example.id}><p>{example.insight}</p></ReadingExposure>
     {example.depth&&<p>{example.depth.scene}</p>}
     {example.depth&&<p>{excludePerspective||value?.resonance==='different'?'맞지 않는다고 답한 사주 관점은 제외합니다.':example.depth.comparison}</p>}
     <p><strong>지금 해볼 한 가지</strong><br/>{excludePerspective||value?.resonance==='different'?(example.base_action??example.action):example.action}</p>
    </article>)}
   </details>)}
  </details>}
  {checked&&<button type="button" className="btn gh" onClick={()=>change(undefined,5)}>현재 고민의 답 지우기 · 기본 해석 읽기</button>}
 </section>;
}
