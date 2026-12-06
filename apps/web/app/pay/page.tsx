"use client";
import profiles from "../../../../seed/first-portrait-profiles.json";
import decisionQuestions from "../../../../seed/character-paid-questions.json";
import PaidConcern from "@/components/PaidConcern";
import ReaderSuggestions from '@/components/ReaderSuggestions';
import { CutArtwork } from "@/components/ReadingArtwork";
import ReadingVoice from '@/components/ReadingVoice';
import { loadReadingIntent, type ReadingIntent } from '@/lib/reading-intent';
import ReadingNotebook from '@/components/ReadingNotebook';

/**
 * @screen d0 d1 d1b d2 d3
 * D · 결제 안내 — d0 무료 6단 · d1 어디까지 · d1b 엿보기 ·
 *                  d2 결제 · d3 완료
 *
 * ★ 금액과 하루 2건 상한은 **서버가 정합니다.** 여기서 계산하지 마세요.
 *   (CLAUDE.md 절대 규칙 4)
 * ★ PG 키가 없으면 결제창을 띄우지 않고 그 사실을 그대로 알립니다.
 *   성공한 척하지 않습니다.
 */
const INPUT_LABELS: Record<string,string> = {partner:'상대 생년월일·성별',meet:'관계 대상과 만난 경위',context:'현재 상황과 태도',blood:'혈액형 선택',image:'그림 선택',cards:'카드 세 장 선택'};
import { Suspense, useEffect, useState, useMemo } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { hasTopicAnswers, topicAnswers } from "@/lib/topic-answers";
import TopicAsk from "@/components/TopicAsk";
import Shell from "@/components/Shell";
import RestHere from "@/components/RestHere";
import FreeReadingJourney from "@/components/FreeReadingJourney";
import PracticeCard from "@/components/PracticeCard";
import ReadingGuide from '@/components/ReadingGuide';
import FreeReadingDetail, { FREE_DETAIL_IDS } from '@/components/FreeReadingDetail';
import ReadingBasis from '@/components/ReadingBasis';
import ReadingNavigator from '@/components/ReadingNavigator';
import Wants from '@/components/Wants';
import { freeRevelation } from '@/lib/reading-journey';
import { Say } from "@/components/Narration";
import { api, ApiError } from "@/lib/api";
import {characterCovers} from "@/lib/character-topic";
import { LENS_BY_ID, LENSES, youOf } from "@/lib/lenses";
import CharArt from "@/components/CharArt";
import { useSession, useCharacterSession, type Tier } from "@/lib/store";
import { track, analyticsId } from "@/lib/track";
import {readingEvent,readingOpen} from '@/lib/reading-retention';
import {loadSelfResponse} from '@/lib/self-response';
import { openCheckout, registerCard, checkoutCancelled } from "@/lib/toss";
import SinsalSlots from "@/components/SinsalSlots";
import type { ReportResponse } from "@shared/chart";

/* 목패의 모양은 lib/api.ts 한 곳에만 적습니다 — 여기 또 적으면
   서버가 필드를 늘려도 이 화면만 모릅니다. */
import type { Granted, TierCard, SubView } from "@/lib/api";
import ServerText from "@/components/ServerText";
import Link from 'next/link';
import PromotionNote from '@/components/PromotionNote';
import CheckoutReveal from '@/components/CheckoutReveal';
import ReadingExposure from '@/components/ReadingExposure';
import {useMember} from '@/lib/member';
import { josa } from '@/lib/josa';

/** 카드를 걸기 전에 서버가 내려보내는 것 — 손님 열쇠와 고지 문구. */
type SubOffer = Awaited<ReturnType<typeof api.subPrepare>>;

/** 엿보기 한 줄 — 답은 안 옵니다. 앞머리와 가린 글자 수만. */
interface PeekRow {
  lens_id: string; lens_name: string;
  ask: string; head: string; reader_head?: string; mask: number;
  source: string | null; chars: number;
}

interface Order {
  order_id: string;
  amount: number;
  tier: string;
  client_key: string | null;
  enabled: boolean;
  /** 토스에 보낼 손님 열쇠. 서버가 셈해 줍니다 — 세션 아이디를 날것으로 안 보내오. */
  customer_key: string;
  refund_notice: string;
  /** 같은 약속을 이 집의 말로. 결제 버튼 **바로 위**에 놓습니다. */
  refund_say: string;
  purchases_today: number;
  per_day_limit: number;
}

function PayInner() {
  const member=useMember(state=>state.user);
  const router = useRouter();
  const params = useSearchParams();
  const s = useCharacterSession();
  // The first hydrated render may still expose the server's temporary session.
  // Wait one client render before approving a returning payment or billing auth.
  const [sessionReady, setSessionReady] = useState(false);
  useEffect(() => {
    const unsubscribe = useSession.persist.onFinishHydration(() => setSessionReady(true));
    if (useSession.persist.hasHydrated()) setSessionReady(true);
    return unsubscribe;
  }, []);
  const step = params.get("step") ?? "d1";
  const lens = LENS_BY_ID[s.cur];
  const [access,setAccess]=useState<"checking"|"included"|"checkout"|"error">("checking");
  const [accessRetry,setAccessRetry]=useState(0);
  async function includedReading(signal?:AbortSignal) {
    const response=await fetch("/api/backend/v1/reading-access",{cache:"no-store",signal});
    if (!response.ok) throw new Error();
    return (await response.json()).included===true;
  }
  useEffect(()=>{
    const controller=new AbortController();
    setAccess("checking");
    includedReading(controller.signal).then(included=>{
      if(!controller.signal.aborted)setAccess(included?"included":"checkout");
    }).catch(()=>{if(!controller.signal.aborted)setAccess("error");});
    return ()=>controller.abort();
  },[member?.id,accessRetry]);
  async function openIncludedReading(){
    if(await includedReading()){
      router.replace(`/report/${s.cur}?tab=c2`);
      return true;
    }
    return false;
  }
  const charName = lens?.name ?? "도령";
  const [readingIntent, setReadingIntent] = useState<ReadingIntent | null>(null);
  useEffect(() => {
    if (sessionReady) setReadingIntent(loadReadingIntent(s.chartId, s.cur, s.concern));
  }, [sessionReady, step, s.chartId, s.cur, s.concern]);
  /* 이 사람이 손님을 부르는 말. 화면에 박은 대사도 서버가 짓는 글과
     같은 호칭을 써야 합니다 — 스무 명 중 「그대」는 셋뿐입니다. */
  const you = youOf(s.cur, s.name, s.sex);

  const [free, setFree] = useState<ReportResponse | null>(null);
  const [err, setErr] = useState<string | null>(null);
  const [retry, setRetry] = useState(0);
  /*
   * ★ 기본 선택이 「스무 사람 전부」였습니다.
   *   세 목패의 힘은 가운데가 팔리는 데서 나오는데, 그때 가운데는
   *   **지배당하는 목패**였습니다. 기본값은 지금 읽고 있던 사람이고,
   *   값이 가장 낮고, 다음 결제로 이어지는 문입니다 — 「이 자리 하나」.
   *   값이 없는 캐릭터(청동자)면 서버가 그 목패를 안 주므로,
   *   목패가 오면 첫 장으로 맞춰 둡니다.
   */
  /*
   * ★ 목패 하나가 **이미 켜진 채** 서 있었습니다 (2026-09-04).
   *
   *   기본값이 "one" 이라 셋 중 하나에 불이 들어와 있었고, 손님은
   *   고른 적이 없는데 「이걸로 열겠습니다」 를 누를 수 있었습니다.
   *   값을 치르는 자리에서 **안 고른 것이 골라져 있으면** 안 됩니다.
   */
  const [pick, setPick] = useState<Tier | null>(null);
  const requestedTier = params.get('direct')==='1' ? params.get('tier') : null;
  const directCheckout = !!requestedTier && readingIntent?.tierId===pick && requestedTier===pick;
  const offerIntent=readingIntent && (!pick || pick==='all' || (pick==='sub' && readingIntent.includedInSubscription===true) || pick===readingIntent.tierId) ? readingIntent : null;
  const selectionKey = ["sd.checkout", s.chartId, s.cur, s.concern, s.axis4].join(":");
  const [order, setOrder] = useState<Order | null>(null);
  const [busy, setBusy] = useState(false);
  const [sales, setSales] = useState<{ready:boolean;reason:string|null}|null>(null);
  useEffect(() => {
    if (!["d1", "d1b", "d2"].includes(step)) return;
    let alive = true;
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 12000);
    fetch("/api/sales-status", {signal:controller.signal}).then(r => {if (!r.ok) throw new Error(); return r.json();})
      .then(value => {if (alive) {setSales(value); if (!value.ready) track("checkout_blocked", "d1", {n:value.reason === "gateway_setup" ? 2 : 3});}})
      .catch(() => {if(alive) {setSales({ready:false,reason:"temporary"});track("checkout_blocked","d1",{n:4});}})
      .finally(() => clearTimeout(timeout));
    return () => {alive=false;clearTimeout(timeout);controller.abort();};
  }, [step, retry]);
  /* 목패 — ★ 값도 분량도 서버가 셉니다. 화면은 받아 적기만 합니다. */
  const [tiers, setTiers] = useState<TierCard[] | null>(null);
  const [showMoreTiers, setShowMoreTiers] = useState(false);
  const [allTiersLoaded, setAllTiersLoaded] = useState(false);
  /* 값을 치른 직후 **무엇을 얻었는지**. ★ 서버가 셉니다. */
  const [granted, setGranted] = useState<Granted | null>(null);
  /*
   * 엿보기 — 목패를 고른 뒤, 값을 치르기 전에 보는 자리.
   *
   * ★ 답은 **안 옵니다.** 앞머리와 가린 글자 수만 옵니다.
   *   블러가 아니라 서버가 안 보내는 것입니다 (engine/peek.py).
   */
  const [peek, setPeek] = useState<PeekRow[] | null>(null);
  const [peekError, setPeekError] = useState<string | null>(null);
  const [peekRetry, setPeekRetry] = useState(0);
  const [hidden, setHidden] = useState(0);
  /*
   * 걸어 둔 카드 — 「한 달 듣기」.
   *
   * ★ 값을 치르는 자리가 셋인데 **사는 길이 둘**입니다. 「이 자리
   *   하나」와 「스무 사람 전부」는 결제창에서 한 번 긁고 끝이고,
   *   달삯은 카드를 걸어 두고 달마다 나갑니다. 그 차이를 화면이
   *   말해야 합니다 — 안 말하면 손님은 한 번 치른 줄로 압니다.
   */
  const [sub, setSub] = useState<SubView | null>(null);

  useEffect(()=>{if(step==='d0'&&s.chartId&&s.cur==='pungun')readingOpen('d0');},[step,s.chartId,s.cur]);
  useEffect(() => {
    setTiers(null); setPick(null); setOrder(null); setFree(null); setPeek(null); setOffer(null); setPeekError(null);
    setShowMoreTiers(false); setAllTiersLoaded(false);
    try {
      const intent = sessionReady ? loadReadingIntent(s.chartId,s.cur,s.concern) : null;
      if ((requestedTier==='one'||requestedTier==='all') && intent?.tierId===requestedTier) {
        setPick(requestedTier);sessionStorage.setItem(selectionKey,requestedTier);return;
      }
      const saved = sessionStorage.getItem(selectionKey);
      if (saved === "one" || saved === "all" || saved === "sub") setPick(saved);
    } catch { /* Storage may be unavailable; explicit selection still works. */ }
  }, [s.chartId, s.cur, s.concern, s.axis4, selectionKey, sessionReady, requestedTier]);

  const kept = s.topicPick;
  const keptFits = !!kept && kept.concern === s.concern && kept.lensId === s.cur;
  const topicComplete = keptFits && hasTopicAnswers(kept);
  /* 건너뛴 것(choice "")은 서버에 안 보냅니다 — 판정할 것이 없소.
     다만 **또 묻지는 않습니다.** */
  const topicSkipped = keptFits && !hasTopicAnswers(kept);
  const topicPick = useMemo(() => keptFits && hasTopicAnswers(kept)
    ? { topic: topicAnswers(kept)! }
    : null, [keptFits, kept]);

  const wantsAllTiers = lens?.price===0 || showMoreTiers || pick === "all" || pick === "sub";
  const [continuationKey,setContinuationKey]=useState('');
  const topicKey=JSON.stringify(topicPick);
  useEffect(()=>{
    const sync=()=>setContinuationKey(JSON.stringify(s.cur==='pungun'&&s.chartId?loadSelfResponse(s.chartId):null));
    sync();window.addEventListener('sd:self-change',sync);
    return()=>window.removeEventListener('sd:self-change',sync);
  },[s.chartId,s.cur,step]);
  useEffect(()=>{setTiers(null);setAllTiersLoaded(false);setPeek(null);},[continuationKey,topicKey]);
  /* 먼저 현재 인물 상품을 엽니다. 접힌 전체 상품은 요청할 때 계산합니다. */
  useEffect(() => {
    if (!s.chartId || (tiers && (!wantsAllTiers || allTiersLoaded))) return;
    if (!["d1", "d1b", "d2"].includes(step)) return;
    let alive = true;
    api
      .payTiers({ chart_id: s.chartId, lens_id: s.cur, session_id:s.sessionId,
                  concern: s.concern, axis4: s.axis4, only_one: !wantsAllTiers, extras: topicPick || undefined })
      .then((r) => {
        if (!alive) return;
        const list = r.tiers as TierCard[];
        setTiers(list);
        if (wantsAllTiers) setAllTiersLoaded(true);
        // ★ 여기서 **대신 골라 주지 않습니다.**
        //
        //   전에는 목패가 오면 첫 장을 켜 놓았습니다. 그러면 손님은
        //   고른 적이 없는데 하나가 켜져 있고, 「이걸로 열겠습니다」 가
        //   눌리는 상태가 됩니다. 값을 치르는 자리라 더 그렇습니다.
        //
        //   고른 것이 이 캐릭터에 없을 때만 **놓습니다** (값 없는
        //   캐릭터의 '이 자리 하나'). 켜 주지는 않습니다.
        if (wantsAllTiers && pick && list.length && !list.some((t) => t.id === pick)) {
          setPick(null);
        }
      })
      .catch((e) => { if (alive) setErr(e instanceof ApiError ? e.message : "상품 정보를 불러오지 못했어요."); });
    return () => { alive = false; };
  }, [step, s.chartId, s.cur, s.concern, s.axis4, tiers, retry, wantsAllTiers, allTiersLoaded, continuationKey, topicKey]);

  /* d1b · 엿보기 — 고른 목패가 여는 자리들 */
  useEffect(() => {
    if (!["d1", "d1b", "d2"].includes(step) || !s.chartId || !pick) return;
    let alive = true;
    setPeekError(null);
    setPeek(null);
    api
      .payPeek({ chart_id: s.chartId, lens_id: s.cur, tier: pick,
                 concern: s.concern, axis4: s.axis4, extras: topicPick || undefined })
      .then((r) => {
        if (!alive) return;
        setPeek(r.rows);
        setHidden(r.hidden);
      })
      .catch((e) => {
        if (alive) setPeekError(e instanceof ApiError ? e.message : "본문 미리보기를 불러오지 못했어요.");
      });
    return () => { alive = false; };
  }, [step, s.chartId, s.cur, s.concern, s.axis4, pick, peekRetry, continuationKey, topicKey]);

  /*
   * d0 · 무료 구간
   *
   * ★ 물음이 **처방 뒤에** 있었습니다 (2026-09-10).
   *
   *   되묻는 자리(`TopicAsk`)는 만들어져 있었는데 붙어 있는 데가
   *   `report/[id]` 한 곳뿐이었습니다 — **값을 치른 뒤**입니다.
   *   손님이 짚었습니다: "환자가 어떤 상태인지 물어보지도 않고
   *   처방하는 거랑 똑같아."
   *
   *   그래서 무료 구간으로 올립니다. 여기가 묻기 가장 좋은 자리요 —
   *   진입 화면이 아니라 진입 비용이 없고(이탈의 83%가 그 앞이오),
   *   손님은 방금 제 얘기를 들어 답할 까닭이 서 있습니다.
   *   답하면 그 자리 셈으로 **무료 컷이 갈아 끼워집니다.**
   */
  /*
   * ★ 한 번만 묻습니다 (2026-09-10).
   *
   *   전에는 이 값이 화면 안에서만 살아, 값을 치르고 리포트로 넘어가면
   *   **같은 것을 또 물었습니다.** 손님 눈에는 「아까 말했는데」요.
   *   세션에 두어 두 화면이 같은 답을 씁니다.
   *
   *   고민이나 명식이 바뀌면 버립니다 — 돈에서 고른 답이 몸 물음에
   *   실려 가면 안 되오.
   */
  const [topicBusy, setTopicBusy] = useState(false);
  useEffect(() => {
    if (kept && !keptFits) s.set({ topicPick: null });
  }, [kept, keptFits, s]);
  useEffect(() => {
    if (step !== "d0" || !s.chartId || free) return;
    let alive = true;
    const controller=new AbortController();
    const started=performance.now();if(s.cur==='pungun')readingEvent('reading_request','d0',0);
    api
      .report({
        chart_id: s.chartId, lens_id: s.cur, tier: "free",
        session_id: s.sessionId, concern: s.concern, axis4: s.axis4,
        name: s.name, extras: topicPick ?? undefined,
      },controller.signal)
      .then((r) => { if (alive) { setFree(r); setTopicBusy(false);if(s.cur==='pungun')readingEvent('reading_request','d0',1,undefined,Math.round(performance.now()-started)); } })
      .catch((e) => {
        if (alive) { setTopicBusy(false);
          if(s.cur==='pungun')readingEvent('reading_request','d0',2,undefined,Math.round(performance.now()-started));
          setErr(e instanceof ApiError ? e.message : "펴지 못했어요."); }
      });
    return () => { alive = false; controller.abort(); };
  }, [step, s.chartId, s.cur, s.concern, s.axis4, free, retry, topicPick, topicComplete]);

  /*
   * 결제창에서 돌아왔다 — 토스가 ?toss=ok&paymentKey=… 로 되돌려 보냅니다.
   *
   * 결제창은 페이지를 통째로 떠났다 옵니다. 그래서 승인은 여기서 하오.
   * 금액은 안 보냅니다 — 서버가 주문에 적어 둔 값을 씁니다.
   */
  const tossBack = params.get("toss");
  const [settling, setSettling] = useState(tossBack === "ok");
  const [confirmRetry, setConfirmRetry] = useState(0);
  /*
   * ★ 값이 빠져나간 뒤 **나갈 문이 없었습니다** (2026-09-10).
   *
   *   `payConfirm` 이 성공하면 d3 로 가고 실패하면 err 가 섭니다.
   *   그런데 **아무 대답도 안 오면** settling 이 참인 채로 굳습니다.
   *   그때 손님이 보는 것은 버튼 하나 없는 「확인하고 있소」 한 줄이오.
   *   돈은 이미 건너갔는데 화면은 멈춰 있고 누를 데가 없습니다 —
   *   이 집에서 손님이 가장 불안한 순간에 막다른 화면을 둔 것입니다.
   *
   *   ★ 실패라고 말하지 않습니다. 아직 모르니까요. **오래 걸린다**고만
   *     말하고 결제 내역으로 가는 길을 냅니다. 거기서 상태를 봅니다.
   */
  useEffect(() => {
    if (tossBack !== "ok" || !sessionReady) return;
    const orderId = params.get("order") ?? params.get("orderId");
    const paymentKey = params.get("paymentKey");
    if (!orderId || !paymentKey) {
      track("checkout_stage", "d2", {stage:4,n:1});
      setErr("결제 정보를 확인할 수 없어요. 결제 내역에서 상태를 먼저 확인해 주세요.");
      setSettling(false);
      return;
    }
    setSettling(true);
    setErr(null);
    let alive = true;
    track("checkout_stage", "d2", {stage:4,n:0});
    api
      .payConfirm({ session_id: s.sessionId, order_id: orderId,
                    payment_key: paymentKey })
      .then((r) => {
        if (!alive) return;
        track("checkout_stage", "d2", {stage:4,n:2});
        setGranted(r.granted);
        setSettling(false);
        if ((r.granted as any)?.product_id) {
          router.replace(`/fortune/result?product=${encodeURIComponent((r.granted as any).product_id)}`);
          return;
        }
        s.set({
          tier: r.tier as Tier, paid: true,
          seals: s.seals.includes(r.seal) ? s.seals : [...s.seals, r.seal],
        });
        track("pay_done", "d2");
        const intent=loadReadingIntent(s.chartId,s.cur,s.concern);
        if(intent?.chapterId && (r.tier==='all'||(r.tier==='one'&&intent.tierId==='one'&&r.seal===intent.lensId))) {
          router.replace(`/report/${encodeURIComponent(intent.lensId)}?tab=c2&chapter=${encodeURIComponent(intent.chapterId)}`);
        } else router.replace("/pay?step=d3");
      })
      .catch((e) => {
        if (!alive) return;
        track("pay_fail", "d2", {stage:5});
        track("checkout_stage", "d2", {stage:4,n:1});
        setErr(e instanceof ApiError ? e.message : "승인 결과를 확인하지 못했어요. 결제 내역을 확인한 뒤 다시 시도해 주세요.");
        setSettling(false);
      });
    return () => { alive = false; };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [tossBack, confirmRetry, sessionReady, s.sessionId]);

  /* 결제창에서 물러섰다 */
  useEffect(() => {
    if (tossBack !== "fail") return;
    const cancelled = checkoutCancelled(params.get("code"));
    track(cancelled ? "pay_cancel" : "pay_fail", "d2", {stage:3});
    setErr(cancelled ? "결제를 취소했어요. 선택한 상품은 남아 있으니 원할 때 다시 진행하세요." : "결제가 완료되지 않았어요. 결제 내역을 확인한 뒤 다시 진행해 주세요.");
  }, [tossBack, params]);

  /*
   * 카드 등록에서 돌아왔다 — 「한 달 듣기」.
   *
   * ★ 결제창과 **다른 길**입니다. 토스가 돌려보내는 것은 paymentKey 가
   *   아니라 `authKey` 이고, 이 시점에는 **아직 아무 돈도 안 빠져나갔습니다.**
   *   서버가 authKey 를 빌링키로 바꾸고, 그 열쇠로 첫 달을 긁소.
   *   그러니 여기서 "치렀다" 고 화면을 넘기면 안 되오 — 서버 대답을
   *   받고 넘깁니다.
   */
  const subBack = params.get("sub");
  const [carding, setCarding] = useState(subBack === "ok");
  const [slow, setSlow] = useState(false);
  useEffect(() => {
    if (!settling && !carding) { setSlow(false); return; }
    const t = setTimeout(() => setSlow(true), 8000);
    return () => clearTimeout(t);
  }, [settling, carding]);
  useEffect(() => {
    if (subBack !== "ok" || !sessionReady) return;
    const customerKey = params.get("customerKey");
    const authKey = params.get("authKey");
    if (!customerKey || !authKey) {
      setErr("카드 등록 정보를 확인할 수 없어요. 내 보관함에서 구독 상태를 확인해 주세요.");
      setCarding(false);
      return;
    }
    let alive = true;
    api
      .subRegister({
        session_id: s.sessionId, customer_key: customerKey,
        auth_key: authKey, chart_id: s.chartId, concern: s.concern, analytics_sid: analyticsId(),
      })
      .then((r) => {
        if (!alive) return;
        setSub(r.sub);
        setCarding(false);
        s.set({ tier: "sub" as Tier, paid: true });
        track("pay_done", "d2");
        const intent = loadReadingIntent(s.chartId, s.cur, s.concern);
        router.replace(intent?.chapterId && intent.includedInSubscription===true
          ? `/report/${encodeURIComponent(intent.lensId)}?tab=c2&chapter=${encodeURIComponent(intent.chapterId)}`
          : "/pay?step=d3&sub=done");
      })
      .catch((e) => {
        if (!alive) return;
        track("pay_fail", "d2", {stage:6});
        track("checkout_stage", "d2", {stage:4,n:1});
        setErr(e instanceof ApiError ? e.message : "결제 카드를 등록하지 못했어요.");
        setCarding(false);
      });
    return () => { alive = false; };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [subBack, sessionReady, s.sessionId]);

  useEffect(() => {
    if (subBack !== "fail") return;
    track(checkoutCancelled(params.get("code")) ? "pay_cancel" : "pay_fail", "d2", {stage:4});
    setErr("카드 등록이 중단됐어요. 내 보관함에서 구독 상태를 확인해 주세요.");
  }, [subBack, params]);

  /* d2 · 주문 만들기 — 금액·상한은 서버가 판정한다 */
  useEffect(() => {
    if (!["d1", "d1b", "d2"].includes(step) || !s.chartId || order || tossBack || subBack) return;
    // ★ 안 고르고 d2 로 바로 들어온 자리(주소를 치거나 레일로 뛰거나).
    //   없는 값으로 주문을 만들지 않고 목패로 돌려보내오.
    if (access!=="checkout" || !sessionReady || !pick || !sales?.ready) return;
    // ★ 달삯은 주문이 아니오 — 카드를 걸어 두는 일이라 길이 다릅니다.
    //   서버도 이 길로 오면 409 로 돌려보냅니다 (pay.prepare).
    if (pick === "sub") return;
    let alive = true;
    setErr(null);
    track("checkout_stage", "d1", {stage:1,n:0});
    api
      .payPrepare({
        session_id: s.sessionId, chart_id: s.chartId,
        lens_id: s.cur, tier: pick, concern: s.concern, analytics_sid: analyticsId(),
      })
      .then((o) => { if (alive) {setOrder(o);track("checkout_stage", "d1", {stage:1,n:2});} })
      .catch((e) => {
        if (alive) {track("checkout_stage", "d1", {stage:1,n:1});track("checkout_blocked", "d1", {n:5});setErr(e instanceof ApiError ? e.message : "결제 금액을 확인하지 못했어요. 선택은 남아 있으니 다시 시도해 주세요.");}
      });
    return () => { alive = false; };
  }, [access, step, sessionReady, s.chartId, s.sessionId, s.cur, s.concern, pick, order, sales?.ready, tossBack, subBack, retry]);

  /*
   * d2 · 달삯 — 손님 열쇠와 **고지 문구**를 받아 온다.
   *
   * ★ 고지가 서버에서 오는 까닭: 값·주기·다음 날은 서버가 정합니다.
   *   화면이 제 손으로 "매달 9,900원" 이라 적어 두면 값을 고쳤을 때
   *   그 줄만 옛말로 남습니다 — 목패 이름이 두 벌이라 어긋났던 자리와
   *   같은 종류의 사고입니다.
   */
  const [offer, setOffer] = useState<SubOffer | null>(null);
  useEffect(() => {
    if (access!=="checkout" || !sessionReady || !["d1", "d1b", "d2"].includes(step) || pick !== "sub" || offer || tossBack || subBack || !sales?.ready) return;
    let alive = true;
    setErr(null);
    api
      .subPrepare({ session_id: s.sessionId })
      .then((o) => { if (alive) setOffer(o); })
      .catch((e) => {
        if (alive) {track("checkout_blocked", "d1", {n:6});setErr(e instanceof ApiError ? e.message : "카드 등록을 준비하지 못했어요. 다시 시도해 주세요.");}
      });
    return () => { alive = false; };
  }, [access, step, sessionReady, pick, s.sessionId, offer, tossBack, subBack, sales?.ready, retry]);

  if (sessionReady && s.chartId && ["d1","d1b","d2"].includes(step) && !tossBack && !subBack &&
      !(keptFits && kept.chartId === s.chartId && kept.note?.trim())) {
    return <Shell title="내 고민 상담"><PaidConcern lensId={s.cur} name={charName} initial={readingIntent?.reflection} onSave={note=>
      s.set({topicPick:{choice:"",...(keptFits && kept.chartId===s.chartId ? kept : {}),chartId:s.chartId,lensId:s.cur,concern:s.concern,note}})
    }/></Shell>;
  }
  if (s.chartId && ["d0","d1"].includes(step) && !tossBack && !subBack && !characterCovers(s.cur,s.concern)) return (
    <Shell title="상담 분야 선택"><h1>{charName}의 전문 분야를 선택해 주세요.</h1>
    <p>{lens?.topics}</p><button className="btn" onClick={()=>router.push("/?step=a5")}>분야와 상담자 선택하기</button></Shell>
  );
  if (step === "d0") {
    if (!s.chartId) return <Shell screen="d0" title="무료 해석 시작하기">
      <p className="conversion-lead">자꾸 반복되는 고민, 어디서 답이 갈릴까요. 생년월일과 지금 상황을 알려주면 무료 풀이로 시작할 수 있어요.</p>
      <button className="btn" onClick={() => router.push("/")}>생년월일 입력하기</button>
    </Shell>;
    const cuts = free?.cuts ?? [];
    const review = s.hookReview;
    const same = review?.chartId === s.chartId && review.concern === s.concern && review.lensId === s.cur;
    const rejected = same ? Object.entries(review.answers).filter(([, answer]) => answer === false).map(([stage]) => stage) : [];
    const stageNames: Record<string,string> = {"0":"비교해 본 생활 예시", "1":"고민을 대하는 방식", "2":"제안한 행동", "2.5":"고민과 타고난 성향의 차이", "3":"마지막 확인 질문"};
    const additionalCuts = cuts.filter(c => rejected.length > 0 || (!FREE_DETAIL_IDS.has(c.id) && !c.insight));
    const openPrice = () => {track("price_click", "d0"); router.push("/pay?step=d1");};
    return (
      <Shell screen="d0" title="고민에 관한 무료 상세 풀이">
        {/*
          ★ 이 화면만 **장면이 없었습니다** (2026-09-19).

            conversion.css 56행이 `[data-screen="d0"] .scr > .sceneart`
            를 180px 로 잡아 두고 있는데, 정작 장면을 그리는 컴포넌트가
            없었습니다. 자리는 있고 그림만 빠진 것이오.

            들어가는 길(a1 골목 · a6 글자가 서다 · a7 훅)은 전부 클립이
            도는데, 손님이 **가장 오래 머무는 화면**(재보니 1,766초)에만
            그림이 없었습니다.

            `desk`(붓·벼루·빈 종이)는 이미 클립이 들어와 있고 읽고 적는
            자리라 뜻이 맞습니다. 자리는 CSS 가 이미 180px 로 잡아 두었으니
            목패가 아래로 밀리지 않습니다.
        */}
        <h1 className="conversion-note free-reading-byline">{charName}의 무료 풀이</h1>
        {err && <><Say who={charName} lens={s.cur}>{err}</Say><button className="btn" onClick={() => {setErr(null);setRetry(n => n + 1);}}>무료 해석 다시 불러오기</button></>}
        {!free && !err && <p role="status">해석과 근거를 정리하고 있어요…</p>}
        {free && <>
          {rejected.length > 0 ? <section className="conversion-card" aria-label="맞지 않았던 해석 다시 보기">
            <h2>맞지 않다고 답한 {rejected.length}개 내용은 참고하지 않아도 돼요.</h2>
            <p>직접 아니라고 답한 해석을 성격으로 단정하지 않을게요. 생년월일에서 계산한 기둥은 그대로지만, <strong>그 해석이 실제 경험과 같다는 뜻은 아니에요.</strong></p>
            <ul>{rejected.map(stage => <li key={stage}>{stageNames[stage] ?? "확인 질문"}</li>)}</ul>
            {free.editorial && <ServerText as="p" className="conversion-note" html={`계산에서 확인한 근거 · ${free.editorial.observation}`} />}
            <p>맞지 않았던 설명은 결론에서 빼고 읽어도 돼요. 다른 경험을 찾아 맞추거나 다시 설명해야 할 의무는 없어요.</p>
            <button className="btn gh" onClick={() => {track("reading_mismatch", "d0", {n: 1}); router.push("/?step=a3");}}>태어난 정보 다시 확인하기</button>
            <button className="btn gh" onClick={() => {track("reading_mismatch", "d0", {n: 2}); router.push("/lobby");}}>다른 기준으로 판단하는 해석자 고르기</button>
          </section> : <FreeReadingDetail cuts={cuts} locked={free.locked} lensId={s.cur} workbench={free.free_workbench} onOpen={openPrice} inlineAfter={free.inline_after} />}
          {/*
            ★ 되묻는 자리. 목패 **앞**에 둡니다 — 답이 무료 구간 안에서
              값을 해야 「묻고 처방한다」가 되오. 값을 치른 뒤에 물으면
              그건 처방하고 나서 증상을 묻는 것이오.
          */}
          {free.asks && !free.extra_error && !topicSkipped && (
            <details className="conversion-details">
            <summary>내 상황을 더 알려주기 · 선택</summary>
            <TopicAsk
              screen="d0"
              key={free.concern + ":" + free.asks.id}
              spec={free.asks}
              busy={topicBusy}
              onSkip={() => {
                if (!s.chartId) return;
                track("topic_ask", "d0");
                s.set({ topicPick: {
                  chartId: s.chartId, concern: s.concern, lensId:s.cur, choice: "",
                } });
              }}
              onSubmit={(x) => {
                const t = (x as { topic?: { choice: string; choice2?: string; choice3?: string; choice4?: string; choice5?: string } }).topic;
                if (!t || !s.chartId) return;
                setTopicBusy(true);
                track("topic_ask", "d0");
                s.set({ topicPick: {
                  chartId: s.chartId, lensId: s.cur, concern: s.concern,
                  choice: t.choice, ...(t.choice2 ? { choice2: t.choice2 } : {}),
                  ...(t.choice3 ? { choice3: t.choice3 } : {}),
                  ...(t.choice4 ? { choice4: t.choice4 } : {}),
                  ...(t.choice5 ? { choice5: t.choice5 } : {}),
                } });
                setFree(null);
              }}
            />
            </details>
          )}
          {/* 상세 해석과 실천을 먼저 전달하고, 이어지는 질문과 가격을 뒤에 둡니다. */}
          <details className="conversion-details"><summary>입력한 답과 계산 정보 확인하기</summary><ReadingBasis basis={free.reading_basis} /></details>
          {!rejected.length && !cuts.some(c=>c.html.includes('data-self-story="whole-v1"')) && <details className="conversion-details"><summary>내 메모와 실천 기록</summary><ReadingNotebook report={free}/>{free.practice && <PracticeCard key={free.practice.id} practice={free.practice} lensId={s.cur}/>}</details>}
          {additionalCuts.length > 0 && <details className="conversion-details" aria-label="무료 해석과 계산 근거" data-additional-free-count={additionalCuts.length}>
            <summary>{rejected.length ? "원래 해석과 계산 근거" : "더 읽고 싶다면 · 추가 무료 풀이와 계산 근거"}</summary>
            <p className="conversion-note">{additionalCuts.length}개 항목을 아래에서 바로 읽을 수 있어요.</p>
            {rejected.length > 0 && <p className="conversion-note">아래는 응답 전 생년월일과 고민으로 만든 원래 해석이에요. 아니라고 답한 대목이 맞는 것으로 바뀐 것은 아니에요.</p>}
             {additionalCuts.map(c => <section className="blk" key={c.id} data-free-cut={c.id}>
               <CutArtwork id={c.id} title={c.reader_title ?? c.title} />
               <ReadingVoice lensId={s.cur} label={c.id === 'chart' ? '계산 근거' : c.id === 'spine' ? '무료 핵심 해석' : c.id === 'spine_scene' ? '고민 속 장면' : c.id === 'closing_cut' ? '오늘의 결론' : '이 항목의 해석'}>
                {c.id === "sinsal" ? <SinsalSlots html={c.reader_html ?? c.html} /> : <div dangerouslySetInnerHTML={{__html:c.reader_html ?? c.html}} />}
              </ReadingVoice>
              <details className="reading-evidence"><summary>왜 이렇게 읽었나요?</summary><ServerText as="p" className="src" html={c.source} /></details>
            </section>)}
          </details>}
          {/*
            ★ 무료가 끝나면 **누구에게 물을지** 잇습니다 (2026-09-17).

              손님이 시켰소 — "자연스럽게 무료가 끝나면 20명 보여주고
              누구한테 상담받을지도 연결되어야하고".

              여기 있던 것은 「값을 고르겠습니다」 와 「한 장으로
              받겠습니다」 둘뿐이었소. 이 사람 말이 안 맞는 손님에게는
              나가는 길밖에 없었습니다.

              목록이 아니라 **추천**입니다 — 이 집은 사주 조건이 다음
              사람을 고르는 집이오. 브레이크(세션 2명)는 서버가 세니
              그대로 둡니다.
          */}
          {/*
            ★ 값 묻는 자리 — 본문을 다 읽은 **바로 뒤**입니다.
              앞에 뒀던 것을 여기로 옮긴 것이오. 나가는 문(다른 사람 ·
              오늘은 여기까지 · 쉬어 가기)보다 **먼저** 섭니다.
              조르는 말은 안 답니다 — 자리만 바로잡습니다.
          */}
          {/*
            ★ 네 자리(재물 · 사랑 · 운명 · 사람)를 **처음으로 켭니다**
              (2026-09-21).

              `routers/report` 가 `wants` 를 만들어 응답에 실어 온 지
              오래인데, 앱 어느 파일에서도 그 낱말을 안 읽고 있었소.
              값을 치를지 정하는 바로 그 자리에서 이 집이 가진 가장
              센 장치가 한 번도 안 켜졌다는 뜻이오.

              여는 사실은 그 사람 여덟 글자에서 **센 것**이고, 답은
              첫머리까지만 진짜로 오고 나머지는 **길이만** 옵니다 —
              흐린 게 아니라 여기 없소.
          */}
          {!free.free_journey && (lens?.price ?? 0) > 0 && <div className="reading-next">
            <p>{rejected.length ? "맞지 않았던 설명은 빼고 읽어 보세요. 추가 해석의 내용도 먼저 확인할 수 있어요." : <>무료 해석을 읽고 더 궁금한 내용이 있다면, <strong>추가로 읽을 제목과 실제 첫 문장</strong>을 먼저 확인해 주세요.</>}</p>
            <button className="btn" onClick={openPrice}>결제 후 열리는 질문·첫 문장·가격 보기</button>
          </div>}
          <FreeReadingJourney report={free} />
          {cuts.some(c=>c.html.includes('data-self-story="whole-v1"'))?<a className="btn gh" href="#self-knowledge-note">내가 확인한 내 모습 다시 보기</a>:<button className="btn gh" onClick={() => router.push("/summary")}>오늘 본 풀이 요약 받기</button>}
        </>}
        {/* 쉬어 가는 자리 — 값을 묻기 **전**입니다. 값 뒤에 두면
            그건 안 산 사람을 붙잡는 자리가 되오. */}
        <RestHere visits={s.visits} hour={new Date().getHours()}
                  concern={s.concern} returning={s.visits > 1} />
      </Shell>
    );
  }

  if (["d1", "d1b", "d2"].includes(step)) {
    const tier = tiers?.find((t) => t.id === pick);
    const selectTier = (t: TierCard) => {
      if (pick === t.id) return;
      setPick(t.id as Tier); setOrder(null); setOffer(null); setPeek(null); setErr(null);
      try {sessionStorage.setItem(selectionKey,t.id);} catch {}
      track("tier_pick", "d1");
    };
    const product = (t: TierCard) => (
      <button key={t.id} className="conversion-product" aria-pressed={pick === t.id}
        onClick={() => selectTier(t)}>
        <strong>{pick === t.id ? "✓ " : ""}{t.id === "one" ? `${charName} 해석` : t.name}</strong>
        <strong className="conversion-price">{t.price.toLocaleString()}원</strong>
        {!!t.base_price && t.base_price>t.price && <span><s>{t.base_price.toLocaleString()}원</s> → {t.referral?`함께 보기 ${t.referral.percent}% 할인`:`기간 ${t.promotion?.percent}% 할인`}</span>}
        <PromotionNote value={t.promotion} />
        <span>{t.per_month ? `${t.days ?? 30}일마다 자동 결제` : "한 번 결제 · 영구 열람"}</span>
        <span>{t.lenses > 1 ? `${t.lenses}명이 같은 사주를 각자 중요하게 보는 내용으로 풀어 드려요.` : `${charName} 한 명의 자세한 해석이에요. 왜 이런 모습이 반복되는지, 결정할 때 무엇을 볼지 함께 읽어요.`}</span>
        <span>{t.cuts}개 항목 · {t.chars>0 && `${t.chars.toLocaleString()}자 · 약 ${t.minutes}분 · `}무료 내용 포함</span>{t.needs_extra_input && <span>더 입력해야 읽을 수 있는 항목은 결제 전에 알려 드려요.</span>}
        <span className="product-action">{pick === t.id ? "선택 완료 · 아래에서 실제 질문과 첫 문장 보기" : "결제 후 받는 답을 먼저 보기 →"}</span>
      </button>
    );
    if (settling || carding) return (
      <Shell screen="d2" title="결제 결과 확인" legal>
      {/* editorial95:d2 */}
      <p className="sm">주문번호는 <b>영수증처럼</b> 같은 결제를 다시 확인하는 표식이에요. 입력한 결제 확인이 늦어도 새 주문부터 만들지 마세요.</p>
        {/*
          ★ 앱에서 가장 낮은 화면이었습니다 — 연출 42점 (2026-09-10).
            당김 20 · 팩폭 25 · 울림 0 · 명확 29 · 마흔아홉 자.

            그런데 여기는 **손님이 가장 불안한 자리**입니다. 돈은 이미
            건너갔고, 화면에는 「확인하고 있소」 한 줄뿐이었습니다.
            무엇을 확인하는지도, 지금 나가도 되는지도 안 적혀 있었습니다.

            셋을 답니다 — 무엇을 보고 있는지, 나가도 되는지, 오래 걸리면
            어디로 가는지.
        */}
        <div className="conversion-card" role="status">
          <h2>결제 결과를 확인하고 있어요.</h2>
          <p>이제 무엇을 보고 있는가?</p>
          <p>결제 승인과 해석을 열 수 있는지 함께 확인하고 있어요. 확인이 끝나면 구매한 해석으로 안내할게요.</p>
          {tier && <p>승인이 끝나면 <b>{tier.cuts}개 항목</b>이 열려요.</p>}
          {/*
            ★ 감동 45 — 이 흐름에서 가장 낮은 축이 여기 있었습니다.
              돈이 이미 건너간 자리라 손님이 가장 불안한데, 글에는
              절차만 적혀 있고 그 불안을 알아주는 말이 한 마디도
              없었습니다. 알아주는 말을 먼저 두고 **셀 수 있는 수**로
              안심시킵니다 — 「금방 됩니다」 는 아무것도 약속하지
              않지만 「8초」 는 대 볼 수 있소.
          */}
          <p>결제 확인 중이에요. 8초가 지나도 화면이 열리지 않으면 아래 구매 내역에서 상태를 확인해 주세요. 같은 주문이 <b>2번</b> 긁히는 일은 없어요.</p>
          <p className="sm"><mark>열람 권한은 치른 그 자리 하나에 붙어요 — 20명이 한꺼번에 열리는 것은 아니에요.</mark></p>
          <span className="src">근거 · 토스 승인 응답 · 주문 기록 · 열람 권한 표</span>
          <p className="sm">이 화면에서 나가도 값은 그대로요. 승인이 끝나면 「내 보관함」의 결제 내역에 남아요.</p>
        </div>
        {slow && (
          <div className="conversion-status" role="alert">
            <p>여느 때보다 오래 걸려요. 화면이 안 열리거든 결제 내역부터 보세요 — 두 번 긁히지는 않아요.</p>
            <button className="btn gh" onClick={() => router.push("/me")}>결제 내역 확인하기</button>
          </div>
        )}
      
      </Shell>
    );
    return (
      <Shell screen="d1" title="추가 해석과 결제" legal onBack={() => router.push("/pay?step=d0")}>
      {/* editorial95:d1 */}

        <div className="conversion-intro consultation-offer">
          <p className="conversion-kicker">{charName}의 자세한 해석</p>
          <h1 className="conversion-title">{offerIntent?.question ?? charName+'의 상세 풀이'}</h1>
          {offerIntent && <p className="checkout-reading-intent">이 질문은 「{offerIntent.title}」에서 이어서 읽을 수 있어요. 아래에서 포함 항목과 가격을 확인해 주세요.</p>}
          {readingIntent?.reflection&&<aside className="reading-personal-next checkout-self-reflection" data-voice-fixed><p>무료풀이에서 내가 남긴 질문</p><strong>{readingIntent.reflection}</strong>{readingIntent.mbti&&<p>함께 비교한 성향 · {readingIntent.mbti}</p>}</aside>}
          <p className="conversion-lead">{lens?.specialty}</p>
          <p className="conversion-note">{directCheckout?"선택한 상품의 본문과 가격을 확인하세요.":"상품을 선택하면 내 사주로 쓴 본문 일부와 가격을 볼 수 있어요."}</p>
        </div>
        {sales?.reason === "gateway_setup" && <p className="conversion-status" role="status">결제 서비스 연결을 준비하고 있어요. 지금은 무료 해석을 이용해 주세요.</p>}
        {sales?.reason === "temporary" && <div className="conversion-status" role="alert"><p>결제 가능 상태를 확인하지 못했어요. 입력과 선택은 그대로 남아 있어요.</p><button className="btn gh" onClick={() => {setSales(null);setRetry(n => n + 1);}}>결제 연결 다시 확인하기</button></div>}
        {!sales && <p role="status">결제 가능 상태를 확인하고 있어요…</p>}
        {!s.chartId && <div className="conversion-status"><p>먼저 태어난 정보로 무료 해석을 확인해 주세요.</p><button className="btn" onClick={() => router.push("/?step=a5")}>무료 해석 시작하기</button></div>}
        {err && <div className="warn" role="alert"><p>{err}</p>{!tiers && <button className="btn" onClick={() => {setErr(null);setRetry(n => n + 1);}}>상품 다시 불러오기</button>}<button className="btn gh" onClick={() => router.push("/me")}>결제 내역·구독 확인</button>
          {tossBack === "ok" && params.get("paymentKey") && (params.get("order") || params.get("orderId")) && <button className="btn" onClick={() => setConfirmRetry(n => n + 1)}>같은 주문 승인 다시 확인하기</button>}
          {tiers && pick && !tossBack && !subBack && <button className="btn gh" onClick={() => {setErr(null);setRetry(n => n + 1);}}>선택한 상품의 결제 조건 다시 확인하기</button>}
          {(tossBack || subBack) && <button className="btn gh" onClick={() => router.replace("/pay?step=d1")}>상품으로 돌아가기</button>}</div>}
        {s.chartId && !tiers && !err && <p role="status">이 계산한 사주에서 열리는 내용을 확인하고 있어요…</p>}
        {tiers && !directCheckout && <>
          <div id="pricelist" className="conversion-products">{tiers.filter(t => t.id === "one").map(product)}</div>
          <details className="conversion-details" onToggle={event => {if (event.currentTarget.open) setShowMoreTiers(true);}} open={pick === "all" || pick === "sub" || !tiers.some(t => t.id === "one") ? true : undefined}>
            <summary>다른 열람 방식 보기</summary><div className="conversion-products">{tiers.filter(t => t.id !== "one").map(product)}</div>
            {showMoreTiers && !allTiersLoaded && !err && <p role="status">전체 인물의 실제 분량과 가격을 확인하고 있어요.</p>}
            {showMoreTiers && !allTiersLoaded && err && <button className="btn gh" onClick={() => {setErr(null);setRetry(n => n + 1);}}>다른 열람 방식 다시 불러오기</button>}
          </details>
          {/*
            ★ 이 화면에 **다른 사람으로 가는 길이 없었습니다** (2026-09-16).

              손님이 짚었습니다 — "추가 해석과 결제에서 스무 사람들도
              넘어갈 수 있도록 잘 보여야지. 스무 사람 페이지를 보여주던가."

              맞습니다. 여기 있는 것은 목패 하나(지금 고른 사람)와
              「스무 사람 전부 99,000원」 뿐이었습니다. 뒤엣것은 **상품**
              이지 사람을 고르는 자리가 아닙니다. 이 사람이 안 맞는
              손님에게는 나가는 길밖에 없었습니다 — 10만 명에서 나간
              사람의 25.7%가 이 화면입니다.

              이 집이 파는 것은 「겹치는 데와 갈리는 데」요. 그러려면
              **누구로 볼지 고를 수 있어야** 합니다. 값을 더 권하는
              자리가 아니라 **바꿔 볼 수 있다고 알리는** 자리입니다.

              ★ 여기서 값을 안 올립니다. 다른 사람으로 가면 그 사람
                목패가 서고, 값은 저마다 제 값입니다 (price_of).
          */}
          <details className="otherseats conversion-details">
            <summary>다른 해석자의 설명도 살펴보기</summary>
            <p className="lab">이 사람이 아니어도 돼요</p>
            <p className="sm">같은 출생 정보를 상담자 20명이 서로 다른 질문으로 살펴봐요. 상담자마다 포함된 풀이와 가격이 다르니 구매 전에 확인해 주세요.</p>
            <ReaderSuggestions concern={s.concern} onChoose={id=>{
              s.set({cur:id});
              router.push('/pay?step=d1');
            }}/>
            <button className="btn gh" onClick={() => router.push("/lobby?tab=b2")}>상담자 20명을 다 보겠습니다</button>
          </details>
        </>}
        {tier && <div className="conversion-checkout" aria-live="polite">
          <section className="conversion-card" aria-label="추가 질문과 실제 미리보기 및 총액">
            <h2>{charName}의 풀이 미리보기</h2>
            {offerIntent?.question && !offerIntent.excerpt && <p>{offerIntent.question}</p>}
            {readingIntent&&!offerIntent&&<p className="conversion-note">앞에서 고른 「{readingIntent.title}」은 이 상품에 포함되지 않아요. 해당 질문을 읽으려면 {readingIntent.tier}를 선택해 주세요.</p>}
            <p>{tier.cuts}개 항목 · {tier.id === 'one' ? `${charName}의 추가 해석` : tier.name}</p>
            {offerIntent?.excerpt ? <blockquote data-selected-question-preview><strong>{offerIntent.question}</strong><p>{offerIntent.excerpt}…</p><small>방금 고른 질문에 이어지는 실제 본문의 첫 부분</small>{offerIntent.deliverable&&<p>{offerIntent.deliverable}</p>}</blockquote>
              : peek?.[0] && !peekError ? <blockquote><strong>{peek[0].ask}</strong><p>{peek[0].reader_head ?? peek[0].head}</p><small>내 사주로 작성한 풀이 중에서</small></blockquote>
              : <p>{peekError ? "미리보기를 불러오지 못했어요. 아래에서 다시 불러올 수 있어요." : "내 사주에 맞는 첫 문장을 불러오고 있어요."}</p>}
            <ReadingExposure screen="d1" event="reading_price" stage={1} identity={`${s.chartId}:${s.cur}:${tier.id}`}><p className="conversion-price">총 {(order?.amount ?? offer?.amount ?? tier.price).toLocaleString()}원</p></ReadingExposure>
            <p>{tier.per_month ? `${tier.days ?? 30}일마다 자동 결제` : '한 번 결제 · 자동 결제 없음'}</p>
          </section>

          <PromotionNote value={tier.promotion} />
          <div className="conversion-card">
            <h2>{tier.id === "one" ? `${charName} 해석` : tier.name}</h2>
            <section aria-labelledby="paid-contents">
              <h3 id="paid-contents">{charName}에게 듣는 여섯 가지 답</h3>
              <p>{profiles[s.cur as keyof typeof profiles]?.유료결과}</p>
              {keptFits && kept.note && <blockquote>{kept.note}</blockquote>}
              <ol>
                {decisionQuestions[s.cur as keyof typeof decisionQuestions]?.map(item=>
                  <li key={item.question}><strong>{item.question}</strong><p>{item.answer}</p></li>)}
              </ol>
              {tier.opens.length>0 && <details className="conversion-details checkout-open-list">
                <summary>{charName}의 풀이 항목 보기</summary>
                <ol>{tier.opens.map((title,index)=><li key={index}><span>{index+1}</span><strong>{title}</strong></li>)}</ol>
                {tier.opens.length<tier.cuts && <p>이 밖에 {tier.cuts-tier.opens.length}개 항목이 더 있어요.</p>}
              </details>}
            </section>
            <div id="checkout-terms" className="checkout-terms" tabIndex={-1}><ReadingExposure screen="d1" event="reading_price" stage={2} identity={`${s.chartId}:${s.cur}:${tier.id}`}><span className="sm">결제 전 금액과 조건을 확인하세요.</span></ReadingExposure>
              {!member&&<p className="sm">결제 후 다른 기기에서도 다시 읽으려면 <Link href={'/me?returnTo='+encodeURIComponent('/pay?step=d1&direct=1&tier='+tier.id)}>로그인·회원가입하고 이어가기</Link>. 비회원 결제 후에도 같은 브라우저에서 가입하면 구매를 연결할 수 있습니다.</p>}
            {access==="included" && <button className="btn" disabled={busy} onClick={async()=>{
              setBusy(true);
              try {if(!await openIncludedReading())setAccess("checkout");}
              catch {setAccess("error");} finally {setBusy(false);}
            }}>결제하기 · 관리자 무료 열람</button>}
            {access==="error" && <button className="btn gh" onClick={()=>setAccessRetry(n=>n+1)}>열람 권한 다시 확인하기</button>}
            {access==="checkout" && pick !== "sub" && order && <>
              <p className="conversion-price">{order.amount.toLocaleString()}원 <small>한 번 결제</small></p>
              <p className="conversion-note">{pick === "all" ? "전체 인물의 해석" : `${charName}의 해석`} · 영구 열람 · 자동 결제 없음</p>
              <div className="vow">{order.refund_say}</div><p className="conversion-note">{order.refund_notice}</p>
              <p className="conversion-note">오늘 구매 {order.purchases_today} / {order.per_day_limit}건</p>
              {order.enabled && order.client_key && sales?.ready ? <button className="btn" disabled={busy} onClick={async () => {
                setBusy(true); setErr(null); track("pay_start", "d1");
                try { if(await openIncludedReading())return; await openCheckout({ clientKey: order.client_key!, orderId: order.order_id, amount: order.amount, orderName: tier.name, customerKey: order.customer_key }); }
                catch (e) { track(checkoutCancelled(e) ? "pay_cancel" : "pay_fail", "d1", {stage:1}); setErr(checkoutCancelled(e) ? "결제를 취소했어요. 선택한 상품은 남아 있으니 원할 때 다시 진행하세요." : "결제창에 연결하지 못했어요. 결제 내역을 확인한 뒤 다시 시도해 주세요."); }
                finally { setBusy(false); }
              }}>{busy ? "결제창 연결 중…" : `${order.amount.toLocaleString()}원 결제하기`}</button>
              : !sales ? <p role="status">결제 연결을 확인하고 있어요…</p> : <p className="conversion-status">결제 서비스 연결이 준비되지 않았어요. 무료 해석을 계속 읽거나 결제 내역을 확인해 주세요.</p>}
            </>}
            {access==="checkout" && pick === "sub" && offer && <>
              <p className="conversion-price">{offer.amount.toLocaleString()}원 <small>{tier.days ?? 30}일마다 자동 결제</small></p>
              <div className="vow">{offer.terms.map((t,i) => <p key={i}>{t}</p>)}</div>
              <p className="conversion-note">{offer.refund_notice}</p>
              {offer.enabled && offer.client_key && sales?.ready ? <button className="btn" disabled={busy} onClick={async () => {
                setBusy(true); setErr(null); track("pay_start", "d1");
                try { if(await openIncludedReading())return; await registerCard({ clientKey: offer.client_key!, customerKey: offer.customer_key }); }
                catch (e) { track(checkoutCancelled(e) ? "pay_cancel" : "pay_fail", "d1", {stage:2}); setErr(checkoutCancelled(e) ? "카드 등록을 취소했어요. 원할 때 다시 진행하세요." : "카드 등록에 연결하지 못했어요. 구독 내역을 확인한 뒤 다시 시도해 주세요."); }
                finally { setBusy(false); }
              }}>{busy ? "카드 등록 연결 중…" : `${offer.amount.toLocaleString()}원 정기결제 등록하기`}</button>
              : !sales ? <p role="status">카드 등록 연결을 확인하고 있어요…</p> : <p className="conversion-status">지금은 정기결제를 제공하지 않아요. 한 번 결제하는 상품의 내용을 확인해 주세요.</p>}
            </>}
            {access==="checkout" && sales?.ready && !order && pick !== "sub" && !err && <p role="status">결제 금액과 조건을 확인하고 있어요…</p>}
            {access==="checkout" && sales?.ready && !offer && pick === "sub" && !err && <p role="status">정기결제 조건을 확인하고 있어요…</p>}
            </div>
            <details className="conversion-details checkout-more-examples"><summary>포함된 다른 해석과 분량 보기 · 선택</summary>
            <CheckoutReveal lensId={s.cur} name={charName} peek={peek} previewError={peekError} cuts={tier.cuts} chars={tier.chars} minutes={tier.minutes} question={offerIntent?.question} deliverable={offerIntent?.deliverable} />
            </details>
            {tier.needs_extra_input && <div className="conversion-note">
              <p>일부 해석은 추가 입력이 필요해요 — {(tier.required_inputs ?? []).map(key => (INPUT_LABELS[key] ?? '현재 상황')).join(' · ') || '상대 정보 또는 현재 상황'}.</p>
              <p>입력은 선택이에요. 생년월일로 읽는 본문은 볼 수 있고, 입력하지 않은 정보에 대한 추가 해석은 열리지 않아요. 혈액형·그림·카드는 자기 성찰을 위한 참고 내용이에요.</p>
            </div>}
            {tier.id === "all" && <p className="conversion-note">이미 읽은 내용도 포함돼요. 전체 상품은 다른 인물의 관점을 함께 읽는 방식이며, 모든 인물에서 한 명 상품보다 본문이 길어지는 것은 아니에요.</p>}
            {!peek && !peekError && <p role="status">선택한 상품의 실제 본문을 불러오고 있어요…</p>}
            {peekError && <div className="conversion-status" role="alert"><p>{peekError}</p><button className="btn gh" onClick={() => setPeekRetry(n => n+1)}>본문 미리보기 다시 불러오기</button></div>}


          </div>
        </div>}
        {directCheckout && <button className="btn gh" onClick={()=>router.replace('/pay?step=d1')}>다른 상품과 비교하기</button>}
        <p className="conversion-lead">추가 상품을 고르지 않아도 무료 풀이는 계속 읽을 수 있어요.</p>
        <button className="btn gh" onClick={() => router.push("/pay?step=d0")}>무료 해석으로 돌아가기</button>
        <p className="conversion-note">하루 구매는 2건까지요. 이미 구매했다면 내 보관함에서 결제 내역과 복원 방법을 확인해 주세요.</p>
      
      </Shell>
    );
  }

  /* d3 · 완료 */
  if (step === "d3") {
    if (!s.paid && !granted && !sub?.has) return <Shell screen="d3" title="결제 내역 확인">
      <p className="conversion-lead">이 화면만으로는 결제 완료를 확인할 수 없어요. 내 보관함에서 결제 내역을 확인해 주세요.</p>
      <button className="btn" onClick={() => router.push("/me")}>결제 내역 확인</button>
    </Shell>;
    return (
      <Shell screen="d3" title="구매한 풀이가 열렸어요">
        <button className="btn mt"
                onClick={() => router.push("/report/" + s.cur + "?tab=c2")}>
          구매한 풀이 읽기
        </button>
        {sub?.has && (
          <div className="dz">
            <div className="k">30일마다 자동 결제돼요</div>
            <p>
              {sub.price.toLocaleString()}원 <small>/ 30일</small>
              {sub.card && <small> · 끝자리 {sub.card}</small>}
            </p>
            <p className="sm">
              다음 결제일은 {(sub.next_charge ?? "").slice(0, 10)}이에요.
              자동 결제를 멈추려면 내 보관함에서 ‘구독 해지’를 눌러 주세요.
            </p>
          </div>
        )}

        {granted?.counted && (
          <div className="dz">
            <div className="k">{granted.tier_name}</div>
            <p>
              {granted.lenses && granted.lenses > 1
                ? `상담자 ${granted.lenses}명의 풀이를 볼 수 있어요.`
                : "구매한 상담자의 풀이를 볼 수 있어요."}
            </p>
            <p className="sm">
              풀이 {granted.cuts}개
            </p>
          </div>
        )}



        {/*
          ★ 값을 치른 직후인데 **되찾는 길**이 한 줄도 없었습니다.

            보관함·가입은 이미 다 있는데(`/me` · `member_accounts`),
            안내가 **결제 전**에만 있었습니다(d1). 값을 치르기 전에는
            아직 남의 얘기라 안 읽히고, 다 치르고 나면 아무도 말을
            안 해 줍니다. 비회원 자격은 이 브라우저의 난수 하나에
            매여 있어서, 쿠키를 지우면 치른 값이 조용히 사라집니다.

            읽는 길을 먼저 내고(위 버튼) 그 아래에 매어 두는 길을
            냅니다 — 여기서 물으면 방금 치른 주문이 그대로 붙습니다.
        */}
        {member ? (
          <p className="sm mt">
            <b>{member.username}</b>님의 계정에 이 구매가 붙어 있어요.
            펴서 읽으면 보관함에 남고, 다음부터는 로그인만 하면
            어느 기기에서든 다시 열려요.
            {" "}<Link href="/me">보관함 보기</Link>
          </p>
        ) : (
          <div className="conversion-card mt">
            <p className="conversion-kicker">다음에 또 펴 보시려거든</p>
            <h2>다른 기기에서도 읽으려면 계정에 보관하세요</h2>
            <p>
              비회원 구매는 이 브라우저에 저장된 이용 번호로 확인해요. 저장 정보를 지우거나 다른 기기에서 열면 주문번호로 구매를 복구해야 해요.
            </p>
            <p>
              <mark>이 브라우저에서 가입하거나 로그인하면 방금 치른 구매가 그대로 계정에 붙어요.</mark>
              {" "}다음부터는 로그인만 하면 같은 풀이를 몇 번이든 다시 펴 볼 수 있어요.
              받는 것은 아이디와 비밀번호뿐이에요 — 이메일도 전화번호도 묻지 않아요.
            </p>
            <span className="src">이 브라우저의 구매 내역을 로그인한 계정에 보관해요. 다른 계정에 이미 보관한 구매는 옮기지 않아요.</span>
            <Link className="btn" href={"/me?returnTo=" + encodeURIComponent("/report/" + s.cur + "?tab=c2")}>
              로그인·가입하고 구매 내역 보관하기
            </Link>
            <p className="sm">
              나중에 가입해도 돼요 — 같은 브라우저라면 그때 이어 붙어요.
              먼저 읽고 오셔도 좋아요.
            </p>
          </div>
        )}
      </Shell>
    );
  }

  return <Shell screen="d1" title="추가 해석"><button className="btn" onClick={() => router.replace("/pay?step=d1")}>상품 확인하기</button></Shell>;
}

export default function PayPage() {
  return (
    <Suspense fallback={<Shell title="결제 안내"><p className="sm">…</p></Shell>}>
      <PayInner />
    </Suspense>
  );
}
