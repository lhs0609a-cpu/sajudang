"use client";
import {useEffect,useState} from 'react';
import type {ReportResponse} from '@shared/chart';
import {loadReadingIntent} from '@/lib/reading-intent';
import {noteFromReport,noteText,readNotes,saveNote,removeNote,type ReadingNote} from '@/lib/reading-notes';
import {track} from '@/lib/track';

function download(note:ReadingNote) {
  const url=URL.createObjectURL(new Blob([noteText(note)],{type:'text/plain;charset=utf-8'}));
  const link=document.createElement('a');link.href=url;link.download='성신당-내-선택-노트.txt';link.click();
  setTimeout(()=>URL.revokeObjectURL(url),1000);
}
export default function ReadingNotebook({report,chapterId}:{report:ReportResponse;chapterId?:string|null}) {
  const [note,setNote]=useState<ReadingNote|null>(null),[status,setStatus]=useState('');
  useEffect(()=>{
    const intent=loadReadingIntent(report.chart_id,report.lens.id,report.concern);
    const question=intent && intent.chapterId===chapterId ? intent.question : undefined;
    const current=noteFromReport(report,chapterId,question);
    if(!current){setNote(null);return;}
    let saved:ReadingNote|undefined;
    try{saved=readNotes(localStorage).find(n=>n.id===current.id);}catch{/* Private browsing can disable storage. */}
    setNote({...current,...(saved?{facts:saved.facts,next:saved.next,review:saved.review}: {})});setStatus('');
  },[report,chapterId]);
  if(!note)return null;
  return <section className="reading-notebook conversion-card" tabIndex={-1} data-reading-notebook aria-label="내 선택 노트">
    <p className="conversion-kicker">읽은 답을 실제 선택에 쓰는 방법</p>
    <h2>{chapterId?'궁금했던 질문의 답부터':'이번 풀이에서 가져갈 답'}</h2>
    <h3>{note.question}</h3><p className="note-answer">{note.answer}</p>
    <details><summary>이 답의 근거와 다른 조건 확인하기</summary><p>{note.basis}</p>{note.exception&&<p>{note.exception}</p>}
      <p>실제로 확인한 상황이 설명과 다르면 그 차이를 아래에 남겨 주세요. 풀이에 맞추려고 경험을 바꿀 필요는 없어요.</p></details>
    {note.action&&<div className="note-action"><h3>풀이에서 제안한 행동</h3><p>{note.action}</p></div>}
    <details className="note-editor"><summary>내 상황에 적용해 저장하기 · 선택</summary>
      <p>이 답과 실제 조건을 나란히 적어 두세요. 선택이 달라졌을 때 다시 비교할 수 있어요.</p>
      {([['facts','실제로 확인한 조건','말로 들은 약속, 가능한 시간, 아직 모르는 조건'],['next','내가 선택한 다음 행동','이번에 바꿀 것 하나. 지금 하지 않기로 정해도 좋아요.'],['review','다시 확인할 질문','어떤 사실이 달라지면 내 선택도 바뀔까요?']] as const).map(([key,label,placeholder])=><label key={key}>{label}<textarea value={note[key]} maxLength={2000} rows={3} placeholder={placeholder} onChange={e=>setNote({...note,[key]:e.target.value})}/></label>)}
      <p className="sm">이 기기의 브라우저에 최대 20개를 저장해요. 계정과 동기화되지 않으며, 브라우저 데이터를 지우면 사라져요. 다른 기기에서 쓰려면 파일로 받아두세요.</p>
      <button className="btn" onClick={()=>{try{saveNote(localStorage,{...note,savedAt:Date.now()});setStatus('선택 노트를 저장했어요. 내 보관함에서 다시 읽을 수 있어요.');track('practice_saved','d0');}catch{setStatus('브라우저에 저장하지 못했어요. 파일로 받아 보관해 주세요.');}}}>선택 노트 저장하기</button>
      <button className="btn gh" onClick={()=>download(note)}>답과 내 메모를 파일로 받기</button>
      <a className="btn gh" href="/me">저장한 선택 노트 보기</a>
    </details><p role="status">{status}</p>
  </section>;
}

export function SavedReadingNotes() {
  const [notes,setNotes]=useState<ReadingNote[]>([]),[status,setStatus]=useState('');
  useEffect(()=>{try{setNotes(readNotes(localStorage));}catch{setStatus('이 브라우저에서는 저장한 노트를 읽을 수 없어요.');}},[]);
  return <section className="saved-reading-notes" data-saved-reading-notes aria-label="저장한 선택 노트">
    <h2>다시 선택할 때 꺼내 볼 내 노트</h2><p>풀이의 답과 직접 확인한 조건을 함께 보관해요. 이 브라우저에 저장한 노트입니다.</p>
    {notes.length?notes.map(note=><details key={note.id} className="conversion-card"><summary>{note.question}</summary><p className="note-answer">{note.answer}</p>
      {([['facts','실제로 확인한 조건'],['next','선택한 행동'],['review','다시 확인할 질문']] as const).map(([key,label])=>note[key]&&<div key={key}><h3>{label}</h3><p className="note-answer">{note[key]}</p></div>)}
      <button className="btn gh" onClick={()=>download(note)}>답과 메모를 파일로 받기</button><button className="btn gh" onClick={()=>{try{removeNote(localStorage,note.id);setNotes(readNotes(localStorage));setStatus('선택 노트를 삭제했어요.');}catch{setStatus('삭제하지 못했어요. 다시 시도해 주세요.');}}}>이 노트 삭제</button>
    </details>):<p>풀이에서 ‘내 상황에 적용해 저장하기’를 열면 첫 노트를 남길 수 있어요.</p>}<p role="status">{status}</p>
  </section>;
}
