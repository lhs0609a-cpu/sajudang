'use client';

import {useEffect,useState} from 'react';
import TarotDraw from './TarotDraw';
import profiles from "../../../seed/first-portrait-profiles.json";
import visuals from "../../../seed/counselor-visuals.json";
import {track} from '@/lib/track';
import type {TopicAskSpec} from './TopicAsk';

export default function SituationAsk({spec,specialty,questions,lensId,sunSigns,current,onSubmit,onDraft,busy}:{
  spec:TopicAskSpec;
  questions:string[];
  lensId:string;
  sunSigns?:string[];
  specialty?:{label:string;question:string};
  current?:{choice:string;choice2?:string;choice3?:string;choice4?:string;choice5?:string;tarot?:string;visual?:string;stage?:string;reaction?:string;note?:string;intent?:string}|null;
  onSubmit:(topic:{choice:string;choice2?:string;choice3?:string;choice4?:string;choice5?:string;tarot?:string;visual?:string;stage?:string;reaction?:string;note?:string;intent?:string})=>void;
  onDraft?:(topic:{choice:string;choice2?:string;choice3?:string;choice4?:string;choice5?:string;tarot?:string;visual?:string;stage?:string;reaction?:string;note?:string;intent?:string})=>void;
  busy?:boolean;
}){
  const [pick,setPick]=useState(current?.choice??'');
  const [pick2,setPick2]=useState(current?.choice2??'');
  const [pick3,setPick3]=useState(current?.choice3??'');
  const [pick4,setPick4]=useState(current?.choice4??'');
  const [pick5,setPick5]=useState(current?.choice5??'');
  const [stage,setStage]=useState(current?.stage??'');
  const [reaction,setReaction]=useState(current?.reaction??'');
  const [note,setNote]=useState(current?.note??'');
  const [intent,setIntent]=useState(current?.intent??'');
  const visualSet=visuals[lensId as keyof typeof visuals];
  const [visual,setVisual]=useState(current?.visual??'');
  const observation=visualSet?.options.find(o=>o.id===visual)?.observation;
  const [tarot,setTarot]=useState(current?.tarot??'');
  const draft={stage,tarot,visual,intent,reaction:reaction.trim(),choice:pick,choice2:pick2,choice3:pick3,choice4:pick4,choice5:pick5,note:note.trim()};
  useEffect(()=>{onDraft?.(draft);},[stage,pick,pick2,pick3,pick4,pick5,note,intent,reaction,visual,tarot]);
  const ready=Object.values(draft).some(Boolean)&&(!tarot||tarot.split(',').length===3);
  const profile=profiles[lensId as keyof typeof profiles];
  const menu=specialty ? questions : [...new Set([profile.핵심물음,...questions])];
  return <section className="extraask entry-situation" aria-labelledby="situation-title">
    <h2 id="situation-title">지금 딱 하나만 묻는다면?</h2>
    <div className="og" role="group" aria-label="첫풀이에서 먼저 볼 질문">{menu.map(q=><button type="button" key={q} className={`op ${intent===q?'on':''}`} aria-pressed={intent===q} onClick={()=>setIntent(intent===q?'':q)}>{q}</button>)}</div>
    <label htmlFor="situation-note" className="q">내가 진짜 알고 싶은 건 뭐예요?</label>
    <textarea id="situation-note" className="input" rows={2} maxLength={400} value={note} onChange={e=>setNote(e.target.value)} placeholder="직접 묻고 싶으면 적어주세요 (선택)"/>
    {profile.상황선택.length>0&&<div className="og" role="group" aria-label="지금 내 상황">{profile.상황선택.map(option=><button key={option} type="button" className={`op ${stage===option?'on':''}`} aria-pressed={stage===option} onClick={()=>setStage(stage===option?'':option)}>{option}</button>)}</div>}
    <label htmlFor="situation-reaction" className="q">{profile.상황질문}</label>
    <textarea id="situation-reaction" className="input" rows={2} maxLength={300} value={reaction} onChange={e=>setReaction(e.target.value)} placeholder="아는 만큼만 적어주세요 (선택)"/>
    {lensId==='paeseon'&&<TarotDraw value={tarot} change={setTarot}/>}
    {lensId==='seoyeok'&&<section className="entry-selection"><h3>{sunSigns?.length?sunSigns.join(' · '):'나의 태양 별자리'}</h3>
      <div style={{display:'flex',gap:8}}>{sunSigns?.map(sign=>{
        const id=['양','황소','쌍둥이','게','사자','처녀','천칭','전갈','사수','염소','물병','물고기'].findIndex(name=>sign.includes(name+'자리')||(name==='사수'&&sign.includes('궁수')));
        return id>=0?<figure key={sign} style={{margin:0,maxWidth:220}}><img style={{width:'100%',borderRadius:10}} src={`/choices/reading/sign-${id}.webp`} alt={sign+' 삽화'}/><img style={{width:'100%',height:78}} src={`/choices/reading/stars-${id}.svg`} alt={sign+' 별 연결도'}/></figure>:null;
      })}</div><p>{sunSigns?.length===2?'별자리가 바뀐 날이라 출생 시간에 따라 두 별자리가 가능해요.':sunSigns?.length?'태어난 순간의 태양 별자리와 사주의 월주를 함께 읽어요.':'생년월일을 입력하면 태양 별자리를 계산해 사주와 함께 읽어요.'}</p></section>}
    {visualSet&&<fieldset className="visual-pick"><legend>{visualSet.title}</legend>
      <div>{visualSet.options.map(o=><button key={o.id} type="button" aria-pressed={visual===o.id} onClick={()=>setVisual(visual===o.id?'':o.id)}>
        <span aria-hidden="true" style={{backgroundImage:`url(${o.image})`,backgroundSize:o.panel<0?'cover':'300% 100%',backgroundPosition:o.panel<0?'center':`${o.panel*50}% center`}}/>
        <b>{o.label}</b></button>)}</div>
      {lensId==='nopa'&&<small aria-live="polite">{observation||'빨간 선의 위치를 내 손과 비교해 보세요. 함께 읽고 싶은 선 하나를 고르면 됩니다.'}</small>}
    </fieldset>}
    <style jsx>{`
      .visual-pick{padding:0;border:0;margin:1.5rem 0;min-width:0}
      legend{font-weight:700;margin-bottom:.65rem}
      .visual-pick div{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(105px,45%),1fr));gap:.55rem}
      .visual-pick button{padding:0;overflow:hidden;background:#31292b;color:#fff5ea;border:2px solid #675759;border-radius:.7rem;text-align:left;cursor:pointer}
      .visual-pick button[aria-pressed=true]{border-color:#ffd3ac;background:#563a37}
      .visual-pick span{display:block;aspect-ratio:1}
      .visual-pick b{display:block;padding:.55rem;font-size:.87rem;line-height:1.5;word-break:keep-all}
      .visual-pick small{display:block;margin-top:.6rem}
    `}</style>
    {!specialty&&<p className="q">{spec.q}</p>}
    {!specialty&&<div className="og c2" role="group" aria-label={spec.q}>
      {spec.options.map(option=><button type="button" key={option.id} className={`op ${pick===option.id?'on':''}`} aria-pressed={pick===option.id} onClick={()=>setPick(pick===option.id?'':option.id)}>{option.label}</button>)}
    </div>}
    <details><summary>상담자의 추가 질문 보기</summary>
    {!specialty&&spec.q2&&spec.options2&&<><p className="q">{spec.q2}</p><div className="og c2" role="group" aria-label={spec.q2}>
      {spec.options2.map(option=><button type="button" key={option.id} className={`op ${pick2===option.id?'on':''}`} aria-pressed={pick2===option.id} onClick={()=>{setPick2(pick2===option.id?'':option.id);track("situation_answer","a5b",{stage:2});}}><b>{option.label}</b></button>)}
    </div></>}
    {!specialty&&spec.q3&&spec.options3&&<><p className="q">{spec.q3}</p><div className="og c2" role="group" aria-label={spec.q3}>
      {spec.options3.map(option=><button type="button" key={option.id} className={`op ${pick3===option.id?'on':''}`} aria-pressed={pick3===option.id} onClick={()=>{setPick3(pick3===option.id?'':option.id);track("situation_answer","a5b",{stage:3});}}><b>{option.label}</b></button>)}
    </div></>}
    {spec.q4&&spec.options4&&<><p className="ttl">이 상담자와 함께 볼 내용 · {spec.character_axis}</p><p className="q">{spec.q4}</p><div className="og c2" role="group" aria-label={spec.q4}>
      {spec.options4.map(option=><button type="button" key={option.id} className={`op ${pick4===option.id?'on':''}`} aria-pressed={pick4===option.id} onClick={()=>{setPick4(pick4===option.id?'':option.id);track("situation_answer","a5b",{stage:4});}}><b>{option.label}</b></button>)}
    </div></>}
    {spec.q5&&spec.options5&&<><p className="q">{spec.q5}</p><div className="og c2" role="group" aria-label={spec.q5}>
      {spec.options5.map(option=><button type="button" key={option.id} className={`op ${pick5===option.id?'on':''}`} aria-pressed={pick5===option.id} onClick={()=>{setPick5(pick5===option.id?'':option.id);track("situation_answer","a5b",{stage:5});}}><b>{option.label}</b></button>)}
    </div></>}
    </details>
    <button className="btn" disabled={!ready||busy} onClick={()=>{track("situation_complete","a5b");onSubmit(draft);}}>이 이야기로 풀이 읽기</button>
  </section>;
}
