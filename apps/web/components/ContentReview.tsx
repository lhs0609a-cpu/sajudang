"use client";
import {useCallback,useEffect,useState} from 'react';
import {API_BASE} from '@/lib/api';

type Check={status:'pending'|'pass'|'fail'|'na';evidence:string;score?:number|null};
type Criterion={id:string;title:string;rule:string;reject:string;good?:string;optional:boolean};
type RecordRow={id:string;at:string;revision:string;page_id:string;character:string;concern:string;scenario:string;viewport:'mobile'|'desktop';method:'editor'|'user'|'expert';unit_ids?:string[];reviewer:string;checks:Record<string,Check>;status:string};
type Unit={id:string;title:string;applies:string;excludes:string;rule:string;boundary:string;status:string;expert_cases:number};
type Data={revision:string;version:string;scope_note:string;criteria:Criterion[];score_anchors?:Record<string,string>;quality95?:{target:number;scored_cases:number;achieved_cases:number;overall_score:number|null;note:string};units?:Unit[];pages:{id:string;title:string;route:string;status:string;counts:Record<string,number>}[];cases:RecordRow[];history:RecordRow[]};
const labels:Record<string,string>={unreviewed:'미검토',pending:'미완료',pass:'이 사례 확인',fail:'수정 필요',na:'해당 없음',stale:'재검토 필요',recorded:'기록한 사례 확인'};

export default function ContentReview({accessKey,token}:{accessKey:string;token:string}){
 const [data,setData]=useState<Data|null>(null),[error,setError]=useState(''),[message,setMessage]=useState('');
 const [loading,setLoading]=useState(false),[saving,setSaving]=useState(false),[page,setPage]=useState('a1');
 const [checks,setChecks]=useState<Record<string,Check>>({}),[dirty,setDirty]=useState(false),[writing,setWriting]=useState(false);
 const [character,setCharacter]=useState(''),[concern,setConcern]=useState(''),[scenario,setScenario]=useState('');
 const [reviewer,setReviewer]=useState(''),[viewport,setViewport]=useState<'mobile'|'desktop'>('mobile'),[method,setMethod]=useState<'editor'|'user'|'expert'>('editor');
 const [unitIds,setUnitIds]=useState<string[]>([]);
 const headers=useCallback(()=>{const h:Record<string,string>={'Content-Type':'application/json'};if(accessKey)h['x-funnel-key']=accessKey;if(token)h['x-admin-token']=token;return h;},[accessKey,token]);
 const load=useCallback(async(signal?:AbortSignal)=>{
  setLoading(true);setError('');
  try{const r=await fetch(`${API_BASE}/v1/admin/content-review`,{headers:headers(),cache:'no-store',signal});if(!r.ok)throw Error('내용 검토 기록을 불러오지 못했습니다. 관리자 로그인과 연결을 확인해 주세요.');const d:Data=await r.json();if(!signal?.aborted)setData(d);}
  catch(e){if(!signal?.aborted)setError(e instanceof Error?e.message:'불러오기 실패');}finally{if(!signal?.aborted)setLoading(false);}
 },[headers]);
 useEffect(()=>{setData(null);setChecks({});setDirty(false);const c=new AbortController();void load(c.signal);return()=>c.abort();},[load]);
 const reset=(id:string)=>{if(dirty&&!window.confirm('저장하지 않은 내용을 지우고 다른 화면을 선택할까요?'))return;setPage(id);setChecks({});setUnitIds([]);setScenario('');setCharacter('');setConcern('');setDirty(false);setMessage('');setWriting(true);};
 const edit=(id:string,patch:Partial<Check>)=>{setChecks(old=>({...old,[id]:{...(old[id]??{status:'pending',evidence:''}),...patch}}));setDirty(true);setMessage('');};
 async function save(e:React.FormEvent){
  e.preventDefault();if(!data)return;setSaving(true);setError('');setMessage('');
  try{const body={revision:data.revision,page_id:page,character,concern,scenario,viewport,method,reviewer,unit_ids:unitIds,checks:Object.fromEntries(data.criteria.map(c=>[c.id,checks[c.id]??{status:'pending',evidence:''}]))};
   const r=await fetch(`${API_BASE}/v1/admin/content-review`,{method:'POST',headers:headers(),body:JSON.stringify(body)});const result=await r.json();
   if(!r.ok){const detail=typeof result.detail==='string'?result.detail:Array.isArray(result.detail)?result.detail.map((x:{msg:string})=>x.msg).join(' / '):'저장하지 못했습니다.';throw Error(detail);}
   setDirty(false);setMessage(`저장했습니다 · ${labels[result.status]}. 이전 기록도 보관됩니다.`);await load();
  }catch(e){setError(e instanceof Error?e.message:'저장하지 못했습니다.');}finally{setSaving(false);}
 }
 const current=data?.pages.find(p=>p.id===page);
 return <section className="content-review" id="content-review" aria-labelledby="content-review-title">
  <h2 id="content-review-title">내용 설계 기준과 사람의 검토</h2>
  <p>질문에 맞는 설명인지, 처음 읽어도 이해할 수 있는지를 확인합니다. 자동 검사 1만 건을 실제 이용자 1만 명의 평가로 세지 않습니다.</p>
  <p><a href="#quality-dashboard">자동 검사 결과는 따로 보기</a> · <button type="button" disabled={loading||saving||dirty} onClick={()=>void load()}>검토 기록 새로 불러오기</button></p>
  {error&&<p role="alert">{error}</p>}{message&&<p role="status">{message}</p>}{loading&&!data&&<p role="status">내용 검토 기록을 불러오는 중입니다.</p>}
  {data&&<>
   <p className="content-review-notice"><strong>미검토 {data.pages.filter(p=>p.status==='unreviewed').length}개 화면 · 수정 필요 {data.pages.filter(p=>p.status==='fail').length}개 · 재검토 필요 {data.pages.filter(p=>p.status==='stale').length}개</strong><br/>{data.scope_note}</p>
   <p>문구나 설명 코드가 바뀐 배포에서는 이전 기록을 재검토로 표시합니다. 근거 없이 확인 처리할 수 없으며, 하나라도 수정 필요면 그 사례는 통과하지 않습니다.</p>
   {data.quality95&&<section className="content-review-notice" aria-label="항목별 95점 목표"><h3>평균이 아닌 모든 적용 항목 95점 이상</h3><p>점수 기록 {data.quality95.scored_cases}건 · 모든 적용 항목 95점 이상인 사례 {data.quality95.achieved_cases}건 · 전체 콘텐츠 점수: 미측정</p><p>{data.quality95.note}</p><ul>{Object.entries(data.score_anchors??{}).map(([range,meaning])=><li key={range}>{range}점: {meaning}</li>)}</ul></section>}
   <section className="content-review-notice"><h3>읽는 사람의 고민을 듣고 답하는 말</h3><p>모든 페이지와 모든 캐릭터에 적용합니다. 성향·고민 풀이에서는 호칭과 주어를 분명히 하고, 그 사람의 답에 이어서 말합니다. 버튼·가격·계산표에는 호칭을 억지로 넣지 않습니다.</p><p>무료 본문은 바로 펼쳐 읽고, 자세한 근거는 선택해서 봅니다. 유료 안내는 충분한 무료 설명 뒤에 실제로 제공하는 다음 질문과 연결합니다.</p><p>핵심 풀이가 가장 먼저 눈에 들어와야 합니다. 근거·펼쳐보기·반복 안내는 차분한 색과 작은 크기로 낮추고, 가격·동의·오류·키보드 초점은 선명하게 유지합니다.</p></section>
   <details><summary>내용 설계·이해도 기준 {data.criteria.length}가지</summary><ol>{data.criteria.map(c=><li key={c.id}><strong>{c.title}</strong><p>{c.rule}</p>{c.good&&<p>좋은 예: {c.good}</p>}<p>통과시키지 않는 예: {c.reject}</p></li>)}</ol></details>
   <details><summary>풀이에 사용하는 해석과 검토 기록 ({data.units?.length??0}개)</summary><p>글자의 위치와 두 역할의 관계를 읽는 기준입니다. 계절·전체 비중·사용자 답변을 함께 설명하며, 전문가의 검토 기록이 없으면 검수됐다고 표시하지 않습니다. 확인한 사례가 있어도 모든 상황에서 해석이 맞는다는 뜻은 아닙니다.</p>{data.units?.map(u=><article key={u.id}><h3>{u.title} · {labels[u.status]}</h3><p><code>{u.id}</code> · 전문가 검토로 기록한 확인 사례 {u.expert_cases}개</p><p>적용 조건: {u.applies}</p><p>{u.rule}</p><p>다르게 읽을 조건: {u.boundary}</p><p>제외 조건: {u.excludes}</p></article>)}</details>
   <details><summary>전체 {data.pages.length}개 화면의 검토 현황</summary><div className="content-review-table"><table><thead><tr><th>화면</th><th>상태</th><th>현재 기록한 사례</th></tr></thead><tbody>{data.pages.map(p=><tr key={p.id}><td><button type="button" onClick={()=>reset(p.id)}>{p.title}</button></td><td>{labels[p.status]}</td><td>확인 {p.counts.pass} · 수정 {p.counts.fail} · 미완료 {p.counts.pending} · 재검토 {p.counts.stale}</td></tr>)}</tbody></table></div></details>
   <details open={writing} onToggle={e=>setWriting(e.currentTarget.open)}><summary>화면별 검토 기록하기</summary>
   <label htmlFor="content-page">검토할 화면</label><select id="content-page" value={page} onChange={e=>reset(e.target.value)}>{data.pages.map(p=><option key={p.id} value={p.id}>{p.title} · {labels[p.status]}</option>)}</select>
   {current?.route&&!current.route.includes('[')&&<p><a href={current.route} target="_blank" rel="noreferrer">선택한 화면 열기</a> · 오류·비로그인·구매 전후 등 확인한 상태는 아래 상황에 적어 주세요.</p>}
   {current?.route.includes('[')&&<p>실제로 저장하거나 공유한 시험 자료로 화면을 연 뒤 검토해 주세요.</p>}
   <p>이름·생년월일 등 실제 이용자의 개인정보는 적지 마세요. 사례 하나의 기록을 다른 캐릭터나 상황의 검토로 대신하지 않습니다.</p>
   <form onSubmit={save}>
    <div className="content-review-fields">
     <label>캐릭터 (해당할 때)<input value={character} maxLength={50} onChange={e=>{setCharacter(e.target.value);setDirty(true);}} placeholder="예: 풍운도령"/></label>
     <label>고민 (해당할 때)<input value={concern} maxLength={50} onChange={e=>{setConcern(e.target.value);setDirty(true);}} placeholder="예: 부동산"/></label>
     <label>화면 크기<select value={viewport} onChange={e=>{setViewport(e.target.value as typeof viewport);setDirty(true);}}><option value="mobile">모바일</option><option value="desktop">PC</option></select></label>
     <label>검토 방법<select value={method} onChange={e=>{setMethod(e.target.value as typeof method);setDirty(true);}}><option value="editor">담당자가 읽고 확인</option><option value="user">실제 이용자에게 읽게 하고 확인</option><option value="expert">사주 해석자가 근거와 해석을 검토</option></select></label>
    </div>
    <label>검토자 표시<input required minLength={2} maxLength={80} value={reviewer} onChange={e=>{setReviewer(e.target.value);setDirty(true);}} placeholder="담당자 별칭 또는 시험 참여자 번호"/></label>
    <label>선택한 상황과 확인한 상태<textarea required minLength={3} maxLength={300} value={scenario} onChange={e=>{setScenario(e.target.value);setDirty(true);}} placeholder="예: 상황 선택 없음 / 무료 / 첫 방문. 다음을 누른 뒤 예시가 다르다고 답함."/></label>
    <details><summary>이번에 확인한 해석 연결하기 ({unitIds.length}개)</summary><p>실제로 읽은 풀이의 해석만 선택하세요. 전체를 한 번에 확인 처리하지 않습니다.</p>{data.units?.map(u=><label key={u.id}><input type="checkbox" checked={unitIds.includes(u.id)} onChange={e=>{setUnitIds(old=>e.target.checked?[...old,u.id]:old.filter(id=>id!==u.id));setDirty(true);}}/>{u.title} <code>{u.id}</code></label>)}</details>
    {data.criteria.map((c,i)=>{const check=checks[c.id]??{status:'pending',evidence:''};return <fieldset key={c.id}><legend>{i+1}. {c.title}</legend><p>{c.rule}</p>{c.good&&<p>좋은 예: {c.good}</p>}<p>수정할 예: {c.reject}</p>
     <label htmlFor={`content-status-${c.id}`}>판단</label><select id={`content-status-${c.id}`} value={check.status} onChange={e=>edit(c.id,{status:e.target.value as Check['status'],...(['pending','na'].includes(e.target.value)?{score:null}:{})})}><option value="pending">미검토·미완료</option><option value="pass">이 사례에서 확인함</option><option value="fail">수정 필요</option>{c.optional&&<option value="na">이 화면에는 해당 없음</option>}</select>
     <label htmlFor={`content-score-${c.id}`}>이 항목의 점수 · 평가하지 않았다면 비워 두기</label><input id={`content-score-${c.id}`} type="number" min={0} max={100} step={1} disabled={check.status==='pending'||check.status==='na'} value={check.score??''} onChange={e=>edit(c.id,{score:e.target.value===''?null:Number(e.target.value)})}/>
     {check.score!=null&&check.score<95&&<p>95점 목표 미달입니다. 아래에 보완할 문장과 이유를 남겨 주세요.</p>}
     <label htmlFor={`content-evidence-${c.id}`}>{c.id.startsWith('understand_')?'읽은 사람이 자기 말로 설명한 답':'확인한 문장·행동과 판단 이유'}</label><textarea id={`content-evidence-${c.id}`} required={check.status!=='pending'} minLength={check.score!=null?30:check.status!=='pending'?8:undefined} maxLength={2000} value={check.evidence} onChange={e=>edit(c.id,{evidence:e.target.value})}/>
    </fieldset>;})}
    <p>이용자·전문가 검토는 담당자가 기록한 방법과 근거를 표시합니다. 참여 여부나 전문성을 시스템이 별도로 인증한 결과는 아닙니다.</p>
    <button type="submit" disabled={saving||loading}>{saving?'저장 중…':'검토 기록 저장'}</button>{dirty&&<span role="status"> · 아직 저장하지 않은 내용이 있습니다.</span>}
   </form>
   <details><summary>이 화면의 이전 기록 ({data.history.filter(r=>r.page_id===page).length}개)</summary>{data.history.filter(r=>r.page_id===page).map(r=><article key={r.id}><h3>{labels[r.status]} · {r.scenario}</h3><p>{r.character||'캐릭터 없음'} · {r.concern||'고민 없음'} · {r.viewport==='mobile'?'모바일':'PC'} · {r.method==='editor'?'담당자 검토':r.method==='expert'?'사주 해석자 검토로 기록':'실제 이용자 검토로 기록'}</p><p>{r.unit_ids?.map(id=>data.units?.find(u=>u.id===id)?.title??id).join(" · ")}</p><p>{r.reviewer} · {new Date(r.at).toLocaleString('ko-KR')}</p><dl>{data.criteria.map(c=><div key={c.id}><dt>{c.title} · {labels[r.checks[c.id]?.status]??'미검토'}</dt><dd>{r.checks[c.id]?.evidence||'근거 없음'}</dd></div>)}</dl></article>)}</details>
   </details>
  </>}
 </section>;
}
