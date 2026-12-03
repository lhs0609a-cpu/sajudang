"use client";
import type {PaidSignature} from '@shared/chart';

export type SignatureFit='close'|'part'|'different'|null;
export default function PaidSignatureReading({data,question,fit,onFit}:{data:PaidSignature;question:string;fit:SignatureFit;onFit:(value:SignatureFit)=>void}){
 return <article className="signature-reading" data-signature-reading>
  <p className="workbench-kicker">나의 핵심 풀이 · 강점과 반복의 연결</p>
  <h2>{data.title}</h2>
  <p className="signature-intro">이런 흐름이 내 경험에도 있는지 떠올리며 읽어보세요.</p>
  <p className="signature-loop">{data.loop}</p>
  <details className="signature-gift"><summary>이 패턴 안에서 살려야 할 강점</summary><p>{data.gift}</p></details>
  <div className="signature-turn" data-signature-turn hidden={fit==='different'}><span className="workbench-kicker">바꿀 지점은 여기입니다</span><h3>강점을 버리지 않고, 반복을 끊는 방법</h3><p>{data.turn}</p></div>
  <fieldset className="signature-fit"><legend>내 경험과 얼마나 가까운가요? · 선택</legend><div>{([['close','가까워요'],['part','일부만 맞아요'],['different','다르게 느껴져요']] as const).map(([value,label])=><label key={value}><input type="radio" name="signature-fit" value={value} checked={fit===value} onChange={()=>onFit(value)}/>{label}</label>)}</div></fieldset>
  <div aria-live="polite" data-signature-response={fit??'unanswered'}>
   {fit==='different'?<section className="signature-alternative"><h3>이 설명을 내 성향으로 확정하지 않겠습니다</h3><p>{data.exception}:</p><p>{data.alternative}</p><p>아래 판단표에서는 이 성향 설명과 별개로 실제 확인한 조건만 사용합니다.</p></section>:<>
    {fit==='part'&&<p>일치한 장면에만 적용하세요. 맞지 않은 경험까지 같은 원인으로 묶지 않습니다.</p>}
    {fit==='close'&&<p>공감되는 부분은 활용하되, 이 답만으로 사주 해석이 입증되는 것은 아닙니다. 다음 선택은 실제 조건과 함께 보세요.</p>}
    <section className="signature-application"><p className="workbench-kicker">지금 고른 고민에 적용하면</p><h3>{question}</h3><p>{data.application}</p><details><summary>같은 성향이어도 내 배치가 바꾸는 조건</summary><p>{data.placement}</p></details></section>
    <details><summary>이 조언을 그대로 적용하면 안 되는 경우</summary><p>{data.exception}:</p><p>{data.alternative}</p></details>
   </>}
  </div>
  <details><summary>왜 나에게 이 두 성향을 먼저 읽었나요?</summary><p>{data.basis}</p><ul>{data.pair.map((g,i)=><li key={g}>{g} · {data.pair_labels[i]}</li>)}</ul>{data.proofs.map(row=><p key={row.group}>{row.text}</p>)}{data.ties.length>1&&<p>같은 우선순위의 후보: {data.ties.join(' · ')}. 이 조합만이 유일한 설명은 아닙니다.</p>}<p>{data.scope}</p></details>
 </article>;
}
