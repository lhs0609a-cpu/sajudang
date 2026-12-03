"use client";
import {useEffect,useState} from 'react';
import Link from 'next/link';
import {useRouter} from 'next/navigation';
import Shell from '@/components/Shell';
import PracticeCard from '@/components/PracticeCard';
import ServerText from '@/components/ServerText';
import {ReadingSpeaker} from '@/components/ReadingVoice';
import {selectSavedReading} from '@/components/MemberLibrary';
import {memberCall,downloadReading,useMember} from '@/lib/member';
export default function SavedReading({params}:{params:{id:string}}){
  const {user,ready}=useMember(),router=useRouter();const [row,setRow]=useState<any>(null),[error,setError]=useState('');
  useEffect(()=>{setRow(null);if(user)memberCall('/reading/'+encodeURIComponent(params.id)).then(setRow).catch(e=>setError(e.message));},[params.id,user?.id]);
  return <Shell screen="f2" title="보관한 풀이"><Link className="btn gh" href="/me">내 보관함으로</Link>
    {ready&&!user?<Link className="btn" href={'/me?returnTo='+encodeURIComponent('/library/'+params.id)}>로그인하고 풀이 열기</Link>:row?<>
      <h1>{row.name||'나'}의 사주 · {row.lens_name}</h1><p>{row.birth.year}.{row.birth.month}.{row.birth.day} · {row.axis4||'MBTI 미선택'}</p><p className="sm">저장한 출생 정보와 고민, 기본 질문에 고른 답을 바탕으로 한 풀이예요. 상대방의 출생 정보와 그림·몸 상태 등 추가 질문의 답은 저장하지 않아요. 환불하거나 이용 기간이 끝나면 볼 수 있는 범위가 달라져요.</p>
      <button className="btn" onClick={()=>downloadReading(row.id).catch(e=>setError(e.message))}>풀이 다운로드 · 인쇄/PDF</button>
      <p>그때는 지나쳤던 문장이, 지금은 다르게 읽힐 수 있어요. 마음에 걸리는 제목부터 펼쳐보세요. 설명이 수정되면 저장한 정보를 바탕으로 새 풀이를 보여드려요.</p>
      {row.report.cuts.map((cut:any,index:number)=><details className="reading-chapter" key={cut.id} open={index===0}>
        <summary>{cut.reader_title ?? cut.title}<span>펼쳐 읽기</span></summary>
        <ReadingSpeaker lensId={row.lens_id} label={cut.reader_title ?? cut.title}/>
        <div dangerouslySetInnerHTML={{__html:cut.reader_html ?? cut.html}}/>
        <details className="reading-evidence"><summary>계산 근거 확인</summary><ServerText as="p" className="src" html={cut.source ?? ''}/></details>
      </details>)}
      {row.report.practice&&<PracticeCard practice={row.report.practice} lensId={row.lens_id}/>}
      <button className="btn" onClick={async()=>{try{await selectSavedReading(row);router.push('/lobby?tab=b2');}catch(e){setError((e as Error).message);}}}>이 사주로 상담자 20명 둘러보기</button>
      <button className="btn gh" onClick={async()=>{if(!window.confirm('이 풀이를 보관함에서 삭제할까요? 구매 권한은 유지됩니다.'))return;try{await memberCall('/reading/'+row.id,undefined,'DELETE');router.push('/me');}catch(e){setError((e as Error).message);}}}>보관함에서 삭제</button>
    </>:!error&&<p>보관한 풀이를 불러오고 있습니다.</p>}
    {error&&<p role="alert">{error}</p>}
  </Shell>;
}
