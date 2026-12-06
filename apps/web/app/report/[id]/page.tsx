"use client";
import LongPortrait from "@/components/LongPortrait";
import PaidConcern from "@/components/PaidConcern";
import ReadingSymbols from "@/components/ReadingSymbols";
import ReadingVoice from '@/components/ReadingVoice';
import { track } from '@/lib/track';
import InlinePaidReading from '@/components/InlinePaidReading';
import PaidDecisionWorkbench from '@/components/PaidDecisionWorkbench';

/**
 * @screen c1 c2 c3 c4 c5 c6
 * C · 읽다 — c1 표지 · c2 웹툰 · c3 대운맵 · c4 페이월 · c5 공유카드 · c6 피드백
 *
 * ★ 잠긴 컷은 본문이 아예 내려오지 않습니다. 블러로 가린 게 아니라
 *   서버가 안 줍니다. (docs/02 §7)
 */
import { Suspense, useEffect, useState } from "react";
import { useParams, useRouter, useSearchParams } from "next/navigation";
import ReadingWait from "@/components/ReadingWait";
import Shell from "@/components/Shell";
import Scene from "@/components/scene/Scene";
import ExtraAsk from "@/components/ExtraAsk";
import VisualConsultation from "@/components/VisualConsultation";
import { hasTopicAnswers, topicAnswers } from "@/lib/topic-answers";
import TopicAsk from "@/components/TopicAsk";
import ProbeAsk, { type ProbeSpec } from "@/components/ProbeAsk";
import Reveal from "@/components/Reveal";
import ReadingGuide from '@/components/ReadingGuide';
import FreeReadingDetail from '@/components/FreeReadingDetail';
import FreeReadingAnchors from '@/components/FreeReadingAnchors';
import SelfKnowledgeReading from '@/components/SelfKnowledgeReading';
import ReadingBasis from '@/components/ReadingBasis';
import { CutArtwork, ReadingPath } from '@/components/ReadingArtwork';
import ScrollHint from "@/components/ScrollHint";
import SinsalSlots from "@/components/SinsalSlots";
import Thinking from "@/components/Thinking";
import ActOut from "@/components/ActOut";
import { Narration, Say } from "@/components/Narration";
import { api, ApiError } from "@/lib/api";
import { LENS_BY_ID, youOf } from "@/lib/lenses";
import { useSession, useCharacterSession } from "@/lib/store";

import { thinkOf } from "@/lib/think";
import { strengthLabel, flowLabel } from "@/lib/reading-labels";
import type { ReportResponse } from "@shared/chart";
import ServerText from "@/components/ServerText";
import NextReading from "@/components/NextReading";
import ReadingNavigator from '@/components/ReadingNavigator';
import ReadingNotebook from '@/components/ReadingNotebook';
import ReviewWall from "@/components/ReviewWall";
import { CHARACTER_QUESTIONS } from "@/lib/curiosity";
import { freeRevelation } from "@/lib/reading-journey";

type Tab = "c1" | "c2" | "c3" | "c4" | "c5" | "c6";

const TABS: Tab[] = ["c1", "c2", "c3", "c4", "c5", "c6"];

/*
 * 두루마리를 펴는 동안 찍는 줄.
 *
 * ★ 넷 다 **실제로 이 사이에 서버가 하는 일**입니다. 지어낸 뜸이
 *   아닙니다 — 근거 줄에 같은 말이 그대로 적혀 나옵니다.
 *   (engine/report.py 의 컷 순서와 같습니다)
 */
const OPENING_BEATS = [
  "입력한 사주를 다시 펴는 중",
  /* ★ 뜸 줄은 **풀어서** 씁니다. 괄호 풀이를 다는 자리가 아니오 —
     한 줄이 잠깐 스치는 자리라, 긴 괄호는 읽히기도 전에 지나가오.
     말 자체를 손님의 말로 바꿉니다. */
  "태어난 달과 날의 아랫 글자를 견주는 중",
  "십 년마다 갈리는 칸(대운)을 세는 중",
  "이 사람 눈으로 다시 읽는 중",
];
/** 뜸 넉 줄이 다 서는 데 걸리는 시간. Thinking 의 박자와 맞춥니다. */

/** 두루마리를 얼마나 내려왔는가. 얇은 막대 한 줄. */
function ScrollProgress() {
  const [pct, setPct] = useState(0);
  useEffect(() => {
    const on = () => {
      const h = document.documentElement;
      const max = h.scrollHeight - h.clientHeight;
      setPct(max > 0 ? Math.min(100, Math.round((h.scrollTop / max) * 100)) : 0);
    };
    on();
    window.addEventListener("scroll", on, { passive: true });
    window.addEventListener("resize", on);
    return () => {
      window.removeEventListener("scroll", on);
      window.removeEventListener("resize", on);
    };
  }, []);
  return (
    <div className="rprog noprint" aria-hidden>
      <i style={{ width: `${pct}%` }} />
    </div>
  );
}


function ReportInner() {
  const params = useParams<{ id: string }>();
  const query = useSearchParams();
  const router = useRouter();
  const s = useCharacterSession(params.id);
  const lensId = params.id;
  const lens = LENS_BY_ID[lensId];
  const openPrice = () => { s.set({ cur: lensId }); router.push("/pay?step=d1"); };
  /* 이 사람이 손님을 부르는 말 (engine/lens.you_of 와 같은 규칙). */
  const you = youOf(lensId, s.name, s.sex);

  const asked = query.get("tab") as Tab | null;
  const [tab, setTab] = useState<Tab>(asked && TABS.includes(asked) ? asked : "c1");
  useEffect(() => { if (asked && TABS.includes(asked)) setTab(asked); }, [asked]);
  const [rep, setRep] = useState<ReportResponse | null>(null);
  const requestedChapter = query.get('chapter');
  useEffect(() => {
    if(tab!=='c2' || !rep?.cuts.some(c=>c.id===requestedChapter))return;
    const timer=setTimeout(()=>{
      const node = document.getElementById(`reading-${requestedChapter}`)
        ?? (requestedChapter === 'concern_pattern' ? document.querySelector<HTMLElement>('[data-decision-workbench]') : null)
        ?? document.querySelector<HTMLElement>('[data-reading-notebook]');
      for (let parent = node?.parentElement; parent; parent = parent.parentElement) {
        if (parent instanceof HTMLDetailsElement) parent.open = true;
      }
      node?.scrollIntoView({block:'start'});node?.focus({preventScroll:true});
    },300);
    return ()=>clearTimeout(timer);
  },[rep,tab,requestedChapter]);
  const [err, setErr] = useState<string | null>(null);
  const [progress,setProgress]=useState(0);
  const [retry, setRetry] = useState(0);
  const [rating, setRating] = useState(0);
  /* 뜸이 끝났는가. 서버가 빨라도 이 장면을 지우지 않습니다 (a6 과 같은 결). */

  /*
   * 이 캐릭터가 따로 받는 것.
   *
   * ★ 서버는 `needs_input` 으로 무엇이 필요한지 말하고 있었는데
   *   **화면이 그걸 한 번도 안 읽었습니다.** 그래서 그 컷이 조용히
   *   사라졌습니다 — 재보니 51.3%입니다. 값을 치른 사람도 잃습니다.
   *   저장하지 않습니다: 요청에 실어 보내고 그걸로 끝입니다.
   */
  /*
   * ★ 무료 구간에서 이미 고른 답을 **갖고 시작합니다** (2026-09-10).
   *
   *   전에는 여기서 처음부터 다시 물었습니다. 손님은 d0 에서 「끝나는
   *   중이오」 를 고르고, 값을 치르고, 본문에 와서 같은 물음을 또
   *   만났습니다. 「아까 말했는데」요.
   *
   *   ★ 캐릭터 몫(상대 사주·혈액형 따위)은 여기 안 실립니다. 그건
   *     사람이 바뀌면 버려야 하는 값이고, 세션에도 안 둡니다 (docs/11).
   *     여기 실리는 것은 **고민이 되묻는 것** 하나뿐이오.
   */
  const keptTopic = s.topicPick;
  const topicFits = !!keptTopic && keptTopic.concern === s.concern && keptTopic.lensId === lensId;
  const topicComplete = topicFits && hasTopicAnswers(keptTopic);
  const topicSkipped = topicFits && !hasTopicAnswers(keptTopic);
  const keptExtras = topicFits && hasTopicAnswers(keptTopic)
    ? { topic: topicAnswers(keptTopic)! }
    : null;
  const [extras, setExtras] = useState<Record<string, unknown> | null>(keptExtras);
  useEffect(()=>setProgress(0),[s.chartId,lensId,s.concern,s.axis4,extras]);
  const [asking, setAsking] = useState(false);
  /* ★ 확인 문항을 건너뛰었는가 (engine/probe · 2026-09-11).
     건너뛴 것은 판정하지 않습니다 — 답이 아니라 노출이오. */
  const [probeSkipped, setProbeSkipped] = useState(false);


  /*
   * ★ 캐릭터를 옮겨도 앞사람 것이 그대로 남아 있었습니다.
   *
   *   `/report/[id]` 는 같은 화면이라 이름표만 바뀝니다. 리액트는
   *   그걸 같은 자리로 보고 **상태를 물려줍니다.** 그래서
   *
   *     · 갑에게 적은 추가 입력(extras)이 을에게 그대로 실려 갔습니다.
   *       을은 그림을 묻는데 갑에게 적은 혈액형이 갑니다.
   *     · 갑에서 한 번 깨지면(err) 을로 옮겨도 그 오류 화면이 계속
   *       떴습니다. 새 글이 도착해도 err 가 안 지워져 안 보입니다.
   *
   *   그리는 중에 바로 지웁니다(리액트가 권하는 자리). 효과로 지우면
   *   앞사람 것으로 한 번 부르고 다시 부릅니다.
   */
  const inputKey = JSON.stringify([lensId, s.chartId, s.concern, keptExtras]);
  const [seenInput, setSeenInput] = useState(inputKey);
  if (seenInput !== inputKey) {
    setSeenInput(inputKey);
    /* ★ 캐릭터 몫만 버리고 **고민 답은 남깁니다.** 그건 그 사람에게
       한 말이 아니라 물으신 자리에 한 말이오 — 사람을 옮겼다고 또
       물으면 손님은 같은 말을 세 번 하게 되오. */
    const prior = JSON.parse(seenInput);
    const sameReading = prior[0] === lensId && prior[1] === s.chartId && prior[2] === s.concern;
    setExtras(prev => sameReading ? {...(prev || {}), topic: keptExtras?.topic} : keptExtras);
    setAsking(false);
    setErr(null);
    setRep(null);
    /* 사람이 바뀌면 뜸도 처음부터. 새 사람이 새로 읽는 것입니다. */
  }

  /*
   * 후기 — ★ 여기가 받는 척만 하고 버리던 자리입니다.
   *
   *   별점은 화면 상태만 바꿨고, 후기 칸에는 value 도 onChange 도
   *   없었습니다. 손님이 친 글자는 **버튼을 누르는 순간 사라졌습니다.**
   *   바로 아래에는 "구매가 확인된 분의 후기에만 '결제 확인됨'
   *   표시가 붙습니다" 라고 적혀 있었는데, 붙일 후기가 한 건도 저장되지
   *   않았습니다.
   */
  const [reviewBody, setReviewBody] = useState("");
  const [reviewSay, setReviewSay] = useState<string | null>(null);
  const [reviewBusy, setReviewBusy] = useState(false);
  const [reviewSent, setReviewSent] = useState(false);

  const hasReview = rating > 0 || reviewBody.trim().length > 0;

  async function sendReview() {
    if (!hasReview || reviewSent || reviewBusy) return;
    setReviewBusy(true);
    try {
      /* '결제 확인됨' 은 서버가 치른 주문을 보고 정합니다.
         여기서 paid 를 실어 보내지 않습니다 — 그건 광고 문구를
         손님이 스스로 다는 것과 같습니다. */
      const r = await api.review({
        lens_id: lensId, rating: rating || null, body: reviewBody,
        session_id: s.sessionId, chart_id: s.chartId ?? undefined,
      });
      setReviewSay(r.say);
      setReviewSent(true);
    } catch (e) {
      setReviewSay(e instanceof ApiError ? e.message : "말을 받아 두지 못했어요.");
    } finally {
      setReviewBusy(false);
    }
  }

  /* 고리 — 공유 링크. 생년월일시는 담기지 않습니다. (services/api/routers/share.py) */
  const [sharing, setSharing] = useState(false);
  const [shareUrl, setShareUrl] = useState<string | null>(null);
  const [shareMsg, setShareMsg] = useState<string | null>(null);

  /* 종이에 찍히는 날. 인쇄물에 언제 뽑았는지가 없으면 나중에 못 알아봅니다. */
  const printedOn = new Date().toLocaleDateString("ko-KR", {
    year: "numeric", month: "long", day: "numeric",
  });

  async function makeLink() {
    if (!s.chartId) return;
    if (shareUrl) {
      await copy(shareUrl);
      return;
    }
    setSharing(true);
    setShareMsg(null);
    try {
      const r = await api.share({
        chart_id: s.chartId, concern: s.concern, axis4: s.axis4,
        lens_id: lensId, name: s.name, from_name: s.name,
        topic: topicFits ? keptExtras?.topic : null,
      });
      const url = window.location.origin + r.path;
      setShareUrl(url);
      await copy(url);
    } catch (e) {
      setShareMsg(e instanceof ApiError ? e.message : "공유 링크를 만들지 못했어요.");
    } finally {
      setSharing(false);
    }
  }

  async function copy(url: string) {
    try {
      await navigator.clipboard.writeText(url);
      setShareMsg("공유 링크를 복사했어요. " + url);
    } catch {
      /* 클립보드를 막아 둔 브라우저가 있습니다. 그럴 땐 주소를 보여 줍니다. */
      setShareMsg("이 공유 링크를 사용해 주세요. " + url);
    }
  }

  useEffect(() => {
    if (!s.chartId) return;
    let alive = true;
    let poll:ReturnType<typeof setTimeout>;
    api.report({
      chart_id: s.chartId, lens_id: lensId, tier: s.tier,
      session_id: s.sessionId, concern: s.concern, axis4: s.axis4,
      name: s.name, extras,
    })
      .then((r) => {
        if (!alive) return;
        setRep(r);
        setAsking(false);
        // ★ 서버가 낮춰서 보냈으면 우리 기록이 틀린 것입니다.
        //   여기 적힌 tier 는 치른 것이 아니라 **보여 준 것**이라,
        //   맞춰 두지 않으면 화면이 계속 없는 값을 부릅니다.
        if (r.tier !== s.tier) {
          if (s.paid && r.tier === 'free') track('checkout_stage','c2',{stage:5,n:1});
          s.set({ tier: r.tier as typeof s.tier });
        }
      })
      .catch((e) => {
        if (!alive) return;
        if(e instanceof ApiError && [425,429].includes(e.status)){
          if(e.progress!==undefined)setProgress(e.progress);
          setRep(null);setErr(null);poll=setTimeout(()=>setRetry(n=>n+1),6000);return;
        }
        // ★ 실패했을 때 `asking` 을 안 껐습니다. 추가 입력을 넣고 요청이
        //   깨지면 그 버튼이 「다시 펴는 중입니다」 에서 영영 안 풀렸습니다.
        setAsking(false);
        if (e instanceof ApiError && [401,402,403,409].includes(e.status)) track('checkout_stage','c2',{stage:5,n:1});
        setErr(e instanceof ApiError ? e.message : "리포트를 펴지 못했어요.");
      });
    return () => { alive = false;clearTimeout(poll); };
  }, [s.chartId, lensId, s.tier, s.concern, s.axis4, s.sessionId, extras, retry, topicComplete]);


  if (!s.chartId) {
    return (
      <Shell title="읽다"><a className="btn gh" href="/?step=a5">전문 분야와 상담자 다시 선택하기</a>
        <Narration lines={["먼저 사주를 계산해야 해요."]} />
        <button className="btn mt" onClick={() => router.push("/")}>내 사주부터 보겠습니다</button>
      </Shell>
    );
  }
  if (err) {
    /*
     * ★ 여기가 막다른 화면이었습니다.
     *   오류 문구만 있고 버튼이 하나도 없어서, 한 번 깨지면 뒤로 버튼
     *   말고는 나갈 길이 없었소. 값을 치른 사람일 수도 있습니다.
     */
    return (
      <Shell title="읽다">
        <Say who={lens?.name ?? "도령"} lens={lensId}>{err}</Say>
        <button className="btn mt" onClick={() => {
          setErr(null); setRep(null); setRetry(n => n + 1);
        }}>
          풀이 다시 불러오기
        </button>
        <button className="btn gh" onClick={() => router.push("/lobby")}>
          상담자 목록으로
        </button>
        <button className="btn gh" onClick={() => router.push("/me")}>
          구매 내역 확인하기
        </button>
      </Shell>
    );
  }
  /*
   * ★ 여기가 "두루마리를 편다." 한 줄이던 자리입니다.
   *
   *   그 사이에 서버는 명식을 다시 읽고, 대운을 세고, 그 캐릭터 몫의
   *   관점 컷을 짓습니다. 진짜로 일하는데 화면은 한 줄이었고, 빠를
   *   때는 그 한 줄조차 안 보이고 열여덟 컷이 통째로 떨어졌습니다.
   *   손님이 2026-09-02 에 그걸 짚었습니다 — "너무 빨라. 나오는
   *   속도가 기대감도 어느 정도 줘야지."
   *
   *   요청 중에는 진행 안내를 표시하고, 결과가 도착하면 본문을 엽니다.
   */
  if (!rep) {
    return (
      <Shell title="읽다">
        <ReadingWait progress={progress}/>
        <Thinking
          who={lens?.name}
          lines={OPENING_BEATS}
        />
        {!rep && (
          <p className="sm mt">
            준비가 끝나면 풀이를 보여드릴게요.
          </p>
        )}
      </Shell>
    );
  }

  const paidTopic = topicFits && keptTopic.chartId===s.chartId ? keptTopic : null;
  if (rep.tier!=="free" && !paidTopic?.note?.trim()) {
    return <Shell title="내 고민 상담"><PaidConcern lensId={lensId} name={rep.lens.name} onSave={note=>{
      const topic={choice:"",...paidTopic,chartId:s.chartId,lensId,concern:s.concern,note};
      s.set({topicPick:topic});
      setExtras({...extras,topic:topicAnswers(topic)});
      setRep(null);
    }}/></Shell>;
  }

  const daeunCut = rep.cuts.find((c) => c.id === "daeun_map");

  /*
   * 액트아웃이 쓰는 값 셋. **셈에서 나온 것만** 씁니다 —
   * 「곧 큰 일이 있소」 같은 지어낸 말은 이 집이 금지한 것입니다.
   *
   *   ownCount   그 캐릭터만 보는 자리(lc_) 가 몇인가
   *   firstOwn   그중 첫 자리의 이름 — 「더 있소」는 예고가 아니오
   *   nextTurn   다음으로 대운이 바뀌는 나이. 그 해에 무슨 일이 난다는
   *              말은 안 합니다. **읽는 자리가 바뀐다**는 말입니다.
   */
  const ownCuts = rep.cuts.filter((c) => c.id.startsWith("lc_"));
  const ownCount = ownCuts.length;
  const firstOwn = ownCuts[0];
  const nextTurn = (() => {
    const f = s.features;
    if (!f?.daeun || typeof f.daeun_now !== "number") return null;
    const nx = f.daeun[f.daeun_now + 1];
    return nx && typeof nx.start_age === "number" ? nx.start_age : null;
  })();

  const tocRows = [...rep.cuts.map(c => [c.reader_title ?? c.title, '지금 읽을 수 있어요']),
    ...rep.locked.map(c => [c.title, '추가 구매가 필요해요'])];
  /* c1 · 표지 */
  if (tab === "c1") {
    return <Shell screen="c1" title={`${rep.lens.name} · 첫 대목`}>
      {/* editorial95:c1 */}
                  <p className="sm">근거 · 태어난 시간을 알면 8글자, 모르면 6글자로 읽어요. 직접 고른 답은 별도로 표시해요.</p>
      <p className="conversion-kicker">{rep.lens.name}이 먼저 짚는 이야기</p>
      <h1 className="reading-title">{`${rep.lens.name}의 풀이`}</h1>
      <section className="report-toc" aria-label="전체 해석 목차"><p className="report-toc-label">CONTENTS</p><h2>목차</h2><p className="report-toc-lead">마음에 걸린 질문부터 펼쳐보세요. 핵심 해석에서 구체적인 장면과 근거까지 이어집니다.</p><ol>{tocRows.map(([title,desc], i) => <li key={title}><span>{String(i+1).padStart(2,"0")}</span><b>{title}</b><small>{desc}</small></li>)}</ol></section>
      {rep.editorial && <ReadingGuide preview={rep.tier === "free" && rep.sells} guide={rep.editorial} revelation={freeRevelation(rep.cuts)} />}
      <button className="btn mt" onClick={() => setTab("c2")}>{rep.tier === "free" ? '무료 핵심 분석과 근거 이어 읽기' : '내 해석 이어 읽기'}</button>
      <p className="conversion-note">{rep.tier === "free" && rep.sells ? "무료로 읽은 뒤, 더 알고 싶은 질문의 심층 해석을 선택할 수 있어요." : "열람할 수 있는 해석과 근거를 함께 읽어보세요."}</p>
          <p className="sm">「본문」에서 고민에 관한 풀이와 계산 근거를 함께 봐요. 맞지 않는 대목이 있어요? 그 차이를 남겨 주세요.</p>
      </Shell>;
  }

  if (tab === "c3" && !daeunCut) {
    const timeCuts = rep.locked.filter(c => ['daeun_map', 'concern_turn', 'daeun_now'].includes(c.id));
    return <Shell screen="c3" title="지금과 다음 10년">
      <h1 className="reading-title">지금의 방식,<br />다음 10년에도 통할까?</h1>
      <p className="conversion-lead">시기가 달라질 때, 같은 고민의 어느 대목을 다시 봐야 할까요. 사주에서 나눈 기간을 비교하는 풀이입니다. 아래에서 실제 첫 문장을 먼저 읽어보세요.</p>
      {timeCuts.length ? <NextReading lensId={lensId} cuts={timeCuts} onOpen={openPrice} /> : <p className="conversion-note">이 해석에는 추가로 열리는 시기별 풀이가 없어요.</p>}
      <button className="btn gh" onClick={() => setTab("c2")}>읽던 해석으로 돌아가기</button>
    </Shell>;
  }

  /* c3 · 대운 맵 */
  if (tab === "c3") {
    return (
      <Shell screen="c3" title="10년 단위 사주 해석">
        <Scene id="roadmap" />
        <h1 className="reading-title">10년씩 나누어 보는 풀이</h1>
        <Say who={rep.lens.name} lens={lensId}>출생 정보로 나눈 기간별 풀이예요. 기억나는 시기와 비교해 보세요. 실제로 겪은 일과 다르면 그 설명은 건너뛰어도 돼요.</Say>
        {daeunCut ? (
          <>
            <ServerText className="src" html={`근거 · ${daeunCut.source}`} />
            <ReadingVoice lensId={lensId} label="10년마다 달라지는 사주 해석 보기"><div className="cutbody" dangerouslySetInnerHTML={{ __html: daeunCut.reader_html ?? daeunCut.html }} /></ReadingVoice>
          </>
        ) : (
          <>
            <Narration lines={["10년 단위 사주 해석은 아직 잠겨 있어요."]} />
            {rep.sells && (
              <button className="btn mt" onClick={() => setTab("c4")}>어디까지 볼지 고르겠습니다</button>
            )}
          </>
        )}
        {nextTurn != null && (
          <ActOut kind="밝힘" next="지금 어디에">
            다음 10년이 시작하는 나이는 <b>{nextTurn}살</b>이에요.
            이때부터 다음 기간에 해당하는 글자로 풀이해요.
          </ActOut>
        )}
        <button className="btn gh mt" onClick={() => setTab("c2")}>본문으로</button>
      </Shell>
    );
  }

  /* c4 · 페이월 — ★ 안 파는 자리에서는 아예 안 그리오 */
  if (tab === "c4" && !rep.sells) {
    return (
      <Shell screen="c4" title={rep.lens.name}>
        <Scene id="oldpaper" />
        {/* 청동자는 무거운 리포트 뒤에 붙는 안전망입니다.
            여기서는 값을 권하지 않소. 브레이크는 매출보다 앞서오. */}
        <Say who={rep.lens.name} lens={lensId}>여기선 값을 받지 않아요. 본 것이 전부요.</Say>
        <button className="btn mt" onClick={() => setTab("c2")}>본문으로</button>
      </Shell>
    );
  }
  if (tab === "c4") {
    return (
      <Shell screen="c4" title="추가 풀이 안내" legal>
      {/* editorial95:c4 */}
                              <p className="sm">근거 · 0원인 무료 해석은 여기서 끝나도 완결돼요. 「추가 해석과 결제」에서 실제 첫 문장과 분량을 먼저 보세요.</p>
        <Scene id="fold" />
        <h1 className="reading-title">{rep.lens.name}이 짚은 그 대목,<br />왜 마음에 걸렸을까요?</h1>
        {/* ★ 만류 — 브레이크는 매출보다 앞섭니다. 접거나 지우면 안 본
            것과 같고, 그건 브레이크를 푸는 것이오 (tests/test_fold). */}
        <p className="sm">여기까지가 무료 해석이에요. 나가도 붙잡지 않아요.</p>
        {/* ★ 비유 0 · 겪은 말 0. 값이 걸리는 자리인데 **읽는 사람**이
            글에 없었습니다. 조르지 않고 알아주는 한 줄만 답니다. */}
        <p className="sm">나를 알아보는 문장이 있었다면,<br/>이제 그 뒤의 이유를 볼 차례요. <mark><b>왜 반복되는지, 지금의 흐름에서는 어떻게 읽히는지.</b></mark> 아래 질문은 입력한 전체 풀이로 이어져요.</p>
        {/*
          ★ 여기가 `가가가가 가가가가가 가가가` 였소. 자리표시
            문자열이 그대로 배포돼 있었습니다.

            궁금증은 **구체적일 때만** 생기오 — 무엇을 놓치는지 모르면
            아쉽지도 않습니다. 이제 서버가 그 컷의 첫 줄을 잘라서
            내려보내오 (engine/report._teaser). 본문의 40%를 넘지
            않고, 조사에서 끊기지 않소.

            읽히는 것은 맛보기까지. 그 뒤에 흐려진 자락을 이어 붙여
            **이 아래로 더 있다**는 것만 보이오.
        */}
        <ReadingSymbols lens={lensId} tarot={topicFits?keptTopic?.tarot:undefined} sunSigns={s.features?.sun_signs}/>
        {rep.tier === 'free' && <ReadingBasis basis={rep.reading_basis} />}
        {rep.tier === 'free' && <FreeReadingDetail cuts={rep.cuts} lensId={lensId} locked={rep.locked} workbench={rep.free_workbench} onOpen={openPrice} inlineAfter={null} />}
        <NextReading lensId={lensId} cuts={rep.locked} onOpen={openPrice} />
        {/*
          ★ 막이 그냥 끝나고 있었습니다. 접힌 목록 다음에 곧바로
            버튼 둘이라, 값을 치를지 말지를 **목록만 보고** 정하게
            했습니다. 여기는 딜레마로 끊는 자리입니다 — 다만 재촉이
            아니라 접어 두는 쪽도 같이 내오.
        */}
        {/*
          ★ 명확 70 — 이 집에서 **근거 줄이 없던** 마지막 화면입니다.
            컷마다 근거는 달려 있는데(위 `dz`), 화면 제 말에는 무엇을
            보고 접었는지가 없었습니다. 값이 갈리는 자리라 더 그렇소.
        */}
        <span className="src">
          추가로 읽을 수 있는 항목은 <b>{rep.locked.length}개</b>예요. 다음 화면에서 상품별 포함 내용과 결제 금액을 확인할 수 있어요.
        </span>
        <ActOut kind="딜레마" next="어디까지 볼지">
          방금 읽은 문장 뒤에 무엇이 이어질지 마음에 걸려요?
          <br />
          <b>내가 반복하는 선택과 그 선택을 읽는 근거.</b>
          <br />
          다음 화면에서 결제 후 열리는 질문·첫 문장·전체 제목·가격을 먼저 보세요.
        </ActOut>
        <button className="btn mt" onClick={openPrice}>
          열리는 답의 제목·첫 문장·가격 보기
        </button>
        <button className="btn gh" onClick={() => setTab("c2")}>본문으로</button>
      
      </Shell>
    );
  }

  /* c5 · 공유 카드 */
  if (tab === "c5") {
    const nameCut = rep.cuts.find((c) => c.id === "lack");
    return (
      <Shell screen="c5" title="공유 카드">
        <Narration lines={[`${rep.lens.name}의 해석에서 공유할 한 장을 골랐다.`,
                           "손바닥만 한 것이었다."]} />
        {/*
          ★ 68점이던 자리. 울림 45 · 비유 0 — 카드 만드는 법만 있고
            **이걸 누구에게 보낼지 재는 사람 얘기**가 없었습니다.
            공유는 재촉하면 안 되는 자리라, 안 보내도 된다는 말을
            먼저 다오.
        */}
        <Say who={rep.lens.name} lens={lensId}>
          {you}의 계산한 사주와 풀이 요약을 담은 공유 카드예요.
          생년월일시와 출생지는 담지 않아요. 그래도 개인적인 해석이니 보낼 내용은 먼저 확인해 주세요.
          <br />
          원하는 방식으로 내 기기에 저장하거나 공유하세요.
        </Say>
        {/* ★ 울림 45 · 비유 0. 보낼지 말지 재는 사람 얘기가 없었습니다.
            재촉은 안 하오 — 안 보내도 된다는 말을 먼저 답니다. */}
        <p className="sm">공유는 선택이에요. 공유 카드에는 풀이 요약을 담고 생년월일시와 출생 도시는 넣지 않아요. 보낸 내용을 상대가 따로 저장할 수 있으니, 공개할 내용을 먼저 확인해 주세요.</p>
                <span className="src">
          태어난 날의 윗글자 · {s.features?.day_gan} ·
          {" "}읽을 수 있는 풀이 {rep.cuts.length}개
        </span>
        <p className="sm">
          <b>태어난 날의 윗글자</b>를 사주에서는 일간이라고 불러요.
          이 글자를 기준으로 다른 글자와의 관계를 비교해요.
          실제 성격이나 경험을 측정한 값은 아니에요.
        </p>
        <div className="card">
          <Scene id="cardbg" />
          <div className="cardin">
            <p className="sm">사주당</p>
            <p style={{ fontFamily: "var(--serif)", fontSize: 20, color: "var(--c)" }}>
              {s.features?.day_gan} · {strengthLabel(s.features?.strength ?? '')}
            </p>
            {nameCut && (
              <p className="sm">{flowLabel(s.features?.flow ?? '')}</p>
            )}
            <p className="sm">— {rep.lens.name}</p>
          </div>
        </div>
        <ActOut kind="남긴 물음" next="남기다">
          이 카드에는 <b>계산한 사주와 풀이 요약</b>만 담겨요.
          생년월일시도 출생 지역도 안 담겨요.<br />
          보내기 전에 공유할 내용을 확인해 주세요.
        </ActOut>
        <button className="btn gh mt" onClick={() => setTab("c6")}>다 읽었습니다</button>
      </Shell>
    );
  }

  /* c6 · 피드백 */
  if (tab === "c6") {
    return (
      <Shell screen="c6" title="남기다" legal>
        <Scene id="wall" />
        <Narration lines={["벽에 붉은 인장이 줄지어 찍혀 있다.",
                           "빈 칸이 하나 남아 있다."]} />
        {/* ★ 울림 43 · 비유 0 · 호명 없음. 스무 컷을 읽고 나온
            사람에게 말을 안 걸고 평점부터 물었습니다. */}
        <p className="sm">풀이 중 실제 상황과 맞았던 점이나 달랐던 점을 남길 수 있어요. 후기를 쓰지 않아도 풀이를 계속 볼 수 있어요.</p>
        {/*
          ★ 여기가 셋째로 낮았습니다 (연출 53).

            「어떻게 보셨소?」 한 줄과 별 다섯 개, 빈 칸이 전부였소.
            방금 스무 컷을 읽고 나온 사람에게 **아무 말도 안 걸고**
            평점부터 물었습니다. 울림 20 · 명확 38 이 거기서 나왔소.

            후기를 더 받으려고 재촉하는 게 아닙니다. 끝까지 읽은 것
            자체가 이 화면이 아는 사실이라, 그걸 먼저 짚습니다.
        */}
        <Say who={rep.lens.name} lens={lensId}>
          읽은 내용은 어땠나요? 도움이 된 줄, 맞지 않은 줄, 이해하기 어려운 말을 알려 주세요.
          <br />
          좋게 평가할 필요는 없어요. 실제 경험과 다른 이유를 남겨주면 해석을 검토할 때 참고할게요.
          후기는 선택이며, 남기지 않고 나가도 돼요.
        </Say>
        <span className="src">
          풀이를 끝까지 읽으면 후기를 남길 수 있어요. 별점은 5점까지, 내용은 1,000자까지예요. 구매가 확인된 후기에는 ‘결제 확인됨’을 표시하고, 읽기 완료 표시를 1개 남겨요.
        </span>
        <div className="og c2" style={{ gridTemplateColumns: "repeat(5,1fr)" }}>
          {[1, 2, 3, 4, 5].map((n) => (
            <button key={n} className={`op ${rating === n ? "on" : ""}`}
                    style={{ textAlign: "center" }} onClick={() => setRating(n)}>
              {"★".repeat(n)}
            </button>
          ))}
        </div>
        <textarea
          className="fld"
          aria-label="풀이를 읽고 남기는 후기"
          rows={4}
          placeholder="남기고 싶은 말"
          maxLength={1000}
          value={reviewBody}
          disabled={reviewSent}
          onChange={(e) => setReviewBody(e.target.value)}
        />
        <p className="sm">
          구매가 확인된 분의 후기에만 &quot;결제 확인됨&quot; 표시가 붙어요.
          대가를 주고받은 글은 싣지 않아요.
        </p>
        {/* 연락처를 적어 두고 가는 손님이 있습니다. 미리 말합니다. */}
        <p className="sm">
          연락처나 주민번호가 섞이면 저장하기 전에 지워요. 보관할 이유가 없어요.
        </p>

        {reviewSay ? (
          <Say who={rep.lens.name} lens={lensId}>{reviewSay}</Say>
        ) : (
          <button
            className="btn mt"
            disabled={!hasReview || reviewBusy}
            onClick={sendReview}
          >
            {reviewBusy ? "받아 적는 중입니다" : "남기겠습니다"}
          </button>
        )}

        <ActOut kind="끊긴 동작" next="이어지는 자리">
          <b>이 풀이를 읽었다고 표시할 수 있어요.</b><br />
          읽기 완료 표시는 보관함에서 다시 찾을 때 써요.
          후기를 남겼다면 다른 이용자도 읽을 수 있어요.
        </ActOut>
        <button className="btn gh mt" onClick={async () => {
          /* 아직 안 보낸 말이 있으면 나가기 전에 보내오.
             손님이 친 글자를 버리지 않습니다. */
          await sendReview();
          if (!s.seals.includes(lensId)) s.set({ seals: [...s.seals, lensId] });
          router.push("/relay");
        }}>
          읽기 완료하고 나가기
        </button>
      </Shell>
    );
  }

  /* c2 · 본문 — 두루마리 */
  const selectedCut = rep.cuts.find(c => c.id === requestedChapter);
  const body = rep.cuts.filter(c => c.id !== "daeun_map" && c !== selectedCut);
  /* ★ 압축 (engine/report.fold_of · 2026-09-11).
     본문은 「한 사람 보고서」 — 이 사람을 말하는 컷만. 그 캐릭터의 눈과
     계산 근거는 **접어서** 뒤에 둡니다. 지우는 것이 아니라 접는 것이오. */
  const coreCuts = body.filter((c) => !c.fold);
  const lensCuts = body.filter((c) => c.fold === "lens");
  const ledgerCuts = body.filter((c) => c.fold === "ledger");
  /*
   * ★ 접힌 것을 폅니다 (2026-09-17).
   *
   *   손님이 말했습니다 — "내려가면서 자동으로 내용이 보여야하는데
   *   토글이 너무 많아서 읽기가 쉽지 않아 자동으로 전체 다 펼쳐져야지"
   *
   *   맞는 말입니다. 무료가 열아홉 컷이 되면서 **접힌 손잡이가 열여덟
   *   개**가 됐습니다. 값을 치른 자리는 스물아홉까지 갑니다. 그러면
   *   손님이 하는 일은 읽기가 아니라 **누르기**입니다.
   *
   * ★ 이 자리의 본래 규칙은 접기가 아니라 **한 컷씩 뜨기**였습니다
   *
   *   바로 위 주석이 「한 컷씩 뜨오 … 스크롤을 내리면 뜨고」 라고
   *   적혀 있고 CLAUDE.md 에도 그렇게 적혀 있는데, 정작 코드는
   *   `Fold`(눌러야 열리는 details)를 쓰고 있었습니다. 글과 코드가
   *   어긋나 있었고 손님은 **코드 쪽**을 겪고 있었습니다.
   *
   *   그래서 `Reveal` 로 되돌립니다 — 누를 것이 없고, 내려가면
   *   저절로 뜹니다. 분량을 줄이려고 접었던 것은 그대로 남습니다:
   *   한 번에 쏟지 않는다는 규칙은 **뜸**이 지킵니다.
   */
  const renderCut = (c: (typeof body)[number], i: number, list: typeof body, numbered: boolean) => (
    <Reveal key={c.id} className="reading-section"
            eager={c === selectedCut || (numbered && i === 0)} think={thinkOf(c.source)}>
      <div id={`reading-${c.id}`} tabIndex={-1} className={"blk in" + (c.id.startsWith("lc_") ? " own" : "")}>
        {numbered && i === list.length - 1 && list.length > 1 && (
          <p className="lastcut">마지막 항목이에요.</p>
        )}
        <CutArtwork lensId={lensId} id={c.id} title={numbered ? `${i + 1}. ${c.reader_title ?? c.title}` : c.reader_title ?? c.title} />
        <ReadingVoice lensId={lensId} soft={['solace', 'hope', 'closing_cut'].includes(c.id)} label={c.id === 'chart' ? '계산 근거' : c.id === 'spine' ? '핵심 해석' : c.id === 'spine_scene' ? '고민 속 장면' : c.id === 'closing_cut' ? '오늘의 결론' : '이 항목의 해석'}>
        {c.id === "sinsal"
          ? <SinsalSlots html={c.reader_html ?? c.html} />
          : (c.reader_html??c.html).includes('data-self-id=') ? <SelfKnowledgeReading html={c.reader_html??c.html}/> : <div className="cutbody" dangerouslySetInnerHTML={{ __html: c.reader_html ?? c.html }} />}
        </ReadingVoice>
        <details className="reading-evidence"><summary>왜 이렇게 읽었나요?</summary><ServerText className="src" html={c.source} /></details>
        {rep.tier === 'free' && rep.sells && <InlinePaidReading after={rep.inline_after === c.id ? "lens_bridge" : c.id} cuts={rep.locked} lensId={lensId} onOpen={openPrice} />}
      </div>
    </Reveal>
  );
  const pillars = s.features?.pillars ?? [];

  return (
    <Shell screen="c2" title={rep.lens.name}>
      {rep.tier!=="free" && rep.engine!=="insight" && paidTopic && s.chartId && <LongPortrait key={JSON.stringify([s.chartId,lensId,paidTopic,s.axis4])}
        chart={s.chartId} lens={lensId} concern={s.concern} topic={JSON.stringify(topicAnswers(paidTopic))}
        paidSession={s.sessionId} readerName={s.name} mbti={s.axis4}/>}
      {/*
        ★ 18~22컷이 진행 표시 없이 한 두루마리로 이어졌소.
          어디쯤 읽고 있는지, 얼마나 남았는지가 없어서 중도 이탈이 그대로
          미완독이 되오 — 미완독은 후기도 재구매도 없습니다.
          훅에서 이미 단계 감각을 만들어 놨으니 결이 맞습니다.
      */}
      <ScrollProgress />
      <FreeReadingAnchors revision={rep.report_id+rep.cuts.map(c=>c.reader_html??c.html).join('|')}/>
      <ReadingPath />
      <ReadingNavigator />
      {selectedCut && renderCut(selectedCut, 0, [selectedCut], false)}
      {rep.decision_workbench ? <PaidDecisionWorkbench key={rep.decision_workbench.id} data={rep.decision_workbench}/> : rep.free_workbench ? <details id="free-reading-practice" tabIndex={-1} className="free-reading-workbench"><summary>내 경험에 맞춰 해석 바꾸기 · 판단표 저장까지 무료</summary><PaidDecisionWorkbench key={rep.free_workbench.id} data={rep.free_workbench}/></details> : <ReadingNotebook key={`${rep.report_id}:${requestedChapter??'core'}`} report={rep} chapterId={requestedChapter} />}
      {rep.editorial && <ReadingGuide lensId={lensId} preview={rep.tier === "free" && rep.sells} guide={rep.editorial} revelation={freeRevelation(rep.cuts)} />}
      {/* ★ 낡은 종이(oldpaper)를 깔고 있었습니다 (2026-09-06). 아래 글은
          「두루마리 끈을 풀었다 · 종이가 무릎까지」인데 영상에는 두루마리도
          끈도 무릎도 없었소 — 손님이 짚은 자리입니다. */}
      <Scene id="unbind" />
      {/* ★ 여는 줄이 없었습니다. 두루마리가 대뜸 펴지고 글이 시작돼,
          스물두 컷짜리 본문의 첫 줄이 설명이 됐소. 손이 먼저
          움직이고 글은 그 뒤에 옵니다. */}
      <Narration lines={[`${rep.lens.name}의 본문을 펼쳤다.`,
                         "종이가 무릎까지 흘러내렸다."]} />

      {/* ★ 추가 입력이 틀렸을 때. 리포트를 통째로 막지 않습니다 —
          그 컷만 빠지고 무엇이 틀렸는지 말해 줍니다. */}
      {/* ★ 이 캐릭터가 따로 받는 것. 안 물으면 그 컷이 조용히 사라집니다. */}
      <details className="conversion-details"><summary>그림으로 내 상황 더하기 · 선택</summary>
      <VisualConsultation key={lensId + ":visual"} lensId={lensId} busy={asking}
        locked={["monghwa", "paeseon"].includes(lensId) && rep.locked.some(c => c.id === (lensId === "monghwa" ? "image" : "cards"))}
        saved={extras} onSubmit={(x) => {
          setAsking(true);
          setExtras((prev) => ({ ...(prev || {}), ...x }));
        }} />
      </details>
      {rep.needs_input && !["face", "body", "image", "cards"].includes(rep.needs_input) && !rep.extra_error && (
        <ExtraAsk
          /* ★ 고른 것이 다음 캐릭터로 넘어갔습니다. 갑에게 고른 「A형」이
             남아 있어 을의 그림 물음에서 곧바로 「이걸로 보시오」가 켜지고,
             누르면 그림 자리에 혈액형이 실려 갔습니다. */
          key={lensId + ":" + rep.needs_input}
          need={rep.needs_input}
          busy={asking}
          onSubmit={(x) => {
            setAsking(true);
            /* ★ 고민 물음에 답한 것을 지우지 않습니다. 갈아 끼우면
               방금 선 컷이 다시 접힙니다. */
            setExtras((prev) => ({ ...(prev || {}), ...x }));
          }}
        />
      )}

      {/* ★ 물으신 자리가 묻는 것. 캐릭터 몫과 **다른 자리**입니다 —
          저건 그 사람을 고른 까닭이고, 이건 여섯 칸에서 고른 자리가
          묻는 것이오. 답하면 컷이 하나 더 섭니다. (docs/20 §4-5)
          ★ 고민이 바뀌면 고른 것도 새로 받습니다 — 돈에서 고른
          「월급」이 몸 물음에 실려 가면 안 됩니다. */}
      {rep.asks && !rep.extra_error && !topicSkipped && (
        <details className="conversion-details"><summary>내 상황을 더 알려주기 · 선택</summary>
        <TopicAsk
          key={rep.concern + ":" + rep.asks.id}
          spec={rep.asks}
          busy={asking}
          onSkip={() => {
            if (!s.chartId) return;
            s.set({ topicPick: {
              chartId: s.chartId, lensId, concern: s.concern, choice: "",
            } });
          }}
          onSubmit={(x) => {
            setAsking(true);
            /* ★ 캐릭터 몫을 지우지 않습니다. 갈아 끼우면 방금 적은
               상대 사주가 사라져 그 컷이 같이 접힙니다. */
            setExtras((prev) => ({ ...(prev || {}), ...x }));
            /* 여기서 답했으면 세션에도 남깁니다 — 다음 화면에서 또
               묻지 않도록. 남기는 것은 **고른 것**뿐이오. */
            const t = (x as { topic?: { choice: string; choice2?: string; choice3?: string; choice4?: string; choice5?: string } }).topic;
            if (t && s.chartId) {
              s.set({ topicPick: {
                chartId: s.chartId, lensId, concern: s.concern,
                choice: t.choice, ...(t.choice2 ? { choice2: t.choice2 } : {}),
                ...(t.choice3 ? { choice3: t.choice3 } : {}),
                ...(t.choice4 ? { choice4: t.choice4 } : {}),
                ...(t.choice5 ? { choice5: t.choice5 } : {}),
              } });
            }
          }}
        />
        </details>
      )}

      {rep.extra_error && (
        <div className="warn noprint">
          <p>{rep.extra_error}</p>
          <p className="sm">
            이 항목만 접었어요. 다른 내용은 아래에서 계속 읽을 수 있어요.
          </p>
        </div>
      )}

      {/* ★ 리포트 앞에 묻는 행동 물음 여섯 (engine/probe · 2026-09-11).
          답하면 「그대의 답에서 보인 것」 컷이 한 줄 바로 뒤에 섭니다.
          다른 물음(고민·캐릭터 몫)을 지우지 않습니다 — 합쳐 보냅니다. */}
      {rep.probes && !probeSkipped && !rep.extra_error && (
        <ProbeAsk
          key={"probe:" + lensId}
          spec={rep.probes as ProbeSpec}
          busy={asking}
          onSkip={() => setProbeSkipped(true)}
          onSubmit={(x) => {
            setAsking(true);
            setExtras((prev) => ({ ...(prev || {}), ...x }));
          }}
        />
      )}

      <div className="scroll" id="scroll">
        <div className="scrollhead">
          <p className="who">{rep.lens.name}</p>
          <p className="hanja">{rep.lens.hanja}</p>
          {pillars.length > 0 && (
            <div className="eight">
              {pillars.map((p) => <span key={p.label}>{p.gz}</span>)}
            </div>
          )}
          <p className="cnt">
            읽을 수 있는 항목 {rep.cuts.length}개
            {rep.locked.length > 0 && ` · 추가 구매 항목 ${rep.locked.length}개`}
          </p>
        </div>

        <ReadingSymbols lens={lensId} tarot={topicFits?keptTopic?.tarot:undefined} sunSigns={s.features?.sun_signs}/>
        <ReadingBasis basis={rep.reading_basis} />
        {rep.opening && (
          <p className="saying" dangerouslySetInnerHTML={{ __html: rep.opening }} />
        )}

        {/*
          ★ 한 컷씩 뜨오 (2026-09-02).

            전에는 열여덟~스물두 컷이 한꺼번에 쏟아졌습니다. 그러면
            손님은 읽는 게 아니라 **훑습니다.** 한 컷씩 뜨면 그 컷
            하나를 보게 되고, 읽는 속도를 손님이 정합니다.

            뜨기 전 한 줄은 그 컷이 **실제로 보는 자리**입니다 —
            근거 줄에서 뽑습니다(lib/think.ts). 지어낸 뜸이 아니라
            대 볼 수 있는 말이라야 합니다.

            첫 컷은 이미 화면에 있으니 기다리지 않습니다(eager).
        */}
        {/* ★ 끝이 끝으로 읽히게 합니다 — 「이제 마지막 자리요」 는 본문의
            마지막(덮으며)에 붙습니다. 근거는 본문 위에 같은 급으로 둡니다.
            신살 컷에는 인물 그림이 들어갑니다 (renderCut). */}
        {coreCuts.map((c, i) => renderCut(c, i, coreCuts, true))}

        {lensCuts.length > 0 && (
          <section className="foldgroup">
            {/* ★ 한 줄로 둡니다 — 여러 줄로 쪼개면 과부 줄 감사가 앞뒤
                조각을 한 문장으로 읽어 엉뚱한 데를 짚소 (tools/widow). */}
            <p className="foldhead"><b>{rep.lens.name}</b>의 상세 풀이 — {lensCuts.length}개</p>
            {lensCuts.map((c, i) => renderCut(c, i, lensCuts, false))}
          </section>
        )}
        {ledgerCuts.length > 0 && (
          <section className="foldgroup">
            <p className="foldhead"><b>계산 근거</b> — 근거 {ledgerCuts.length}개</p>
            {ledgerCuts.map((c, i) => renderCut(c, i, ledgerCuts, false))}
          </section>
        )}

        {rep.closing && (
          <p className="saying close"
             dangerouslySetInnerHTML={{ __html: rep.closing }} />
        )}

        {/* 종이에만 실립니다 — 어디서 나온 종이인지 */}
        <div className="printfoot">
          사주당 · {rep.lens.name}이 본 것 · {printedOn}
          <br />
          계산한 사주는 하나요. 읽는 눈이 스물이에요.
          맞힌다는 말은 하지 않아요 — 무엇을 보고 한 말인지만 적어 두었어요.
        </div>
      </div>

      {rep.tier === "free" && rep.sells && rep.locked.length > 0 && <div className="noprint">
        <NextReading lensId={lensId} cuts={rep.locked} onOpen={openPrice} />
      </div>}
      <div className="handles noprint">
        <button onClick={() => window.print()}>
          인쇄 · PDF로 저장
        </button>
        <button onClick={() => void makeLink()} disabled={sharing}>
          {sharing ? "공유 링크 만드는 중…" : shareUrl ? "공유 링크 복사" : "공유 링크 만들기"}
        </button>
        {rep.locked.length > 0 && (
          <button onClick={() => setTab("c4")}>추가 풀이 {rep.locked.length}개</button>
        )}
        {daeunCut && <button onClick={() => setTab("c3")}>10년 단위 사주 해석</button>}
        <button onClick={() => setTab("c6")}>다 읽었습니다</button>
      </div>

      {shareMsg && <p className="handlenote noprint">{shareMsg}</p>}
      <p className="handlenote noprint">
        내려받기는 인쇄창에서 <b>“PDF로 저장”</b>을 고르면 돼요.
        공유 링크에는 <b>생년월일시와 출생 지역이 담기지 않아요</b> — 계산한 사주와 읽은
        자리만 가요. 90일이 지나면 스스로 닫혀요.
      </p>

      {/* ★ 아래로 — 더 있다는 표시 (2026-09-07).
          컷이 한 개씩 뜨는데 **내릴 까닭을 화면이 말한 적이 없었소.**
          한 컷을 다 읽은 손님에게는 거기가 끝으로 보입니다. */}
      <ScrollHint />
    </Shell>
  );
}

export default function ReportPage() {
  return (
    <Suspense fallback={<Shell title="읽다"><p className="sm">…</p></Shell>}>
      <ReportInner />
    </Suspense>
  );
}
