"use client";
import type {Reading,RecordValue,NarrativeKey} from './SelfKnowledgeReading';
import PersonalReadingMap from './PersonalReadingMap';
import {recognitionResult} from '@/lib/self-recognition';
const SECTIONS:[string,string,NarrativeKey][]=[['free-analysis','01 · 내가 지키고 싶은 마음','value'],['free-loop','02 · 같은 선택으로 돌아가는 이유','loop'],['free-perspective','03 · 관계에서 생기는 오해','relationship'],['free-strength','04 · 나를 돕는 힘과 소모시키는 기준','strength'],['free-mbti','05 · 내가 아는 성향과 실제 반응','mbti']];
export default function IntegratedSelfKnowledgeChapters({reading,value}:{reading:Reading;value:RecordValue}){
 const rejected=value.answer==='no'||value.choice==='neither';
 const choice=(value.answer==='yes'||value.answer==='sometimes')&&(value.choice==='a'||value.choice==='b')?value.choice:undefined;
 const story=choice?reading.story?.[choice]:undefined,n=reading.narrative!;
 const reason=reading.depth.options.find(o=>o.id===choice);
 const scope=value.answer==='sometimes'&&value.context?n.scope[value.context]:undefined;
 const observed=recognitionResult(reading,value);
 return <div className="self-whole-story" data-whole-self data-integrated-self={n.version} data-story-choice={rejected?'rejected':choice||'compare'}>
  <PersonalReadingMap reading={reading} value={value}/>
  {SECTIONS.map(([id,label,key])=><section key={id} id={id} tabIndex={-1} className="self-story-chapter" data-story-section={key}>
   <p className="conversion-kicker">{label}</p>
   <h2>{rejected?'이 부분도 내 답을 기준으로 다시 읽습니다':n.titles[key]}</h2>
   {rejected?<p>{key==='value'?'행동이 다르거나 제시된 이유가 맞지 않는다는 답을 반영해 앞선 동기를 내 설명에서 제외합니다. 비슷한 행동을 하는 사람끼리도 지키려는 마음은 다를 수 있습니다.':key==='loop'?'앞에서 제안한 이유가 맞지 않으므로 그 이유로 설명한 반복도 보류합니다. 다른 모습까지 억지로 같은 성향에 맞추지 않습니다.':key==='relationship'?'내 마음을 잘못 읽었다면 주변이 나를 어떻게 보는지에 대한 설명도 그대로 적용할 수 없습니다. 실제 관계에서 확인한 경험이 우선입니다.':key==='strength'?'앞선 해석에 동의하지 않았다는 사실을 새로운 강점이나 약점의 증거로 사용하지 않습니다. 자연스럽게 잘하는 것과 애써서 유지하는 것은 내 경험으로 구분할 수 있습니다.':'입력한 MBTI는 내가 알려준 정보로 남지만, 그것을 이용해 맞지 않는 사주 해석을 다시 맞다고 주장하지 않습니다.'}</p>:
    <>
     {choice?<>
       <p className="self-story-reading">{(observed?.chapters[key]??n.branches[choice][key])[0]}</p>
       <details className="reading-evidence self-chapter-depth"><summary>이 해석의 이유와 내 상황에 적용하기 · 무료</summary>{(observed?.chapters[key]??n.branches[choice][key]).slice(1).map((p,i)=><p key={i}>{p}</p>)}</details>
     </>:<>
      {reading.depth.options.map(o=><div className="self-story-possibility" key={o.id}><h3>“{o.label}”가 가깝다면</h3><p>{n.branches[o.id][key][0]}</p>{n.branches[o.id][key].length>1 && <details className="reading-evidence"><summary>이쪽이 내 경험에 가깝다면</summary>{n.branches[o.id][key].slice(1).map((paragraph,index)=><p key={index}>{paragraph}</p>)}</details>}</div>)}
     </>}
     {key==='value'&&!!reading.inputs?.length&&<p className="self-disclosed-context">직접 알려준 상황 · {reading.inputs.join(' · ')}</p>}
     {key==='value'&&!!n.disclosures?.length&&<aside className="self-disclosed-reading"><h3>직접 알려준 고민까지 연결하면</h3>{n.disclosures.map(d=><div key={d.slot}><h4>{d.label}</h4><p>{d.text}</p></div>)}</aside>}
     {key==='relationship'&&scope&&<aside className="self-context-reading"><h3>내가 말한 상황 안에서 읽으면</h3><p>{scope}</p></aside>}
     {key==='mbti'&&reason&&<p className="self-confirmed-summary">이번 해석에 반영한 내 답 · {reason.label}{value.answer==='sometimes'?' · 상황에 따라 다른 모습':''}</p>}
    </>}
  </section>)}
  <section id="free-period" tabIndex={-1} className="self-story-chapter" data-story-section="period">
   <p className="conversion-kicker">06 · 시간에 따라 다시 읽는 나</p><h2>올해의 관심, 익숙해진 기준, 앞으로 남길 기준</h2>
   {rejected&&<p>성향 해석에 다르다고 답한 사실은 시기 해석으로 바뀌지 않습니다. 아래는 별도로 계산한 시기의 성찰 주제입니다.</p>}
   {value.context==='recent'&&<p>{n.scope.recent}</p>}
   {reading.periods?.map(p=><div key={p.id} className="self-period-reading"><p className="conversion-kicker">{p.label} · {p.span}</p><h3>{p.title}</h3>{(p.paragraphs||[p.text]).map((text,i)=><p key={i}>{text}</p>)}<small>계산한 글자: {p.gz}</small></div>)}
   {story&&!rejected&&<p className="self-period-personal">지금 내게 남은 질문은 “{observed?.question??story.question}”입니다. 시기가 바뀌었다는 이유만으로 답이 정해지지는 않습니다. 앞에서 고른 이유와 실제 경험을 기준으로, 익숙한 선택이 지금도 나에게 맞는지 이어서 읽습니다.</p>}
  </section>
 </div>;
}
