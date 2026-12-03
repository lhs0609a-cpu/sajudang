'use client';
import {useState} from 'react';
import questions from '../../../seed/character-paid-questions.json';

export default function PaidConcern({name,lensId,initial='',onSave}:{name:string;lensId:string;initial?:string;onSave:(note:string)=>void}){
  const [note,setNote]=useState(initial);
  return <form className="extraask" onSubmit={e=>{e.preventDefault();if(note.trim())onSave(note.trim());}}>
    <label className="q" htmlFor="paid-concern">{name}에게 꼭 답을 듣고 싶은 고민은 무엇인가요? (필수)</label>
    <p>{questions[lensId as keyof typeof questions]?.[0].question} 최근 있었던 일과 가장 알고 싶은 답을 적어주세요.</p>
    <textarea id="paid-concern" className="input" required rows={4} maxLength={400} value={note} onChange={e=>setNote(e.target.value)} placeholder="제가 망설이는 건… 이렇게 생각하게 된 일은…" />
    <button className="btn" disabled={!note.trim()}>이 고민으로 상세 풀이 받기</button>
  </form>;
}
