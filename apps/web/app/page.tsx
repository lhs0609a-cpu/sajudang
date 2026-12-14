"use client";

/** @screen a1 a2 a3 a4 a4b a5 a5b a6 a7 */

import ReadingSymbols from "@/components/ReadingSymbols";
import { Suspense, useEffect, useState } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import Shell from "@/components/Shell";
import EntryArt, { ENTRY_QUESTIONS } from "@/components/EntryArt";
import { ConcernArtwork } from "@/components/ConcernArtwork";
import { track } from "@/lib/track";
import { birthMessageFrom, birthProblem, daysInMonth, YEAR_MIN, YEAR_MAX } from "@/lib/birth";
import { needsGuardian } from "@/lib/biz";
import Scene from "@/components/scene/Scene";
import { Narration, Progress } from "@/components/Narration";
import { CalcPanel, ManseTable, Pillars } from "@/components/Chart";
import SajuRank from "@/components/SajuRank";
import MemberBirthPicker from "@/components/MemberBirthPicker";
import CounselorPicker from "@/components/CounselorPicker";
import CounselorGuide from "@/components/CounselorGuide";
import readingQuestions from "../../../seed/reading-questions.json";
import consultationTopics from "../../../seed/consultation-topics.json";
import LongPortrait from "@/components/LongPortrait";
import SituationAsk from "@/components/SituationAsk";
import type {TopicAskSpec} from "@/components/TopicAsk";
import { api, ApiError } from "@/lib/api";
import { LENSES, LENS_BY_ID } from "@/lib/lenses";
import { COUNSELOR_GUIDES } from "@/lib/counselor-guide";
import { characterConcerns } from '@/lib/character-topic';
import { CONCERNS, useSession, useCharacterSession } from "@/lib/store";

import { topicAnswers } from "@/lib/topic-answers";
import JournalTeaser from "@/components/JournalTeaser";
import { rememberJournalConcern, takeJournalConcern } from "@/lib/journal-hint";


type Step = "a1" | "a2" | "a3" | "a4" | "a4b" | "a5" | "a5b" | "a6" | "a7";

const AXIS4 = [
  "INTJ", "INTP", "ENTJ", "ENTP", "INFJ", "INFP", "ENFJ", "ENFP",
  "ISTJ", "ISFJ", "ESTJ", "ESFJ", "ISTP", "ISFP", "ESTP", "ESFP",
];

const CITY_GROUPS: [string, string[]][] = [
  ["서울", ["서울"]],
  ["경기·인천", ["인천", "수원"]],
  ["강원", ["춘천", "강릉"]],
  ["충청·세종", ["대전", "청주"]],
  ["전라", ["전주", "광주", "목포"]],
  ["경북", ["대구", "안동", "포항"]],
  ["경남·부산·울산", ["부산", "울산", "창원"]],
  ["제주", ["제주"]],
];

const ORDER: Step[] = ["a1", "a5", "a5b", "a3", "a4", "a4b", "a6", "a7", "a2"];
const STEPS: Step[] = ORDER;

const PROGRESS_TOTAL = 3;

function EntryInner() {
  const router = useRouter();
  const params = useSearchParams();
  const s = useCharacterSession();
  // 관리자 레일이 ?step=a5 로 바로 건너뛸 수 있게 한다
  const asked = params.get("step") as Step | null;
  const requestedNext = params.get("next");
  const [step, setStep] = useState<Step>(
    asked && STEPS.includes(asked) ? asked : "a1");

  const [trail, setTrail] = useState<Step[]>([]);

  useEffect(() => {
    if (asked && STEPS.includes(asked)) {
      setStep(asked);
    } else if (!asked) {
      setStep("a1");
      setTrail([]);
    }
  }, [asked]);

  // 읽을거리에서 건너온 고민 (docs/15 §7) — 적어 두었다가 고르는 자리(a5)에서
  // **짚어만** 둡니다. 넘기지는 않습니다. 고르는 것은 손님이오.
  const journalConcern = params.get("concern");
  useEffect(() => { rememberJournalConcern(journalConcern); }, [journalConcern]);
  useEffect(() => {
    if (step !== "a5" || s.concernSet) return;
    const hint = CONCERNS.find((c) => c.id === takeJournalConcern())?.id;
    if (hint && characterConcerns(s.cur).includes(hint)) s.set({ concern: hint, concernSet: true });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [step]);

  const go = (next: Step) => {
    setTrail((t) => [...t, step]);

    router.push("/?step=" + next + (requestedNext?'&next='+encodeURIComponent(requestedNext):''), { scroll: false });
  };
  const back = trail.length
    ? () => {
        setTrail((t) => t.slice(0, -1));
        router.back();
      }
    : step === "a1" ? undefined : () => {
      const previous: Step = step === "a7" ? (s.chartId ? "a4" : "a3")
      : step === "a6" || step === "a4b" || step === "a2" ? "a4"
      : step === "a4" ? "a3"
      : step === "a3" ? "a5b" : step === "a5b" ? "a5" : "a1";
      setStep(previous);
      router.replace("/?step=" + previous, {scroll:false});
    };
  const [busy, setBusy] = useState(false);

  const [error, setError] = useState<string | null>(null);
  const [topicSpec,setTopicSpec]=useState<TopicAskSpec|null>(null);
  const [topicError,setTopicError]=useState<string|null>(null);
  const [topicRetry,setTopicRetry]=useState(0);

  useEffect(()=>{
    if(step!=="a5b")return;
    if(!characterConcerns(s.cur).includes(s.concern)){router.replace('/?step=a5');return;}
    let alive=true;setTopicSpec(null);setTopicError(null);
    api.topicSpec(s.concern,s.cur).then(spec=>{if(alive)setTopicSpec(spec);}).catch(e=>{if(alive)setTopicError(e instanceof ApiError?e.message:"세부 질문을 불러오지 못했어요.");});
    return()=>{alive=false;};
  },[step,s.concern,s.cur,topicRetry]);

  // 화면 이름이 곧 step 입니다. 어디서 나가는지 이걸로 셉니다.

  const lens = LENS_BY_ID[s.cur] ?? LENS_BY_ID.pungun;
  const guide = COUNSELOR_GUIDES[lens.id];

  const buildChart = async () => {

    const { year, month, day } = s;
    if (year === null || month === null || day === null) {
      setError("날을 다 적어야 계산한 사주를 세워요.");
      return;
    }
    // ★ 만 14세 미만은 법정대리인 동의 없이 개인정보를 못 받습니다
    //   (개인정보보호법 제22조의2). 나이를 **또 묻지 않습니다** —
    //   생년월일은 사주를 보려고 이미 받았습니다. 한 번 받은 것으로
    //   셈할 수 있는 걸 다시 물으면 그 자리에서 나갑니다.
    if (needsGuardian(year, month, day)) {
      setError(
        "만 열네 살이 안 됐어요. 그 나이에는 부모님 동의가 있어야 "
        + "생년월일을 받을 수 있어요 — 법이 그래요. 어른과 함께 와 주세요."
      );
      return;
    }
    setBusy(true);
    setError(null);
    try {
      const res = await api.chart({
        year, month, day,
        hour: s.hourKnown ? s.hour : null,
        minute: s.hourKnown ? s.minute : null,
        hour_known: s.hourKnown,
        sex: s.sex, birth_city: s.city,
      });
      const draft = useSession.getState().topicPick;
      s.set({ chartId: res.chart_id, features: res.features,
              ...(draft && !draft.chartId && draft.concern===s.concern && draft.lensId===s.cur
                ? {topicPick:{...draft,chartId:res.chart_id}} : {}),
              rarity: res.rarity ?? null,
              divergence: res.divergence ?? null });
    } catch (e) {
      // 서버가 거절한 이유를 이 집의 말로 옮깁니다. 영어 원문이 뜨면
      // 그 순간 몰입이 깨지고, 무엇을 고쳐야 하는지도 모릅니다.
      const raw = e instanceof ApiError ? e.message : "";
      setError(e instanceof ApiError && e.status < 500
        ? (birthMessageFrom(raw) ?? raw)
        : "계산 서버에 연결하지 못했어요. 입력은 그대로 남아 있으니 잠시 후 다시 계산해 주세요.");
    } finally {
      setBusy(false);
    }
  };

  useEffect(() => {
    if (step !== "a6" || s.features || busy || error) return;
    // 잘못 적힌 채로 서버를 부르지 않습니다. a3 이 막지만, 관리자 레일이나
    // 주소로 바로 들어오는 길이 있어 여기서도 한 번 봅니다.
    const bad = birthProblem(s.year, s.month, s.day);
    if (bad) { setError(bad); return; }
    void buildChart();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [step]);

  useEffect(() => {
    if (step === "a6" && s.features) {
      track("chart_completed", "a6");
      router.replace(s.concernSet && characterConcerns(s.cur).includes(s.concern) ? '/?step=a7' : '/?step=a5',{scroll:false});
    }
  }, [step, s.features]);

  useEffect(()=>{
    if(step==="a7" && s.chartId && !characterConcerns(s.cur).includes(s.concern)) router.replace("/?step=a5");
  },[step,s.chartId,s.cur,s.concern,router]);

  if (step === "a2") {
    return <Shell screen="a2" title="별칭 · 선택" onBack={back}>
      {/* editorial95:a2 */}
      <p className="entry-eyebrow">당신의 이야기에 붙일 이름</p>
      <p className="conversion-lead">누구에게도 말 못 한 고민이라면, <b>편한 별명</b>으로 시작해도 좋아요.</p>
      <p className="entry-input-note">별칭 1개를 최대 12글자로 적어 보세요. 비워도 괜찮아요.</p>
      <p className="entry-input-note">근거 · 별칭은 풀이의 호칭에만 써요. 생년월일이나 계산된 글자를 바꾸지 않아요.</p>
      <EntryArt scene="desk" caption="입력한 이름으로 남기는 이야기" priority />
      <p className="entry-eyebrow">선택 입력</p>
      <h1 className="conversion-title">어떻게 부르면<br/>될까요?</h1>
      <p className="conversion-lead">별명도 좋아요. 비워두어도 해석은 같아요.</p>
      <label htmlFor="entry-alias">별칭 · 최대 12글자</label>
      <input id="entry-alias" className="fld" maxLength={12} placeholder="듣고 싶은 이름" value={s.name} onChange={e => s.set({name:e.target.value,hookReview:null})} />
      <button className="btn mt" onClick={() => go("a4")}>이 이름으로 이어가기</button>
      <button className="btn gh" onClick={() => {s.set({name:"",hookReview:null});go("a4");}}>별칭 없이 이어가기</button>
          <p className="entry-footnote">이름을 남길지 고른 뒤 「태어난 시간」으로 돌아가요. 실명은 필요 없어요.</p>
      </Shell>;
  }
  if (step === "a1" || step === "a3") {
    const today = new Date();
    const lastYear = Math.min(YEAR_MAX, today.getFullYear());
    const lastMonth = s.year === today.getFullYear() ? today.getMonth() + 1 : 12;
    const lastDay = s.year !== null && s.month !== null ? Math.min(
      daysInMonth(s.year, s.month),
      s.year === today.getFullYear() && s.month === today.getMonth() + 1 ? today.getDate() : 31,
    ) : 31;
    const changeDate = (key: 'year'|'month'|'day', value: string) => {
      const next = {year:s.year,month:s.month,day:s.day,[key]:value ? Number(value) : null};
      if (key === 'year' && next.year === today.getFullYear() && next.month !== null && next.month > today.getMonth()+1) next.month = null;
      const limit = next.year !== null && next.month !== null ? Math.min(daysInMonth(next.year,next.month),
        next.year === today.getFullYear() && next.month === today.getMonth()+1 ? today.getDate() : 31) : 0;
      if (next.day !== null && next.day > limit) next.day = null;
      s.set({...next,features:null,chartId:null});setError(null);
    };
    const filled = s.year !== null && s.month !== null && s.day !== null;
    const bad = filled ? birthProblem(s.year,s.month,s.day) : null;
    const minor = filled && !bad && needsGuardian(s.year!,s.month!,s.day!);
    return <Shell screen="a3" title="사주 입력" bare={step==="a1"} onBack={step==="a1"?undefined:back}>
      <div className="salon-arrival">
        <div className="salon-portrait">
          <img src="/images/salon/hosts.webp" width="1536" height="1024" fetchPriority="high" alt="한옥 상담실에서 사주 명식을 펼쳐 보는 두 상담자"/>
          <h1 data-voice-fixed>사주당<br/>사주 상담</h1>
        </div>
        <section className="salon-form" data-voice-fixed>
          <h2>누구의 사주를 볼까요?</h2>

      <MemberBirthPicker/>
      <form onSubmit={e => {e.preventDefault();if(filled && !bad && !minor && s.sexSet){
        if(step==="a1")s.beginReading();
        go("a4");
      }}}>
        <label htmlFor="birth-name">상담자가 불러줄 이름 또는 별명</label>
        <input id="birth-name" className="fld" placeholder="이름 또는 별명 (선택)" autoComplete="nickname" maxLength={12} value={s.name} onChange={e=>s.set({name:e.target.value,hookReview:null})}/>
        <label htmlFor="birth-mbti">MBTI <small>선택</small></label>
        <select id="birth-mbti" className="fld" value={s.axis4??""} onChange={e=>s.set({axis4:e.target.value||null,hookReview:null})}>
          <option value="">모름 · 선택하지 않음</option>
          {AXIS4.map(type=><option key={type} value={type}>{type}</option>)}
        </select>
        <p>양력 생년월일 · <a href="https://astro.kasi.re.kr/" target="_blank" rel="noopener noreferrer">음력 생일 변환</a></p>
        <div className="f3">
          {(['year','month','day'] as const).map(key => {
            const label = key==='year'?'태어난 해':key==='month'?'월':'일';
            const values = key==='year' ? Array.from({length:lastYear-YEAR_MIN+1},(_,i)=>lastYear-i)
              : Array.from({length:key==='month'?lastMonth:lastDay},(_,i)=>i+1);
            return <div key={key}><label htmlFor={`birth-${key}`}>{label}</label>
              <select id={`birth-${key}`} className="fld" aria-invalid={!!bad} aria-describedby={bad?'birth-error':undefined}
                disabled={key==='day' && (s.year===null || s.month===null)}
                value={s[key]!==null && values.includes(s[key]!) ? s[key]! : ''} onChange={e=>changeDate(key,e.target.value)}>
                <option value="">{key==='year'?'연도 선택':`${label} 선택`}</option>
                {values.map(value=><option key={value} value={value}>{value}{key==='year'?'년':key==='month'?'월':'일'}</option>)}
              </select></div>;
          })}
        </div>
        {bad && <p className="warn" id="birth-error" role="alert">{bad}</p>}
        {minor && <p className="warn" role="alert">만 14세 미만은 보호자 동의 절차가 필요해 현재 서비스를 이용할 수 없어요.</p>}
        <fieldset className="entry-fieldset"><legend>성별</legend><div className="og c2">
          {([['F','여성'],['M','남성']] as const).map(([value,label]) => <button type="button" key={value} className={`op ${s.sexSet && s.sex===value?'on':''}`} aria-pressed={s.sexSet && s.sex===value} onClick={() => s.set({sex:value,sexSet:true,features:null,chartId:null})}>{label}</button>)}
        </div></fieldset>
        <label htmlFor="birth-city">태어난 지역</label>
        <small>국내 출생지만 지원합니다.</small>
        <select id="birth-city" className="fld" value={s.city} onChange={e => s.set({city:e.target.value,features:null,chartId:null})}>
          {CITY_GROUPS.map(([g,cs]) => <optgroup key={g} label={g}>{cs.map(c => <option key={c} value={c}>{c}</option>)}</optgroup>)}
        </select>
        <button type="submit" className="btn mt" disabled={!filled || !!bad || !!minor || !s.sexSet}>다음 · 태어난 시간</button>
        {(!filled || !s.sexSet) && <p className="entry-input-note" role="status">{!filled ? "태어난 해·월·일을 모두 골라주세요." : "여성·남성 중 하나를 선택해 주세요."}</p>}
      </form>
      <a className="privacy-link" href="/legal">개인정보 처리 안내</a>
        </section>
        {step==="a1"&&<JournalTeaser/>}
      </div>
      </Shell>;
  }
  if (step === "a4") {
    return <Shell screen="a4" title="태어난 시간" onBack={back}>
      <section className="birth-time-card"><h1 className="conversion-title">태어난 시간을 아시나요?</h1>
      <p>{s.name||'입력한 사주'} · {s.year}년 {s.month}월 {s.day}일 · {s.city}</p>
      <label className="time-choice"><input type="checkbox" checked={!s.hourKnown} onChange={e=>s.set({hourKnown:!e.target.checked,hour:null,minute:0,features:null,chartId:null})}/> 태어난 시간 모름</label>
      {s.hourKnown&&<div className="entry-time-fields">
        <label>시 · 0–23<input className="fld" id="birth-hour" type="number" min={0} max={23} value={s.hour??''} onChange={e=>s.set({hour:e.target.value===''?null:Number(e.target.value),features:null,chartId:null})}/></label>
        <label>분 · 0–59<input className="fld" id="birth-minute" type="number" min={0} max={59} value={s.minute} onChange={e=>s.set({minute:Number(e.target.value),features:null,chartId:null})}/></label>
      </div>}
      <button className="btn mt" disabled={s.hourKnown && (s.hour===null || !Number.isInteger(s.hour) || s.hour<0 || s.hour>23 || !Number.isInteger(s.minute) || s.minute<0 || s.minute>59)} onClick={()=>go("a6")}>{s.concernSet?"첫 풀이 보기":"다음 · 상담자 선택"}</button>
      <details className="input-option"><summary>선택 정보</summary>
        <button className="btn gh" onClick={()=>go("a4b")}>성향 유형 추가</button>
        <button className="btn gh" onClick={()=>go("a2")}>별명 수정</button>
      </details></section>
      </Shell>;
  }
  if (step === "a4b") {
    return <Shell screen="a4b" title="성향 비교 · 선택" onBack={back}>
      <h1 className="conversion-title">나의 성향 유형</h1>
      <p className="conversion-lead">알고 있는 MBTI를 고르면 사주 풀이와 함께 비교해 드려요.</p>
      <button className="btn gh entry-skip" onClick={() => {s.set({axis4:null,hookReview:null});go("a6");}}>잘 모르겠습니다 · 사주만으로 보기</button>
      <div className="entry-axis-grid" role="group" aria-label="MBTI 유형 선택 · 선택 사항">{AXIS4.map(t => <button key={t} className={`op ${s.axis4===t?'on':''}`} aria-pressed={s.axis4===t} onClick={() => s.set({axis4:t,hookReview:null})}>{t}</button>)}</div>
      <button className="btn mt" disabled={!s.axis4} onClick={() => go("a6")}>선택한 성향으로 무료 해석 보기</button>
      </Shell>;
  }
  const selectedTopic=consultationTopics.find(t=>t.lens===s.cur && t.concern===s.concern && "detail_"+t.id===s.topicPick?.choice);
  const topicCard=(t:typeof consultationTopics[number])=><button type="button" className="entry-concern" key={t.id} onClick={()=>{
    const concern=CONCERNS.find(c=>c.id===t.concern)!.id;
    s.set({cur:t.lens,concern,concernSet:true,hookReview:null,
      topicPick:{chartId:s.chartId,lensId:t.lens,concern,choice:"detail_"+t.id}});
    go("a5b");
  }}>
    <span className="entry-concern-image"><img src={`/images/topics/${t.id}.webp`} alt="" width={420} height={420} loading="lazy"/></span>
    <span className="entry-concern-text"><b>{t.label}</b><span>{LENSES.find(l=>l.id===t.lens)?.name} · {t.question}</span></span>
  </button>;
  if (step === "a5") {
    return <Shell screen="a5" title="지금의 고민" onBack={back}>
      <h1 className="conversion-title">누구에게 물어볼까요?</h1>
      {s.chartId&&<p>{s.name||'내 사주'} · 양력 {s.year}.{s.month}.{s.day} · {s.hourKnown?'출생 시간 입력':'시간 미상'}</p>}
      <CounselorPicker selected={lens.id} choose={id=>{if(id!==lens.id)s.set({cur:id,concernSet:false,topicPick:null,hookReview:null});}} features={s.features} editBirth={()=>go("a3")}/>
      <article className="entry-counselor-profile" aria-live="polite">
        <img src={`/char/${lens.id}/bust.webp`} alt={lens.name+' 초상'} width={120} height={152}/>
        <div><p className="counselor-specialty">{guide.title}</p><h2>{lens.name}</h2></div>
        <CounselorGuide lensId={lens.id}/>
      </article>
      <h2>{lens.name}에게 물어볼 수 있는 고민</h2>
      <div className="entry-concern-grid" role="group" aria-label="지금 가장 마음에 걸리는 고민 하나 선택">
        {consultationTopics.filter(t=>t.lens===s.cur).map(topicCard)}
        {CONCERNS.filter(c => characterConcerns(s.cur).includes(c.id)).map(c => <button type="button" key={c.id} className={`entry-concern ${s.concernSet && s.concern===c.id?'selected':''}`} aria-pressed={s.concernSet && s.concern===c.id}
          onClick={() => {
            s.set({concern:c.id,concernSet:true,topicPick:s.concern===c.id&&!selectedTopic?s.topicPick:null,hookReview:null});
            go("a5b");
          }}>
          <span className="entry-concern-image"><ConcernArtwork concern={c.id}/><span className="entry-concern-check" aria-hidden="true">{s.concernSet && s.concern===c.id?'✓':'↗'}</span></span>
          <span className="entry-concern-text"><b>{c.label}</b><span>{(readingQuestions[`${lens.id}:${c.id}` as keyof typeof readingQuestions] ?? readingQuestions[c.id as keyof typeof readingQuestions])?.[0] ?? ENTRY_QUESTIONS[c.id].question}</span></span>
        </button>)}
      </div>
      <details className="entry-faq"><summary>분야별 전문 상담 찾기 · 공부, 재테크, 진로, 연애</summary>
        <div className="entry-concern-grid">{consultationTopics.filter(t=>t.lens!==s.cur).map(topicCard)}</div>
      </details>
      <details className="entry-faq"><summary>다른 분야의 상담자 찾기</summary>
        {CONCERNS.filter(c=>!characterConcerns(lens.id).includes(c.id)).map(c=><div key={c.id}><h3>{c.label}</h3>
          {LENSES.filter(l=>l.released&&characterConcerns(l.id).includes(c.id)).map(l=><button key={l.id} className="op" onClick={()=>s.set({cur:l.id,concernSet:false,topicPick:null,hookReview:null})}>{l.name} · {l.specialty}</button>)}</div>)}
      </details>
      </Shell>;
  }
  if(step==="a5b"){
    return <Shell screen="a5b" title="고민의 구체적인 상황" onBack={back}>
      <h1>{lens.name}에게 들려줄 상황</h1>
      {topicError&&<div className="warn" role="alert"><p>{topicError}</p><button className="btn" onClick={()=>setTopicRetry(n=>n+1)}>이 고민의 질문 다시 불러오기</button><button className="btn gh" onClick={()=>go("a5")}>고민 다시 고르기</button></div>}
      {!topicSpec&&!topicError&&<p role="status" className="entry-selection">고민에 맞는 질문을 준비하고 있어요.</p>}
      {topicSpec&&<SituationAsk key={`${s.concern}:${s.cur}:${topicSpec.id}`} questions={readingQuestions[(selectedTopic?.id??`${s.cur}:${s.concern}`) as keyof typeof readingQuestions]??[]} lensId={s.cur} sunSigns={s.features?.sun_signs} specialty={selectedTopic} spec={topicSpec} current={s.topicPick?.concern===s.concern
        ? (s.topicPick.lensId===s.cur?s.topicPick:{choice:s.topicPick.choice,choice2:s.topicPick.choice2,choice3:s.topicPick.choice3})
        : null} onDraft={topic=>{const next={concern:s.concern,lensId:s.cur,chartId:s.chartId,...topic};if(JSON.stringify(s.topicPick)!==JSON.stringify(next))s.set({topicPick:next});}} onSubmit={topic=>{
        s.set({topicPick:{concern:s.concern,lensId:s.cur,chartId:s.chartId,...topic},hookReview:null});
        const safeNext = requestedNext && (/^\/report\/[a-z0-9_-]+(?:\?.*)?$/.test(requestedNext) || /^\/pay(?:\?.*)?$/.test(requestedNext));
        if (s.chartId && safeNext) router.push(requestedNext);
        else go(s.chartId ? "a7" : "a3");
      }} />}
      <button className="btn gh" onClick={()=>{track('situation_skip','a5b');s.set({topicPick:{concern:s.concern,lensId:s.cur,chartId:s.chartId,choice:selectedTopic?'detail_'+selectedTopic.id:''},hookReview:null});if(s.chartId&&requestedNext&&(/^\/report\/[a-z0-9_-]+(?:\?.*)?$/.test(requestedNext)||/^\/pay(?:\?.*)?$/.test(requestedNext)))router.push(requestedNext);else go(s.chartId?'a7':'a3');}}>추가 답변 없이 {s.chartId?'풀이 보기':'생년월일 입력하기'}</button>
      </Shell>;
  }
  if (step === "a6") {
    return <Shell screen="a6" title="나의 사주" onBack={back}>
      {error && <div className="warn" role="alert"><p>{error}</p><button className="btn gh" onClick={() => go("a3")}>입력 정보 수정하기</button><button className="btn gh" disabled={busy} onClick={() => void buildChart()}>다시 계산하기</button></div>}
      {!s.features && !error && <div className="entry-loading" role="status"><span className="entry-loading-orbit" aria-hidden="true">✧</span><h1 className="conversion-title">입력한 이야기를<br/>펼치고 있어요.</h1><p>태어난 정보를 바탕으로 사주를 계산 중이에요.</p></div>}
      {s.features && <>
        <p className="entry-eyebrow"><b>입력한 사주가 준비됐어요</b></p>
        <h1 className="conversion-title">이제, 입력한<br/>{selectedTopic?.label ?? CONCERNS.find(c=>c.id===s.concern)?.label} 이야기를 봐요.</h1>
        <div className="entry-chart"><Pillars f={s.features} /><p className="entry-footnote"><b>태어난 해·달·날·시</b>를 각각 두 글자로 옮긴 거예요.<br/>{s.features.hour_known?"네 기둥, 출생 글자로 봐요.":"시간은 몰라 세 기둥, 여섯 글자로 봐요."}</p></div>
        <p className="entry-personal-promise">{ENTRY_QUESTIONS[s.concern].promise}</p>
        <button className="btn" onClick={() => go("a7")}>내 고민의 무료 해석 읽기 <span aria-hidden="true">↗</span></button>
        <details className="entry-faq"><summary>계산에서 확인할 것</summary>
          <p>직접 입력한 생일을 <b>계산의 출발점</b>으로 삼았어요. 혼자 비교하다 지쳤다면 아래 순서로 확인해요. 한꺼번에 알 필요 없어요.</p>
          <h3>1. 달력과 날짜</h3>
          <p>양력과 음력은 달력의 서로 다른 눈금과 같아요. 같은 생일도 적는 날짜가 달라져요. 입력 화면에서 고른 달력과 연·월·일 3개 칸부터 확인해 주세요.</p>
          <p>음력 생일은 윤달 여부도 함께 봐요. 가족이 기억하는 날짜와 기록이 다르면, 확인한 기록으로 수정한 뒤 다시 계산하세요. 어느 기억이 맞는지 이 풀이로 판단하지 않아요.</p>
          <h3>2. 태어난 시간</h3>
          <p>시간을 알면 해·달·날·시 4개 기둥에 8글자를 놓아요. 시간을 모르면 시를 뺀 3개 기둥, 6글자만 봐요. <b>빈 시각을 12시로 채우지 않아요.</b></p>
          <p>시계처럼 기준이 같아야 비교도 돼요. 분 단위 시각을 알고 있다면 그 기록을 입력하세요. 대략적인 시간만 기억한다면 정확한 분을 만들어 넣지 마세요.</p>
          <h3>3. 태어난 지역</h3>
          <p>지역은 시간 보정을 확인하는 데 써요. 지금 사는 집과 태어난 곳을 혼동하지 않았는지 살펴보세요. 집 주소나 연락처를 더 적을 필요는 없어요.</p>
          <p>같은 날짜라도 경계 시각 가까이에서는 계산 방식에 따라 글자가 달라질 수 있어요. 아래 보정 내역은 영수증처럼 어떤 입력과 기준을 썼는지 되짚는 기록이에요.</p>
          <h3>4. 계산과 해석</h3>
          <p className="src">근거 · 아래 계산한 사주 표와 보정 내역은 출생 정보의 계산 결과예요. 고민과 직접 고른 답은 해석에 더하는 별도 정보예요. 둘을 섞어 생년월일을 바꾸지 않아요.</p>
          <p>글자를 확인하는 일과 삶을 판단하는 일은 달라요. 사주의 설명이 직접 겪은 일과 맞지 않으면 실제 경험을 먼저 봐요. 말 못 한 사정까지 안다고 단정하지 않을게요.</p>
          <h3>5. 틀린 입력을 발견했다면</h3>
          <p>뒤로 돌아가 잘못 적은 정보를 수정하세요. 계산에 실패했다면 오류 안내의 다시 계산하기를 눌러 주세요. 로딩 중에는 같은 버튼을 여러 번 누를 필요 없어요.</p>
          <p>망설이던 질문을 이제 「무료 첫 해석」에서 살펴봐요. 먼저 읽을지 입력을 고칠지 골라 주세요. 입력한 속도로 가요.</p>
        </details>
        <details className="entry-faq"><summary>계산 근거와 보정 내역</summary><ManseTable f={s.features}/><CalcPanel f={s.features}/>
          {s.divergence?.cases?.map((c,i)=><div className="conversion-note" key={i}><p>{c.why}</p><p>{c.ours}<br/>{c.mine}</p><p>다른 계산 방식: {c.theirs}<br/>{c.alt}</p><p>이 서비스는 위의 첫 번째 계산한 사주로 해석해요.</p></div>)}
        </details>
      </>}
    </Shell>;
  }
  const firstTopic=JSON.stringify(s.topicPick?.concern===s.concern && s.topicPick.lensId===s.cur ? topicAnswers(s.topicPick) : null);
  return <Shell screen="a7" title="내 사주" onBack={back}>
    {s.features && <SajuRank f={s.features} />}
    <h2 className="conversion-title">이제 당신의 첫풀이를 시작합니다</h2>
    <div className="entry-counselor-profile"><img src={`/char/${lens.id}/bust.webp`} width={80} height={96} alt={lens.name+' 초상'}/><div><h1>{lens.name}의 사주 미리보기</h1><p>{lens.specialty}</p></div></div>
    {s.chartId&&<p className="entry-selection">{s.name||'내 사주'} · 양력 {s.year}.{s.month}.{s.day} · {s.hourKnown?'시간 포함':'시간 미상'} · {lens.name}의 {selectedTopic?.label ?? CONCERNS.find(c=>c.id===s.concern)?.label} 풀이</p>}

    <ReadingSymbols lens={s.cur} tarot={JSON.parse(firstTopic)?.tarot} sunSigns={s.features?.sun_signs}/>
    {s.chartId&&characterConcerns(s.cur).includes(s.concern)&&<LongPortrait mbti={s.axis4} readerName={s.name} topic={firstTopic} key={[s.chartId,s.cur,s.concern,s.axis4,firstTopic].join(":")} chart={s.chartId} lens={s.cur} concern={s.concern}>    {<button className="btn" onClick={()=>router.push("/pay?step=d1")}>상세 풀이 · 상품과 가격 보기</button>}
    {s.paid && <button className="btn gh" onClick={()=>router.push(`/report/${lens.id}?tab=c2`)}>구매한 풀이 확인하기</button>}
</LongPortrait>}
    {!s.chartId && <div className="warn" role="alert"><p>먼저 태어난 정보를 입력해 주세요.</p><button className="btn" onClick={() => go("a3")}>태어난 정보 입력하기</button></div>}
    {s.features&&<details className="entry-faq"><summary>입력한 사주와 계산 근거 확인하기</summary><ManseTable f={s.features}/><CalcPanel f={s.features}/><button className="btn gh" onClick={()=>go('a3')}>태어난 정보 수정하기</button></details>}
  </Shell>;
}

export default function EntryPage() {
  return (
    <Suspense fallback={<Shell bare><Narration lines={["화면을 불러오는 중이에요."]} /></Shell>}>
      <EntryInner />
    </Suspense>
  );
}
