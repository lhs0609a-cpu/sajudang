"use client";
import {useEffect,useState} from 'react';
import {hydrateMember,memberCall,useMember} from '@/lib/member';
import {useSession} from '@/lib/store';

type SavedBirth={id:string;name:string;birth:{year:number;month:number;day:number;hour:number|null;minute:number|null;hour_known:boolean;sex:'M'|'F';birth_city:string}};
export default function MemberBirthPicker(){
  const {user,ready}=useMember();
  useEffect(()=>{if(!useMember.getState().ready)void hydrateMember()},[]);
  return user?<SavedBirths key={user.id}/>:ready?<p><a href="/me?returnTo=%2F">로그인하고 회원 사주 불러오기</a></p>:null;
}
function SavedBirths(){
  const [rows,setRows]=useState<SavedBirth[]>([]),[error,setError]=useState(''),[retry,setRetry]=useState(0),[loading,setLoading]=useState(true);
  useEffect(()=>{
    let active=true;
    setLoading(true);setError('');
    memberCall<{readings:SavedBirth[]}>('/library').then(data=>{
      if(!active)return;
      const seen=new Set<string>();
      setRows(data.readings.filter(row=>{
        const key=JSON.stringify([row.name,row.birth]);
        if(seen.has(key))return false;
        seen.add(key);return true;
      }));
    }).catch(e=>{if(active)setError(e.message)}).finally(()=>{if(active)setLoading(false)});
    return ()=>{active=false};
  },[retry]);
  if(error)return <p role="alert">{error} <button onClick={()=>setRetry(n=>n+1)}>다시 불러오기</button></p>;
  if(loading||!rows.length)return <p>{loading?'회원 사주를 불러오는 중입니다.':'보관한 사주가 없습니다. 아래에 입력해 주세요.'}</p>;
  return <label>회원 보관함에서 불러오기<select className="fld" defaultValue="" onChange={e=>{
    const row=rows.find(r=>r.id===e.target.value);if(!row)return;
    const b=row.birth;
    useSession.getState().set({name:row.name||'',year:b.year,month:b.month,day:b.day,hour:b.hour,minute:b.minute??0,hourKnown:b.hour_known,city:b.birth_city,sex:b.sex,sexSet:true,axis4:null,concernSet:false,tier:"free",rarity:null,divergence:null,chartId:null,features:null,topicPick:null,hookReview:null});
    e.target.value='';
  }}><option value="">저장한 사주 선택</option>{rows.map(r=><option key={r.id} value={r.id}>{r.name||'이름 없는 사주'} · {r.birth.year}.{r.birth.month}.{r.birth.day} · {r.birth.birth_city} · {r.birth.hour_known?`${r.birth.hour}시 ${r.birth.minute??0}분`:'시간 미상'}</option>)}</select></label>;
}
