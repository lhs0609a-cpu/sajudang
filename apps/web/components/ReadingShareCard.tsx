"use client";
import {useEffect,useRef,useState} from 'react';
import {api} from '@/lib/api';
import {useSession} from '@/lib/store';
import {track} from '@/lib/track';

type Preview=Awaited<ReturnType<typeof api.shareCardPreview>>;
/** Preview first; only the chosen public sentence is persisted on an explicit click. */
export default function ReadingShareCard({lensId}:{lensId?:string}) {
 const chartId=useSession(s=>s.chartId),cur=useSession(s=>s.cur);
 const lens=lensId??cur;
 const [data,setData]=useState<Preview|null>(null),[selected,setSelected]=useState('outer_inner');
 const [busy,setBusy]=useState(false),[error,setError]=useState(''),[notice,setNotice]=useState('');
 const [urls,setUrls]=useState<Record<string,string>>({});
 const [opened,setOpened]=useState(false);
 const version=useRef(0);
 useEffect(()=>{version.current++;setData(null);setUrls({});setError('');setNotice('');setOpened(false);setBusy(false);},[chartId,lens]);
 useEffect(()=>{
  if(!chartId)return;
  try {if(sessionStorage.getItem('sd.referral')==='1'&&!sessionStorage.getItem('sd.referral-read')){
   track('referral_reading','c2');sessionStorage.setItem('sd.referral-read','1');
  }}catch{/* Reading works without storage. */}
 },[chartId]);
 async function open(){
  if(!chartId||busy)return;
  const request=version.current;
  setBusy(true);setError('');
  try {const result=await api.shareCardPreview({chart_id:chartId,lens_id:lens});
   if(request!==version.current)return;
   setData(result);setOpened(true);track('share_card_view','c2');
  }catch{if(request===version.current)setError('공유할 문장을 불러오지 못했어요. 다시 눌러 주세요.');}
  finally{if(request===version.current)setBusy(false);}
 }
 async function prepare(){
  if(!chartId||!data||busy)return;
  const request=version.current,cardId=selected;setBusy(true);setError('');setNotice('');
  try{const result=await api.share({chart_id:chartId,concern:'dir',lens_id:lens,reveal:'sentence',card_id:cardId});
   if(request!==version.current)return;
   setUrls(old=>({...old,[cardId]:location.origin+result.path}));track('share_created','c2');
  }catch{if(request===version.current)setError('링크를 만들지 못했어요. 다시 시도해 주세요.');}
  finally{if(request===version.current)setBusy(false);}
 }
 const card=data?.cards.find(c=>c.id===selected),url=urls[selected];
 async function share(){
  if(!url||!card)return;
  setNotice('');setError('');
  if(!navigator.share){await copy();return;}
  track('share_native_open','c2');
  try{await navigator.share({title:'내 사주에서 남은 한 문장',text:card.headline+'\n너는 어떤 부분이 나와 닮았다고 생각해?',url});
   track('share_native_complete','c2');setNotice('공유 창을 마쳤어요.');
  }catch(e){if(e instanceof DOMException&&e.name==='AbortError'){track('share_cancel','c2');return;}
   setError('공유 창을 열지 못했어요. 아래 링크를 복사해 보내 주세요.');}
 }
 async function copy(){if(!url)return;try{await navigator.clipboard.writeText(url);track('share_copy','c2');setNotice('링크를 복사했어요. 원하는 대화에 붙여넣어 주세요.');}
 catch{setError('자동 복사가 막혀 있어요. 아래 주소를 선택해 복사해 주세요.');}}
 if(!chartId)return null;
 return <section className="reading-share-card noprint" aria-label="내 문장 공유">
  <p className="conversion-kicker">나를 아는 사람에게</p><h2>이 문장, 너에게도 나처럼 보여?</h2>
  <p>내 사주에서 고른 문장을 보내고, 서로 어떻게 보는지 이야기해 보세요.</p>
  {!opened?<button className="btn gh" disabled={busy} onClick={()=>void open()}>{busy?'문장 고르는 중…':'공유할 내 문장 고르기'}</button>:<>
   <div className="share-card-options" role="group" aria-label="공유할 문장 선택">{data?.cards.map(c=><button key={c.id} className="btn gh" aria-pressed={selected===c.id} disabled={busy} onClick={()=>{setSelected(c.id);setNotice('');setError('');}}>{c.label}</button>)}</div>
   {card&&<article className="sentence-preview"><p className="conversion-kicker">성신당 · {card.label}</p><blockquote>{card.headline}</blockquote><p>{card.detail}</p><small>{data?.notice}</small></article>}
   <p className="sm">위 문장만 공개해요. 이름·생년월일·출생지·사주 글자·고민과 답변·유료 본문은 보내지 않아요. 링크는 90일 동안 열립니다.</p>
   {!url?<button className="btn" disabled={busy} onClick={()=>void prepare()}>{busy?'링크 만드는 중…':'이 문장으로 공유 링크 만들기'}</button>:<>
    <div className="share-card-options"><button className="btn" onClick={()=>void share()}>친구에게 보내기</button><button className="btn gh" onClick={()=>void copy()}>링크 복사</button></div>
    <label className="sm">공유 주소<input aria-label="공유 주소" readOnly value={url} onFocus={e=>e.target.select()}/></label>
   </>}
  </>}
  {error&&<p role="alert">{error}</p>}{notice&&<p role="status">{notice}</p>}
 </section>;
}
