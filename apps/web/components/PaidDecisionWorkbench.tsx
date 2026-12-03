"use client";
import {useEffect,useState} from 'react';
import type {DecisionWorkbench} from '@shared/chart';
import PaidSignatureReading,{type SignatureFit} from './PaidSignatureReading';

const STORE='sd.decision-workbench.v1';
type Answer='yes'|'no'|'unknown';
const labels:Record<Answer,string>={yes:'확인했어요',no:'아직 아니에요',unknown:'모르겠어요'};
export default function PaidDecisionWorkbench({data}:{data:DecisionWorkbench}){
 return <Workbench key={data.id} data={data}/>;
}
function Workbench({data}:{data:DecisionWorkbench}){
 const storageKey=STORE+"."+data.id;
 const [answers,setAnswers]=useState<Record<string,Answer>>({}),[facts,setFacts]=useState(''),[status,setStatus]=useState('');
 const [fit,setFit]=useState<SignatureFit>(null);
 useEffect(()=>{try{const saved=JSON.parse(localStorage.getItem(storageKey) ?? localStorage.getItem(STORE) ?? 'null');
  if(saved?.id===data.id){const clean:Record<string,Answer>={};for(const q of data.questions)if(['yes','no','unknown'].includes(saved.answers?.[q.id]))clean[q.id]=saved.answers[q.id];setAnswers(clean);setFit(['close','part','different'].includes(saved.fit)?saved.fit:null);setFacts(typeof saved.facts==='string'?saved.facts.slice(0,2000):'');setStatus('이 기기에 저장한 판단표를 불러왔어요. 달라진 사실이 있으면 답을 바꿔 주세요.');}
 }catch{/* Optional storage must not prevent reading. */}},[data.id,data.questions,storageKey]);
 const started=Object.keys(answers).length>0;
 const route=data.rules.find(rule=>Object.entries(rule.when).every(([id,value])=>answers[id]===value))?.outcome??'unknown';
 const result=data.outcomes[route];
 const unknown=data.questions.filter(q=>!answers[q.id]||answers[q.id]==='unknown');
 const fitLabel=fit?{close:'가까워요',part:'일부만 맞아요',different:'다르게 느껴져요'}[fit]:'미선택';
 const signatureText=data.signature?(fit==='different'?['해석 적합도: '+fitLabel,'처음 제안한 성향 해석과 행동 조언은 보류합니다.',data.signature.exception,data.signature.alternative]:['제안된 해석: '+data.signature.title,'해석 적합도: '+fitLabel,'살려야 할 강점: '+data.signature.gift,'반복 과정: '+data.signature.loop,'바꿀 지점: '+data.signature.turn,'고민에 적용: '+data.signature.application,'적용을 바꿀 기준: '+data.signature.exception+' '+data.signature.alternative]):[];
 const text=[data.question,...signatureText,'사주 해석: '+data.headline,data.interpretation,...(data.reading?.sections.map(s=>s.title+'\n'+s.text)||[]),...data.questions.map(q=>q.text+' '+(labels[answers[q.id]]||'미응답')),
  '현재 판단: '+result.title,result.action,'감수할 비용: '+result.cost,'판단을 바꿀 조건: '+result.switch,'직접 확인한 사실: '+(facts||'미기록'),
  '확인할 자료: '+data.record,data.scope,'이 표의 답과 메모는 사용자가 직접 선택·작성했습니다.'].join('\n\n');
 function save(){try{localStorage.setItem(storageKey,JSON.stringify({id:data.id,answers,facts,fit}));setStatus('이 풀이의 판단표를 이 기기에 저장했어요. 계정과 동기화되지 않아요.');}catch{setStatus('저장 공간을 사용할 수 없어요. 아래 내용 복사 또는 파일 받기를 이용해 주세요.');}}
 function download(){const url=URL.createObjectURL(new Blob([text],{type:'text/plain;charset=utf-8'}));const a=document.createElement('a');a.href=url;a.download='성신당-내-상황-판단표.txt';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);}
 return <section className="decision-workbench" data-decision-workbench tabIndex={-1} aria-label="내 상황 판단표">
  {data.signature?<PaidSignatureReading key={data.id} data={data.signature} question={data.question} fit={fit} onFit={value=>{setFit(value);setStatus('해석에 대한 답이 바뀌었어요. 보관하려면 아래 판단표에서 저장해 주세요.');}}/>:<><p className="workbench-kicker">유료 핵심 · 해석을 내 선택에 적용하기</p><h2>{data.question}</h2><h3>{data.headline}</h3><p>{data.reading?.meaning??data.interpretation}</p></>}
  <details className="workbench-depth"><summary>사주 글자·생활의 기준·올해 운까지 자세히 읽기</summary>
  {data.reading&&<div className="workbench-reading" data-natal-depth>
   <p className="workbench-kicker">내 사주를 읽은 과정</p>
   {data.reading.sections.filter(s=>s.id==='connection'||s.id==='positions').map(s=><article key={s.id}><h3>{s.title}</h3><p>{s.text}</p></article>)}
   <details><summary>내 글자와 올해 운까지 자세히 읽기</summary>
    <p>천간은 겉에 드러난 글자, 지장간은 지지 안에 든 글자입니다. 중심과 보조를 구분해 비교했습니다.</p>
    <dl>{data.reading.placements.map(row=><div key={row.evidence_id}><dt>{row.label} · {row.group}</dt><dd>{row.text}</dd></div>)}</dl>
    {data.reading.sections.filter(s=>s.id==='timing').map(s=><article key={s.id}><h3>{s.title}</h3><p>{s.text}</p></article>)}
    <p>전통적인 상징 해석이며 실제 성격·경험·결과를 증명하지 않습니다. {data.scope}</p>
   </details>
   <article className="workbench-reality"><h3>이 풀이가 내 경험과 맞는지 가르는 기준</h3><p>{data.reading.check}</p></article>
  </div>}
  <details><summary>왜 이 순서로 읽었나요?</summary><p>{data.priority}</p><p>{data.context_reason}</p>{data.evidence.map(e=><div key={e.evidence_id}><h4>{e.label}</h4><p>{e.text}</p></div>)}<p>{data.scope}</p></details>
  </details>
  <details className="workbench-exercise"><summary>내가 확인한 사실로 다음 선택 정리하기 · 선택</summary>
  <h3>실제로 확인한 답이 해석보다 우선합니다</h3><p>아래는 사주가 추측한 경험이 아니에요. 아는 항목만 고르면 다음 행동과 판단을 바꿀 조건이 달라져요. 입력하지 않고 본문만 읽어도 됩니다.</p>
  {data.questions.map((q,i)=><fieldset key={q.id}><legend>{i+1}. {q.text}</legend>{q.id===data.first_check&&<p className="workbench-hint">이번 해석에서 먼저 비교할 항목 · 사실 여부는 직접 확인해 주세요.</p>}<div>{(Object.keys(labels) as Answer[]).map(value=><label key={value}><input type="radio" name={data.id+q.id} value={value} checked={answers[q.id]===value} onChange={()=>{setAnswers(old=>({...old,[q.id]:value}));setStatus('답이 바뀌었어요. 저장한 표를 갱신하려면 다시 저장해 주세요.');}}/>{labels[value]}</label>)}</div></fieldset>)}
  {started&&<article className="workbench-result" aria-live="polite" data-workbench-route={route}><p className="workbench-kicker">직접 고른 답으로 갱신한 판단</p><h3>{result.title}</h3><p>{result.action}</p><h4>감수할 비용</h4><p>{result.cost}</p><h4>이 사실이 달라지면 판단을 바꿉니다</h4><p>{result.switch}</p><h4>내 말로 바꿔 쓸 문장</h4><blockquote>{result.say}</blockquote>{unknown.length>0&&<p>아직 모르는 항목: {unknown.map(q=>q.text).join(' / ')} 미확인 항목은 해결됐다고 가정하지 않았어요.</p>}</article>}
  <details className="workbench-note"><summary>내 사실을 덧붙여 판단표 보관하기 · 선택</summary><p>비교할 자료: {data.record}</p><label>실제로 확인한 내용<textarea maxLength={2000} rows={4} value={facts} onChange={e=>setFacts(e.target.value)} placeholder="누가 어떤 조건에 동의했는지, 아직 답이 없는 항목은 무엇인지"/></label><p>답과 메모는 서버나 공유 카드로 전송하지 않아요. 저장을 누르면 이 브라우저에 풀이별로 판단표를 다시 열 수 있습니다. 공용 기기에서는 파일로 받아 보관하세요.</p>
   <div className="workbench-actions"><button className="btn" onClick={save}>이 기기에 저장</button><button className="btn gh" onClick={download}>판단표 파일 받기</button><button className="btn gh" onClick={()=>{try{localStorage.removeItem(storageKey);if(JSON.parse(localStorage.getItem(STORE) || "null")?.id===data.id)localStorage.removeItem(STORE);setAnswers({});setFit(null);setFacts('');setStatus('이 기기의 저장 내용과 현재 입력을 지웠어요.');}catch{setStatus('저장 내용을 지우지 못했어요. 브라우저 설정에서 사이트 데이터를 확인해 주세요.');}}}>입력과 저장 내용 지우기</button></div>
   <details><summary>복사할 내용 보기</summary><textarea aria-label="복사할 판단표" readOnly rows={8} value={text} onFocus={e=>e.target.select()}/></details>
  </details><p role="status">{status}</p></details>
 </section>;
}
