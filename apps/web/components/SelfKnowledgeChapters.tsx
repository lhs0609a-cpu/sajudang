"use client";
import type {Reading,RecordValue} from './SelfKnowledgeReading';
import IntegratedSelfKnowledgeChapters from './IntegratedSelfKnowledgeChapters';
export const SELF_CHAPTERS=[['free-analysis','중요하게 여기는 것'],['free-loop','반복하는 반응'],['free-perspective','관계 속의 나'],['free-strength','강점과 부담'],['free-mbti','MBTI와 비교'],['free-period','시기와 나']] as const;
export default function SelfKnowledgeChapters({reading,value}:{reading:Reading;value:RecordValue}){
 if(reading.narrative)return <IntegratedSelfKnowledgeChapters reading={reading} value={value}/>;
 const rejected=value.answer==='no'||value.choice==='neither';
 const choice=(value.answer==='yes'||value.answer==='sometimes')&&value.choice&&value.choice!=='neither'?value.choice:undefined;
 const selected=choice?reading.story?.[choice]:undefined;
 const reason=reading.depth.options.find(o=>o.id===choice);
 const mbti=reading.mbti;
 const sections=[['free-loop','02 · 내가 반복하는 반응','loop',3],['free-perspective','03 · 관계에서 달라지는 나','relationship',2],['free-strength','04 · 강점이 부담이 되는 지점','strength',0]] as const;
 return <div className="self-whole-story" data-whole-self data-story-choice={rejected?'rejected':choice||'compare'}>
  <section id="free-analysis" tabIndex={-1} className="self-story-chapter" data-story-section="value">
   <p className="conversion-kicker">01 · 속으로 중요하게 여기는 것</p>
   <h2>{rejected?'앞선 설명보다 내가 직접 확인한 마음':'내가 지키고 싶은 것은 무엇일까요?'}</h2>
   {rejected?<p>앞서 제안한 가치와 동기는 내 결론에서 제외합니다. 비슷한 행동을 하더라도 다른 마음일 수 있다는 답을 아래 장에서도 유지합니다.</p>:<><p className="self-story-lead">{reading.value}</p><p>{reading.outer}</p><p>{reason?reason.text:reading.inner}</p><h3>{reading.angle}</h3>{!!reading.inputs?.length&&<p className="self-disclosed-context">직접 알려준 상황 · {reading.inputs.join(' · ')}</p>}<p>{reading.reflection}</p></>}
  </section>
  {sections.map(([id,title,key,axis])=><section key={id} id={id} tabIndex={-1} className="self-story-chapter" data-story-section={key}>
   <p className="conversion-kicker">{title}</p>
   {rejected?<><h2>{key==='loop'?'반복하는 반응도 새로 확인합니다':key==='relationship'?'관계에서도 같은 해석을 강요하지 않습니다':'내 강점을 앞선 설명에 맞추지 않습니다'}</h2><p>{key==='loop'?'앞의 행동이 다르다고 답했으므로, 그 행동에서 이어진 반복 방식도 내 특성으로 남기지 않습니다. 내가 자주 하는 반응을 직접 적을 수 있습니다.':key==='relationship'?'타인이 나를 어떻게 보는지도 아직 확인하지 않았습니다. 내가 다르다고 답한 해석으로 주변의 평가까지 대신 정하지 않습니다.':'나와 맞지 않은 행동을 강점이나 약점으로 다시 포장하지 않습니다. 편하게 잘하는 것과 애써야 가능한 것을 나의 말로 구분할 수 있습니다.'}</p></>:
    <><h2>{key==='loop'?'처음의 마음이 다음 반응으로 이어지는 방식':key==='relationship'?'남에게 보이는 나와, 내 안의 이유':'같은 힘이 나를 돕는 때와 지치게 하는 때'}</h2>
    {selected?<p className="self-story-reading">{selected[key]}</p>:reading.depth.options.map(o=><div className="self-story-possibility" key={o.id}><h3>“{o.label}”가 가깝다면</h3><p>{reading.story?.[o.id]?.[key]}</p></div>)}
    {mbti&&<aside className="self-mbti-connection"><h3>{mbti.type}라고 보는 나와 함께 읽으면</h3><p>{mbti.axes[axis].text}</p><p>{mbti.axes[axis].question}</p></aside>}
    </>}
  </section>)}
  <section id="free-mbti" tabIndex={-1} className="self-story-chapter" data-story-section="mbti">
   <p className="conversion-kicker">05 · 내가 아는 나와 비교</p><h2>{mbti?mbti.type+'와 사주, 닮은 점만큼 차이도 읽습니다':'MBTI를 알면 다른 단서와 함께 읽을 수 있습니다'}</h2>
   {mbti?<><p>{rejected?'입력한 '+mbti.type+'는 본인이 선택한 정보로 남습니다. 다르다고 답한 사주 해석을 이 유형의 특징이라고 되살리지는 않습니다.':mbti.bridge}</p><h3>{mbti.axes[1].title}</h3><p>{mbti.axes[1].text}</p><p>{mbti.axes[1].question}</p><p>{rejected?'유형 설명에도 맞지 않는 부분이 있으면 받아들이지 않아도 됩니다.':reason?'내가 고른 이유는 “'+reason.label+'”입니다. 이 모습이 편할 때도 같은지, 기대나 평가를 받을 때만 강해지는지 비교하면 유형 이름보다 구체적인 내 차이가 보입니다.':'유형과 닮지 않는 모습이 있다면, 편할 때의 나와 역할을 맡았을 때의 나가 다른지도 살펴볼 수 있습니다.'}</p></>:<p>위에서 알고 있는 유형을 선택하면 사고를 정리하는 방식, 정보를 보는 기준, 사람과 판단, 계획과 여유를 각 장에서 함께 비교합니다. 모르면 지금 읽은 해석과 직접 고른 답만으로 이어갈 수 있습니다.</p>}
  </section>
  <section id="free-period" tabIndex={-1} className="self-story-chapter" data-story-section="period">
   <p className="conversion-kicker">06 · 시기와 나</p><h2>원래 편한 나와, 지금 더 신경 쓰는 나는 같을까요?</h2>
   <p>{value.context==='recent'?'요즘에만 이 모습이 더 가깝다고 답했습니다. 타고난 성격으로 굳히기보다 예전과 지금의 내 반응을 비교하는 것이 먼저입니다.':rejected?'성향 해석에 다르다고 답한 사실은 시기 해석으로 바뀌지 않습니다. 아래는 계산한 시기별로 제안하는 별도의 성찰 주제입니다.':'시기가 바뀌면 실제 성격도 바뀌었다고 단정하지 않습니다. 계산한 시기에서 제안하는 주제와 지금 내가 신경 쓰는 것이 같은지 비교합니다.'}</p>
   {reading.periods?.map(p=><div key={p.id}><p className="conversion-kicker">{p.label} · {p.span}</p><h3>{p.title}</h3><p>{p.text}</p><small>계산한 글자: {p.gz}</small></div>)}
   {selected&&<p className="self-period-personal">지금 내게 남은 질문은 “{selected.question}”입니다. 시기 설명이 이 질문과 연결되는지 살펴보고, 실제 경험과 맞지 않으면 시기 탓으로 결론내리지 않습니다.</p>}
  </section>
 </div>;
}
