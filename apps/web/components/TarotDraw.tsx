'use client';

import {useState} from 'react';
import arcana from '../../../seed/major-arcana.json';

const positions=['현재','걸림돌','다음 선택'];
const numerals=['0','I','II','III','IV','V','VI','VII','VIII','IX','X','XI','XII','XIII','XIV','XV','XVI','XVII','XVIII','XIX','XX','XXI'];

function deal(used:number[]){
  const deck=arcana.map((_,i)=>i).filter(i=>!used.includes(i));
  for(let i=deck.length-1;i>0;i--){
    const j=Math.floor(Math.random()*(i+1));
    [deck[i],deck[j]]=[deck[j],deck[i]];
  }
  return deck;
}

export default function TarotDraw({value,change}:{value:string;change:(value:string)=>void}){
  const drawn=value?value.split(',').map(pair=>pair.split(':').map(Number)):[];
  const [layout,setLayout]=useState<number[]|null>(null);
  function reveal(slot:number){
    if(drawn.length===3||drawn.some(([n])=>n===slot))return;
    let cards=layout;
    if(!cards){
      const rest=deal(drawn.map(([,id])=>id));
      cards=Array.from({length:5},(_,n)=>drawn.find(([s])=>s===n)?.[1]??rest.pop()!);
      setLayout(cards);
    }
    change([...drawn.map(pair=>pair.join(':')),slot+':'+cards[slot]].join(','));
  }
  return <fieldset className="spread"><legend>패선생의 세 장 타로</legend>
    <p aria-live="polite">{drawn.length<3?`현재 · 걸림돌 · 다음 선택 순서로 뽑아요. 지금은 ‘${positions[drawn.length]}’ 자리를 고르세요.`:'세 장이 모두 열렸어요. 이 패와 내 명식을 함께 읽습니다.'}</p>
    <div className="cards">{Array.from({length:5},(_,slot)=>{
      const order=drawn.findIndex(([n])=>n===slot);
      const id=order<0?null:drawn[order][1];
      const card=id===null?null:arcana[id];
      return <button key={slot} type="button" className={card?'face':'back'} onClick={()=>reveal(slot)} disabled={!!card||drawn.length===3}
        aria-label={card?positions[order]+' · '+card.name:(slot+1)+'번째 뒷면 카드 선택'}>
        {card&&id!==null&&<><small>{numerals[id]}</small><img src={`/choices/reading/tarot-${id}.webp`} alt="" /><b>{card.name}</b></>}
      </button>;
    })}</div>
    {drawn.length>0&&<><ol>{drawn.map(([,id],i)=><li key={id}><b>{positions[i]} · {arcana[id].name}</b>　{arcana[id].symbol}</li>)}</ol>
      <button type="button" className="op" onClick={()=>{setLayout(null);change('');}}>다시 섞기</button></>}
    <style jsx>{`
      .spread{border:1px solid #756052;padding:1rem;border-radius:14px;margin:1.4rem 0;min-width:0}
      legend{font-weight:700;padding:0 .4rem}.spread p,.spread li{font-size:.9rem;line-height:1.6}
      .cards{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:clamp(3px,1vw,8px);margin:1rem 0}
      .cards button{aspect-ratio:2/3;border:1px solid #b39a6e;border-radius:5px;cursor:pointer;padding:2px}
      .back{background:#452536 url('/choices/tarot-back.png') center/cover}.back:disabled{opacity:.4}
      .face{display:flex;flex-direction:column;align-items:center;justify-content:space-around;color:#492c32;background:#f4e9cc;opacity:1}
      .face img{width:100%;min-height:0;flex:1;object-fit:cover;border-radius:3px}.face b,.face small{font-size:clamp(.65rem,2vw,.95rem)}
      ol{padding-left:1.4rem}li+li{margin-top:.45rem}
    `}</style></fieldset>;
}
