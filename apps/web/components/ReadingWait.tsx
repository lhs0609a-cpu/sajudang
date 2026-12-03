export default function ReadingWait({progress=0}:{progress?:number}){
  return <figure style={{margin:"20px 0",textAlign:"center"}}>
    <img src="/images/reading-wait.webp" alt="" width="1100" height="619" style={{width:"100%",height:"auto",borderRadius:12,display:"block"}}/>
    <figcaption style={{padding:"14px 0 0"}}>잠시만 기다려 주세요</figcaption>
    <progress aria-label="풀이 작성 진행률" value={progress} max={100} style={{width:"100%",height:8,accentColor:"#d9ac8c"}}/>
    <div aria-live="polite" style={{fontVariantNumeric:"tabular-nums"}}>{progress}% 작성 · {100-progress}% 남음</div>
  </figure>;
}
