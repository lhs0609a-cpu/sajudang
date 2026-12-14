"use client";
import ReadingWait from "./ReadingWait";
import {adminHead} from "@/lib/api";
import {useEffect,useId,useState} from "react";
import profiles from "../../../seed/first-portrait-profiles.json";
import paidQuestions from "../../../seed/character-paid-questions.json";
type Chapter={title:string;takeaway?:string;section?:string;paragraphs:string[];highlight?:string;underline?:string;question?:string;source?:string};
function emphasized(line:string,chapter:Chapter){
  const primary=chapter.highlight && line.includes(chapter.highlight);
  const phrase=primary ? chapter.highlight : chapter.underline;
  if(!phrase || !line.includes(phrase)) return line;
  const start=line.indexOf(phrase);
  return <>{line.slice(0,start)}{primary
    ? <mark style={{background:"#f1d8a7",color:"#38291d",fontWeight:700}}>{phrase}</mark>
    : <u style={{textUnderlineOffset:"0.22em",textDecorationThickness:"0.1em"}}>{phrase}</u>}{line.slice(start+phrase.length)}</>;
}
export default function LongPortrait({chart,lens,concern,topic,paidSession,readerName,mbti,children}:{chart:string;lens:string;concern:string;topic:string;paidSession?:string;readerName?:string;mbti?:string|null;children?:React.ReactNode}){
  const alias=readerName?.trim();
  const address=alias ? (alias.endsWith("님")?alias:alias+"님") : "";
  const [question,setQuestion]=useState("");
  const [running,setRunning]=useState(true);
  const [ready,setReady]=useState(false);
  const [progress,setProgress]=useState(0);
  const [chapters,setChapters]=useState<Chapter[]>([]);
  // ★ 서버가 「값을 치르면 무엇이 열리는지」를 셈으로 내려보내면 그것을 씁니다.
  //   고정 목록(seed/character-paid-questions.json)은 사주로 답할 수 없는 물음
  //   (상대의 속마음 등)을 약속하고 있어, 셈 엔진(insight)에서는 쓰지 않습니다.
  const [offer,setOffer]=useState<{result:string;questions:{question:string;answer?:string}[]}|null>(null);
  const [serverPromised,setServerPromised]=useState<{question:string}[]|null>(null);
  const answerGroup=useId();
  const promised=paidSession ? serverPromised ?? paidQuestions[lens as keyof typeof paidQuestions] ?? [] : [];
  const [message,setMessage]=useState(paidSession?"구매한 상세 풀이를 준비하고 있어요.":"사주 미리보기를 준비하고 있어요.");
  useEffect(()=>{
    if(!running)return;
    const controller=new AbortController();
    let timer:ReturnType<typeof setTimeout>;
    async function read(){
      try{
        const r=await fetch("/api/backend/v1/"+(paidSession?"paid-portrait":"first-portrait"),{method:"POST",signal:controller.signal,
          headers:{"Content-Type":"application/json",...adminHead()},body:JSON.stringify({chart_id:chart,lens_id:lens,concern,topic:JSON.parse(topic),mbti:mbti||null,session_id:paidSession})});
        if(r.status===429){setMessage("앞선 풀이를 마치는 대로 시작할게요.");timer=setTimeout(read,10000);return;}
        if(!r.ok)throw new Error();
        const data=await r.json();
        if(controller.signal.aborted)return;
        setProgress(data.progress??0);
        setChapters(data.chapters);
        setQuestion(data.question || "");
        setOffer(data.offer ?? null);
        if(Array.isArray(data.promised))setServerPromised(data.promised);
        if(data.state==="ready"){setReady(true);setRunning(false);setMessage(paidSession?`본문 ${data.chars.toLocaleString()}자`:"");return;}
        if(data.state==="unavailable")throw new Error();
        setMessage(data.chapters.length?`${data.chapters.length}개 절을 읽을 수 있어요. 다음 절을 작성하고 있어요.`:paidSession?"첫 번째 절을 작성하고 있어요.":"사주 미리보기를 준비하고 있어요.");
        timer=setTimeout(read,4000);
      }catch{
        if(!controller.signal.aborted){setRunning(false);setMessage("작성 중 연결이 멈췄어요. 잠시 뒤 이어서 불러주세요.");}
      }
    }
    void read();
    return ()=>{controller.abort();clearTimeout(timer);};
  },[running,chart,lens,concern,topic,paidSession,mbti]);
  return <section className="first-reading-preview" aria-label={paidSession?"구매한 상세 풀이":"사주 미리보기"}>
    {!ready&&!running&&<button className="btn" onClick={()=>setRunning(true)}>풀이 다시 불러오기</button>}
    {!paidSession&&running&&<ReadingWait progress={progress}/>}
    <style jsx>{`
      @font-face{font-family:ReadingBrush;src:url('/fonts/yeon-sung/YeonSung-Regular.ttf') format('truetype');font-weight:400;font-display:swap}
      .first-reading-preview-card.letter{background:#f5eee1;color:#362d29;border:1px solid #bda98c;border-radius:6px 6px 16px 6px;padding:0;overflow:hidden;margin:24px 0;box-shadow:0 6px 18px #100c111f}
      .letter header{padding:clamp(22px,5vw,40px);background:linear-gradient(90deg,rgba(35,26,27,.97) 8%,rgba(35,26,27,.88) 52%,rgba(35,26,27,.49)),url('/images/entry-v2/desk.webp') center 54%/cover;color:#fff5e6}
      .letter header small{color:#efd3b1;font-size:.83rem;letter-spacing:.06em}
      .letter header h2{font:400 clamp(1.85rem,4.5vw,2.6rem)/1.25 ReadingBrush,Gungsuh,serif;color:inherit;letter-spacing:-.025em;margin:.4rem 0 0;text-wrap:balance;overflow-wrap:anywhere}
      .letter .prose{padding:clamp(22px,5vw,40px)}
      .letter .prose p{font-size:clamp(1rem,2vw,1.08rem);line-height:1.94;font-weight:400;color:#362d29;margin:0;overflow-wrap:anywhere}
      .prose strong{font-weight:750;color:#563528;background:#f1d8a7;border-radius:.15em;box-decoration-break:clone}
      .letter .prose p+p{margin-top:1.25em}
      .letter aside{border-top:1px solid #c7b699;margin:0 clamp(22px,5vw,40px);padding:1.3rem 0 1.7rem;color:#6a493b}
      .letter aside h3{font:400 1.48rem/1.45 ReadingBrush,Gungsuh,serif;color:#583a32;margin:0}
      .letter aside small{color:#694f40}
      .ink-writing{text-align:center;padding:24px;color:#ead9c5}
      .ink-brush{animation:write 1.7s ease-in-out infinite;transform-origin:center}
      @keyframes write{0%,100%{transform:translateX(-9px) rotate(-6deg)}50%{transform:translateX(9px) rotate(4deg)}}
      .locked-lines{margin:1rem 0;filter:blur(4px);pointer-events:none}
      .locked-lines i{display:block;height:.55em;background:currentColor;opacity:.38;border-radius:1em;margin:.8em 0;width:90%}
      .locked-lines i:last-child{width:62%}
      article p+p{margin-top:1em}
      .answer-list li{margin:.65rem 0;line-height:1.55}
      .answer-list small{margin-left:.5em}
      .answer-card{scroll-margin-top:5rem}
      .answer-card summary{cursor:pointer;padding:.7rem 0}
      @media(prefers-reduced-motion:reduce){.ink-brush{animation:none}}
    `}</style>
    <p role="status">{message}</p>
    {promised.length>0 && <nav className="answer-list" aria-label="내 고민에 대한 여섯 가지 답">
      <h2>내가 궁금한 답부터 읽기</h2>
      <ol>{promised.map(({question})=>{
        const index=chapters.findIndex(chapter=>chapter.title===question);
        return <li key={question}>{index>=0
          ? <a href={`#${answerGroup}-${index}`}>{question}</a>
          : <>{question}<small>{running ? "작성 대기" : "아직 도착하지 않음"}</small></>}</li>;
      })}</ol>
    </nav>}
    {chapters.map((chapter,i)=>paidSession
      ? <article className="first-reading-preview-card answer-card" id={`${answerGroup}-${i}`} tabIndex={-1} key={i}>
          <h2>{chapter.title}</h2>
          <p>{emphasized(chapter.paragraphs[0],chapter)}</p>
          {chapter.takeaway&&<blockquote>{chapter.takeaway}</blockquote>}
          {chapter.paragraphs.slice(1).map((line,j)=>line.startsWith("명식 근거 · ")
            ? <details key={j}><summary>사주에서 어디를 보고 이렇게 말했나요?</summary>
                <p>{line.slice("명식 근거 · ".length)}</p>
              </details>
            : <p key={j}>{emphasized(line,chapter)}</p>)}
        </article>
      : <article className="first-reading-preview-card letter" key={i}>
          <header>{(chapter.section||(i===0&&readerName?.trim()))&&<small>{[i===0&&address ? address+"께" : "",chapter.section].filter(Boolean).join(" · ")}</small>}<h2>{chapter.title}</h2></header>
          <div className="prose">{chapter.paragraphs.map((p,j)=><p key={j}>{address && (i===0||i===2) && j===Math.max(0,chapter.paragraphs.findIndex(line=>!!chapter.highlight&&line.includes(chapter.highlight))) ? address+", " : ""}{emphasized(p,chapter)}</p>)}{chapter.source&&<details style={{marginTop:'1.5rem'}}><summary>내 사주에서 무엇을 보고 한 풀이인가요?</summary><p>{chapter.source}</p><p>명식의 구성에 따른 전통적 해석입니다. 실제 성격과 경험을 확인한 결과는 아니에요.</p></details>}</div>
          {chapter.question&&ready&&<aside><small>유료 풀이에서 이어갈 질문</small><h3>{chapter.question}</h3></aside>}
        </article>)}
    {!paidSession&&ready&&question&&chapters.length>0&&<article className="first-reading-preview-card"><h2>유료로 보면 뭘 알 수 있나요?</h2>
      <p>{offer?.result ?? profiles[lens as keyof typeof profiles]?.유료결과}</p>
      <ul>{(offer?.questions ?? paidQuestions[lens as keyof typeof paidQuestions] ?? []).map((item:{question:string;answer?:string})=><li key={item.question}><b>{item.question}</b>{item.answer&&<><br/><small>{item.answer}</small></>}</li>)}</ul>
      {children}</article>}
  </section>;
}
