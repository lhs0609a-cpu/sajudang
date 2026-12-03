"use client";


type Peek = {lens_id:string;lens_name:string;ask:string;head:string;reader_head?:string;reader_complete?:boolean;mask:number;source:string|null;chars:number};
export default function CheckoutReveal({lensId,name,peek,cuts,chars,minutes,question,previewError,deliverable}:{lensId:string;name:string;peek:Peek[]|null;cuts:number;chars:number;minutes:number;question?:string;deliverable?:string;previewError?:string|null}){
  return <section className="checkout-reveal" aria-label="결제 후 추가로 확인할 내용">
    <p className="conversion-kicker">더 읽으면 알 수 있는 내용</p>
    <h3>{question ?? (name+'의 상세 풀이')}</h3>
    {deliverable&&<p>{deliverable}</p>}
    {peek?.length ? <div className="checkout-real-preview">
      <span>{question?'이 상품에 포함된 해석의 다른 예시':'이 사주로 만든 실제 해석의 일부'}</span>
      {peek.slice(0,3).map((row,index)=><article key={`${row.lens_id}-${index}`}>
        <small>{row.lens_name} · {row.chars.toLocaleString()}자</small>
        <h4>{row.ask}</h4>
        <p>{row.reader_head ?? row.head}{row.reader_complete ? '' : '…'}</p>
        <div className="checkout-secret" aria-label="이어지는 해석은 결제 후 공개"><i/><i/><b>이어지는 해석은 결제 후 읽을 수 있습니다</b></div>
      </article>)}
    </div>:<p className="conversion-note">{previewError?'해석 예시를 불러오지 못했어요. 아래의 다시 불러오기 버튼으로 확인해 주세요.':peek?'지금은 보여드릴 해석 예시가 없어요. 포함 항목을 확인해 주세요.':'이 사주로 만든 해석 예시를 불러오고 있어요…'}</p>}
    <div className="checkout-reveal-volume">
      <h4>읽은 뒤 내 손에 남길 것</h4>
      <p>질문의 답과 판단 근거를 읽고, 내 상황에서 확인한 조건과 다음 행동을 선택 노트로 남길 수 있어요. 노트는 이 브라우저에 저장하거나 파일로 받을 수 있습니다.</p>
      <p>무료에서는 핵심 특징과 지금 할 일을 읽었습니다. 아래 상품에 포함된 추가 항목에서는 그 특징을 시기·관계·선택 조건과 함께 자세히 읽습니다.</p>
      <span>추가로 읽을 수 있는 분량</span>
      <strong>{cuts}개 질문에 대한 해석 전체</strong>
      <p>{chars>0 && `${chars.toLocaleString()}자 · 약 ${minutes}분. `}궁금한 제목을 골라 읽을 수 있습니다. 결제 전에 아래의 포함 내용과 결제 조건을 확인하세요.</p>
    </div>
  </section>;
}
