"use client";
import {useEffect, useState} from 'react';
import {api} from '@/lib/api';
import {useSession} from '@/lib/store';
import type {RelayPick} from '@shared/chart';
import {LENS_BY_ID} from '@/lib/lenses';
import {CHARACTER_QUESTIONS} from '@/lib/curiosity';

const BY_CONCERN:Record<string,string[]>={money:['haengsu','pungun','hongmae'],work:['hunjang','pungun','baegun'],love:['wolha','yeondam','hwagyeong'],people:['hwagyeong','hongmae','nopa'],dir:['pungun','hunjang','cheongam'],health:['yakcho','dongja','nopa'],real_estate:['haengsu','ilgwan','cheongam']};
export default function ReaderSuggestions({concern,onChoose}:{concern?:string;onChoose:(id:string)=>void}) {
  const {chartId, sessionId, read, skipped, cur} = useSession();
  const [matches,setMatches] = useState<RelayPick[]>([]);
  useEffect(()=>{
    let active=true;
    setMatches([]);
    if(chartId && concern){
      api.relay({chart_id:chartId,session_id:sessionId,read,skipped,last_lens:cur,concern})
        .then(result=>{if(active)setMatches(result.recommend.filter(row=>LENS_BY_ID[row.lens_id]?.released));})
        .catch(()=>{ /* The concern-based directory remains available offline. */ });
    }
    return ()=>{active=false;};
  },[chartId,sessionId,read,skipped,cur,concern]);
  const ids=matches.length ? matches.map(row=>row.lens_id) : BY_CONCERN[concern??'']??['pungun','haengsu','wolha'];
  return <section className="reader-suggestions" aria-label="질문으로 고르는 상담자">
    <h2>{matches.length?'내 사주에서 이어지는 질문':concern?'이 고민을 다루는 상담자':'어떤 질문부터 풀어볼까요?'}</h2>
    <div>{ids.filter(id=>LENS_BY_ID[id]?.released).map(id=><button type="button" className="op" key={id} onClick={()=>onChoose(id)}>
      <small>{LENS_BY_ID[id].name}</small><strong>{CHARACTER_QUESTIONS[id]}</strong>
      <span>{matches.find(row=>row.lens_id===id)?.reason ?? LENS_BY_ID[id].specialty}</span>
    </button>)}</div>
  </section>;
}
