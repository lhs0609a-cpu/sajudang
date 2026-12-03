/**
 * API 클라이언트.
 *
 * ★ 계산과 문장은 전부 서버에 있습니다. 여기서 사주를 계산하거나
 *   문장을 만들지 마세요. (docs/02 §7 · CLAUDE.md 절대 규칙 5)
 */
import type {
  ChartRequest, ChartResponse, DailyResponse, Features,
  HookResponse, RelayResponse, ReportResponse, Shared, Summary,
} from "@shared/chart";
import {saveCurrentReading} from './member';
import {loadSelfResponse} from './self-response';

const UPSTREAM = process.env.NEXT_PUBLIC_API_BASE ?? "http://localhost:8000";
const BASE = typeof window==='undefined' ? UPSTREAM : window.location.origin+'/api/backend';

export const API_BASE = BASE;

/**
 * 배포된 사이트인데 API 주소가 localhost 로 남아 있으면 아무것도 못 합니다.
 * 조용히 실패하지 말고 그 사실을 화면에 알립니다.
 */
export function apiMisconfigured(): boolean {
  if (typeof window === "undefined") return false;
  const localApi = /^https?:\/\/(localhost|127\.0\.0\.1)/.test(UPSTREAM);
  const localSite = /^(localhost|127\.0\.0\.1)$/.test(window.location.hostname);
  return localApi && !localSite;
}

/**
 * 목패 한 장. ★ 값도 분량도 **서버가 세어서** 줍니다.
 *
 * 화면이 제 손으로 적으면 엔진이 달라져도 그 줄은 안 바뀌어 다시
 * 어긋납니다 — "평생운 18컷 · 25페이지" 라 적혀 있었고 실제로는
 * 11컷이었습니다.
 */
/**
 * 걸어 둔 카드가 지금 어떤 상태인가.
 *
 * ★ 여기에 빌링키는 없습니다. 있어서도 안 됩니다 — 그건 그 카드로
 *   반복해서 긁을 수 있는 열쇠라 서버 밖으로 안 나갑니다. 화면이 받는
 *   것은 **카드 뒷자리 넉 자**뿐입니다.
 */
export interface SubView {
  has: boolean;
  active: boolean;
  status?: string;
  price: number;
  /** 카드 뒷자리 넉 자. 없으면 null. */
  card?: string | null;
  card_name?: string | null;
  period_end?: string | null;
  /** 다음에 빠져나갈 날. 그만두기를 눌렀으면 null. */
  next_charge?: string | null;
  /** 그만두기를 눌렀는가. 눌렀어도 치른 달은 끝까지 봅니다. */
  ending?: boolean;
  months?: number;
  fails?: number;
  last_error?: string | null;
  days_left?: number;
  enabled: boolean;
  reason?: string | null;
}

export interface TierCard {
  id: string;
  name: string;
  price: number;
  base_price?: number;
  promotion?: {percent:number; ends_at:string; server_now:string} | null;
  referral?: {percent:number; expires_at:number} | null;
  /**
   * 달마다 자동으로 빠져나가는가.
   *
   * ★ 「한 달 듣기」만 참입니다. 한때 자동결제 없이 「달마다」라 적어
   *   놓았던 자리라, 이 값과 실제 동작이 어긋나지 않게 조심하세요 —
   *   서버(`routers/pay.get_tiers`)가 정합니다. 화면이 적지 않습니다.
   */
  per_month: boolean;
  /**
   * 사는 길. `payment` 은 결제창(한 번 긁기), `billing` 은 카드 등록입니다.
   * 길이 다르므로 버튼이 부르는 자리도 다릅니다.
   */
  flow?: "payment" | "billing";
  /** 며칠짜리인가. 영구면 null. */
  days: number | null;
  /** 한 번 치르면 계속인가. all·one 이 참입니다. */
  forever: boolean;
  note: string;
  /** 이 명식으로 실제 열리는 자리 수. one 은 한 사람, all·sub 은 스무 사람 합계. */
  cuts: number;
  /** 그 분량이 몇 글자인가. '컷' 은 손님의 말이 아닙니다. */
  chars: number;
  /** 읽는 데 걸리는 어림 시간(분). 서버가 글자 수로 셉니다. */
  minutes: number;
  /** 몇 사람이 열리는가. one 은 1, all·sub 은 스무 사람. */
  lenses: number;
  locked: number;
  opens: string[];
  needs_extra_input?: boolean;
  required_inputs?: string[];
}

/** 값을 치른 직후 **실제로** 열린 것. 명식 캐시가 없으면 counted=false. */
export interface Granted {
  counted: boolean;
  cuts?: number;
  chars?: number;
  minutes?: number;
  lenses?: number;
  tier_name?: string;
}

export class ApiError extends Error {
  constructor(public status: number, message: string, public progress?:number) {
    super(message);
  }
}

const rebuilding = new Map<string, Promise<void>>();
async function rebuildSavedChart(chartId: string): Promise<void> {
  if (rebuilding.has(chartId)) return rebuilding.get(chartId)!;
  const task = (async () => {
    let saved;
    try { saved = JSON.parse(localStorage.getItem("sajudang-session") || "null")?.state; } catch {}
    if (!saved || saved.chartId !== chartId || !saved.year || !saved.month || !saved.day) {
      throw new ApiError(409, "계산한 사주를 다시 입력해 주세요. 구매 내역은 내 보관함에서 그대로 확인할 수 있어요.");
    }
    const result = await call<ChartResponse>("/v1/chart", {method:"POST", body:JSON.stringify({
      year:saved.year, month:saved.month, day:saved.day, hour:saved.hourKnown ? saved.hour : null,
      minute:saved.hourKnown ? saved.minute : null, hour_known:saved.hourKnown, sex:saved.sex, birth_city:saved.city,
    })}, false);
    if (result.chart_id !== chartId) throw new ApiError(409, "입력 정보가 변경됐어요. 처음 화면에서 계산한 사주를 다시 확인해 주세요. 구매 내역은 유지돼요.");
  })();
  rebuilding.set(chartId, task);
  try { await task; } finally { rebuilding.delete(chartId); }
}

/**
 * 주인 쪽지 — 주인으로 로그인해 있으면 값으로 잠긴 자리가 다 열립니다.
 *
 * ★ 화면이 자격을 정하는 것이 **아닙니다.** 여기서 싣는 것은 주인 문에서
 *   받은 쪽지(`x-admin-token`)와 기계 열쇠(`x-funnel-key`)뿐이고, 맞는지는
 *   서버가 봅니다 (`services/api/adminview.py`). 쪽지가 없거나 삭았으면
 *   그냥 손님입니다.
 *
 * ★ 브레이크는 이걸로 안 풀립니다 — 릴레이 2명·하루 결제 2건은 그대로요.
 */
export function adminHead(): Record<string, string> {
  if (typeof window === "undefined") return {};
  const h: Record<string, string> = {};
  try {
    const token = localStorage.getItem("sd.admintoken");
    if (token) h["x-admin-token"] = token;
    const key = localStorage.getItem("sd.adminkey");
    if (key) h["x-funnel-key"] = key;
    // 주인도 무료 구간이 어떻게 보이는지 봐야 합니다 — 주인 자리의
    // 「손님처럼 보기」 가 이 자리를 켭니다.
    if (localStorage.getItem("sd.adminguest") === "1") h["x-admin-view"] = "guest";
  } catch { /* 막힌 브라우저 */ }
  return h;
}

async function call<T>(path: string, init?: RequestInit, recover = true): Promise<T> {
  // Bound read/calculation waits; payment mutations keep their own reconciliation flow.
  const bounded = !path.startsWith("/v1/pay/") || /^\/v1\/pay\/(tiers|peek)(?:[?]|$)/.test(path);
  const controller = bounded ? new AbortController() : null;
  const forwardAbort = () => controller?.abort();
  if (controller && init?.signal) {
    if (init.signal.aborted) controller.abort();
    else init.signal.addEventListener('abort', forwardAbort, {once:true});
  }
  let timedOut = false;
  const timeout = controller ? setTimeout(() => {timedOut=true;controller.abort();}, 20000) : null;
  try {
    const res = await fetch(BASE + path, {
      ...init,
      signal: controller?.signal ?? init?.signal,
      headers: { "Content-Type": "application/json", ...adminHead(), ...(init?.headers ?? {}) },
    });
    if (!res.ok) {
      const url = new URL(BASE + path);
      url.pathname=url.pathname.replace(/^\/api\/backend/,'');
      if (recover && typeof window !== "undefined" && res.headers.get("X-Chart-Rebuild") === "1" &&
          /^\/v1\/(chart\/|report$|hook$|summary$|daily$|omnibus$|pay\/(tiers|peek)$)/.test(url.pathname)) {
        let body: {chart_id?:string} = {};
        try { body = JSON.parse(typeof init?.body === "string" ? init.body : "{}"); } catch {}
        const chartId = body.chart_id || url.searchParams.get("chart_id") ||
          (url.pathname.startsWith("/v1/chart/") ? decodeURIComponent(url.pathname.slice(10)) : null);
        if (chartId) { await rebuildSavedChart(chartId); return call<T>(path, init, false); }
      }
      let detail = res.statusText;
      let progress:number|undefined;
      try {
        const body = await res.json();
        if(res.status===425 && typeof body.detail?.progress==="number")progress=body.detail.progress;
        detail = typeof body.detail === "string" ? body.detail : JSON.stringify(body.detail);
      } catch {
        /* 본문이 JSON 이 아니면 statusText 로 둔다 */
      }
      throw new ApiError(res.status, detail, progress);
    }
    return await res.json() as T;
  } catch (error) {
    if (timedOut) throw new ApiError(408, "연결이 오래 걸리고 있어요. 입력은 남아 있으니 다시 불러와 주세요.");
    throw error;
  } finally {
    init?.signal?.removeEventListener('abort', forwardAbort);
    if (timeout) clearTimeout(timeout);
  }
}

const post = <T>(path: string, body: unknown, signal?:AbortSignal) =>
  call<T>(path, { method: "POST", body: JSON.stringify(body),signal });

export const api = {
  chart: (req: ChartRequest) => post<ChartResponse>("/v1/chart", req),

  /** 새로고침 뒤 chart_id 만 남았을 때 명식을 되찾는다. */
  getChart: (chartId: string) =>
    call<ChartResponse>(`/v1/chart/${encodeURIComponent(chartId)}`),

  hook: (req: {
    chart_id: string; concern: string; axis4?: string | null;
    name?: string; lens_id?: string | null;
    topic?: {choice:string; choice2?:string; choice3?:string; choice4?:string; choice5?:string} | null;
    /** 「아니오」가 몇 번 나왔는가. 둘이면 도령이 짚는 자리를 바꿉니다. */
    misses?: number;
  }) => post<HookResponse>("/v1/hook", req),

  topicSpec: (concern:string,lensId?:string) => call<{
    id:string; title:string; q:string; options:{id:string;label:string}[];
    q2?:string; options2?:{id:string;label:string}[];
    q3?:string; options3?:{id:string;label:string}[];
    character_axis?:string; q4?:string; options4?:{id:string;label:string}[];
    q5?:string; options5?:{id:string;label:string}[];
  }>(`/v1/report/topic/${encodeURIComponent(concern)}${lensId?`?lens_id=${encodeURIComponent(lensId)}`:''}`),

  /**
   * ★ session_id 를 반드시 실어 보냅니다.
   *   tier 는 "보고 싶다" 는 말일 뿐이고, 실제로 열리는 것은 서버가
   *   치른 주문을 보고 정합니다. 안 보내면 무료 구간만 오오.
   *   응답의 tier 가 **실제로 내려온 티어**이니 그걸 믿으세요.
   */
  report: (req: {
    chart_id: string; lens_id: string; tier: string;
    session_id: string; concern: string; axis4?: string | null;
    /**
     * 손님이 적은 이름.
     *
     * ★ 셈에는 안 씁니다 — **부르는 데만** 씁니다. 어떤 캐릭터는
     *   이름으로 부릅니다(월하선녀·시계장이·패선생·약초의원).
     *   안 적었으면 그 캐릭터의 대신 부르는 말로 물러섭니다.
     */
    name?: string;
    /**
     * 이 캐릭터가 따로 받는 것. **저장되지 않습니다** —
     * 특히 상대 사주는 제3자의 생년월일이라 본인 동의가 없습니다.
     * 서버가 계산하고 버립니다. (engine/extras.py · docs/11)
     */
    extras?: Record<string, unknown> | null;
  },signal?:AbortSignal) => {
    const self=req.lens_id==='pungun'?loadSelfResponse(req.chart_id):undefined;
    return post<ReportResponse>("/v1/report",{...req,extras:{...(self?{self_knowledge:self}:{}),...req.extras}},signal).then(report=>{void saveCurrentReading(report).catch(()=>{});return report;});
  },

  /**
   * 추가 입력에서 고를 수 있는 것들.
   *
   * ★ 이 엔드포인트가 있는데 화면이 안 쓰고 있었습니다. 그래서
   *   캐릭터가 입력을 요구하는 51.3%에게 그 컷이 조용히 사라졌습니다.
   */
  reportChoices: (lensId?: string) => call<Record<string, unknown>>(
    "/v1/report/choices" + (lensId ? `?lens_id=${encodeURIComponent(lensId)}` : "")),

  relay: (req: {
    chart_id: string; session_id: string;
    read?: string[]; skipped?: string[]; last_lens?: string | null;
    /**
     * 손님이 여섯 칸에서 고른 자리.
     *
     * ★ 안 실으면 릴레이가 고민을 못 봅니다. 그러면 고른 뜻이 리포트
     *   안에서만 살고, 다음 사람을 고르는 자리에서는 죽습니다.
     */
    concern?: string | null;
  }) => post<RelayResponse>("/v1/relay", req),

  /** 실제로 다음 캐릭터로 넘어갈 때. 세션 브레이크 카운터를 올린다. */
  consumeRelay: (sessionId: string) =>
    post<{ used: number; limit: number; blocked: boolean }>(
      `/v1/relay/consume?session_id=${encodeURIComponent(sessionId)}`, {}),

  feedback: (req: {
    statement_id: string; chart_id: string;
    /** 1 그렇소 · 0 아니오 · **null 글쎄올시다**(노출로만 셉니다) */
    answer?: 0 | 1 | null;
    stage?: string; lens_id?: string | null; concern?: string; axis4?: string | null;
  }) => post<{ ok: boolean; recorded: number }>("/v1/feedback", req),

  /**
   * 공감률. 응답 100건 미만이면 shown=false — 숫자를 지어내지 말 것.
   *
   * ★ 그때도 `seen`(이 문장이 몇 번 나갔는가)은 옵니다. 공감률이 비어
   *   있는 동안 그 자리를 비워 두면 사회적 증거가 0인 채로 결제
   *   갈림길까지 갑니다. 노출 수는 정확도 주장이 아니라 사실입니다.
   */
  agreement: (statementId: string) =>
    call<{ shown: boolean; rate?: number; total?: number; seen?: number;
           min_responses?: number }>(
      `/v1/agreement?statement_id=${encodeURIComponent(statementId)}`),

  /*
   * 소리 — 한 마디를 읽어 달라고 청한다.
   *
   * ★ 글을 아무거나 보내지 않습니다. 훅은 뱅크에서 나온 문장이라
   *   statement_id 가 함께 가고, 캐릭터 첫마디는 이름으로 부릅니다.
   *   서버에 열쇠가 없으면 `ready:false` 가 오오 — 오류가 아니라
   *   **없음**이라, 화면은 조용히 넘어갑니다.
   */
  voice: (ask: { kind: "hook"; statement_id: string; html: string }
               | { kind: "lens"; lens_id: string }) =>
    post<{ key: string | null; url: string | null; ready: boolean }>(
      "/v1/voice", ask),

  /* ── 분석지 · 공유 ── */
  summary: (req: {
    chart_id: string; concern: string; axis4?: string | null;
    lens_id?: string; name?: string; topic?: Record<string,string> | null;
  }) => post<Summary>("/v1/summary", req),

  /** 공유 링크 발급. 생년월일시는 담기지 않는다. */
  share: (req: {
    chart_id: string; concern: string; axis4?: string | null;
    lens_id?: string; name?: string; from_name?: string;
    reveal?: "full" | "light" | "sentence"; topic?: Record<string,string> | null; card_id?: string;
  }) => post<{
    token: string; path: string; expires_days: number;
    includes: string[]; excludes: string[];
  }>("/v1/share", req),

  openShare: (token: string) =>
    call<Shared>(`/v1/share/${encodeURIComponent(token)}`),
  shareCardPreview: (req: {chart_id: string; lens_id: string}) => post<{
    version: string; cards: {id:string;label:string;headline:string;detail:string}[]; notice:string; excludes:string[];
  }>('/v1/share-card/preview',req),

  countShareOpen: (token: string) =>
    post<{ views: number }>(`/v1/share/${encodeURIComponent(token)}/open`, {}),

  /* ── 결제 ── */
  payConfig: () =>
    call<{ enabled: boolean; client_key: string | null; refund_notice: string }>(
      "/v1/pay/config"),

  /** 금액은 서버가 정합니다. 여기서 금액을 보내지 마세요. */
  /**
   * 목패 셋. ★ 값과 분량을 **서버가 세어서** 줍니다.
   *   화면이 제 손으로 적으면 엔진이 달라져도 그 줄은 안 바뀌어
   *   다시 어긋납니다. (전에 "18컷 · 25페이지" 라 적혀 있었고
   *   실제로는 11~12컷 · 6탭이었습니다)
   */
  payTiers: (req: {
    session_id?: string;
    chart_id: string; lens_id: string;
    concern?: string; axis4?: string | null;
    only_one?: boolean;
    extras?: Record<string, unknown>;
  }) =>
    post<{ tiers: TierCard[]; lens_id: string;
            refund_notice: string; refund_say: string }>("/v1/pay/tiers", {...req, extras: {...(req.lens_id === "pungun" ? {self_knowledge: loadSelfResponse(req.chart_id)} : {}), ...req.extras}}),

  /*
   * 엿보기 — 목패를 고른 뒤, 값을 치르기 전.
   *
   * ★ 답은 **안 옵니다.** 앞머리와 «가린 글자 수» 만 옵니다.
   *   블러가 아니라 서버가 안 보내는 것이라, 개발자도구로 벗겨도
   *   나올 게 없습니다 (docs/02 §7).
   */
  fortuneCalculate: (req: {session_id:string; chart_id:string; product_id:string; year?:number; month?:number; partner_chart_id?:string; partner?:ChartRequest; dates?:string[]}) => post<any>("/v1/fortune/calculate", req),

  fortuneProducts: () => call<{products: {id: string; name: string; price: number; kind: string; summary: string; requires_partner?: boolean}[]; bundles: {id: string; name: string; price: number; includes: string[]}[]; currency: string}>("/v1/fortune/products"),

  payPeek: (req: {
    chart_id: string; lens_id: string; tier: string;
    concern?: string; axis4?: string | null;
    extras?: Record<string, unknown>;
  }) => post<{
    tier: string; tier_name: string; lenses: number; hidden: number;
    rows: {
      lens_id: string; lens_name: string;
      ask: string; head: string; reader_head?: string; mask: number;
      source: string | null; chars: number;
    }[];
  }>("/v1/pay/peek", {...req, extras: {...(req.lens_id === "pungun" ? {self_knowledge: loadSelfResponse(req.chart_id)} : {}), ...req.extras}}),

  payPrepare: (req: {
    session_id: string; chart_id: string; lens_id: string;
    tier: string; concern?: string; analytics_sid?: string | null; product_id?: string | null;
  }) => post<{
    order_id: string; amount: number; tier: string;
    client_key: string | null; enabled: boolean;
    /** 토스에 보낼 손님 열쇠. 서버가 셉니다 — 세션 아이디를 날것으로 PG 에 보내지 않소. */
    customer_key: string;
    refund_notice: string;
    /** 같은 약속을 이 집의 말로. 결제 버튼 **바로 위**에 놓습니다. */
    refund_say: string;
    purchases_today: number; per_day_limit: number;
  }>("/v1/pay/prepare", req),

  payConfirm: (req: { session_id: string; order_id: string; payment_key: string }) =>
    post<{
      ok: boolean; tier: string; unlocked: string[]; seal: string;
      refund_notice: string;
      /** 방금 무엇을 얻었는가. ★ 서버가 셉니다 — 화면이 적지 않습니다. */
      granted: Granted;
    }>("/v1/pay/confirm", req),

  /**
   * 별점·후기.
   *
   * ★ '결제 확인됨' 을 여기서 주장하지 마세요. 그건 **치른 주문**이
   *   정합니다 (서버가 session_id 로 봅니다). 화면이 paid 를 실어
   *   보내면 그건 광고 문구를 손님이 스스로 다는 것과 같습니다.
   */
  recentReviews: (lensId?: string) => call<{reviews: {lens_id: string; rating: number | null; body: string; verified: boolean; created_at: string | null}[]}>(`/v1/review/recent${lensId ? `?lens_id=${encodeURIComponent(lensId)}` : ""}`),

  review: (req: {
    lens_id: string; rating?: number | null; body?: string;
    session_id?: string; chart_id?: string;
  }) => post<{ ok: boolean; verified: boolean; visible: boolean; say: string }>(
    "/v1/review", req),

  /**
   * 주문번호로 치른 것을 되찾습니다.
   *
   * ★ 로그인이 없습니다. 자격이 localStorage 난수(session_id)에 매여
   *   있어서, 브라우저를 지우거나 기기를 바꾸면 치른 값을 통째로
   *   잃었습니다. 서버가 토스에 되물어 실제로 치러진 주문인지 봅니다.
   */
  payRestore: (req: { session_id: string; order_id: string }) =>
    post<{ ok: boolean; tier: string; lens_id: string | null;
           expires_at: string | null; say: string }>("/v1/pay/restore", req),

  /* ══════════════════════════════════════════════════════
   * 한 달 듣기 — 자동결제
   * ══════════════════════════════════════════════════════
   *
   * ★ 사는 길이 다릅니다. 「이 자리 하나」와 「스무 사람 전부」는
   *   결제창에서 한 번 긁고 끝이지만, 달삯은 **카드를 걸어 두는**
   *   일입니다. 그래서 주문이 아니라 손님 열쇠를 받아 갑니다.
   *
   *     ① subPrepare   customerKey · 고지 문구를 받는다
   *     ② requestBillingAuth  카드 등록 창 (lib/toss.registerCard)
   *     ③ subRegister  authKey → 빌링키 + 첫 달 청구
   *
   * ★ 빌링키는 화면에 **한 번도 오지 않습니다.** 카드 뒷자리만 옵니다.
   */
  subPrepare: (req: { session_id: string }) =>
    post<{
      customer_key: string; client_key: string | null; enabled: boolean;
      amount: number; order_name: string;
      /** 카드를 걸기 전에 다 말해야 하는 것 — 값·주기·다음 날·그만두는 길 */
      terms: string[]; say: string; refund_notice: string;
      purchases_today: number; per_day_limit: number;
    }>("/v1/pay/sub/prepare", req),

  subRegister: (req: {
    session_id: string; customer_key: string; auth_key: string;
    chart_id?: string | null; concern?: string; analytics_sid?: string | null;
  }) => post<{ ok: boolean; order_id: string; sub: SubView; say: string }>(
    "/v1/pay/sub/register", req),

  subStatus: (sessionId: string) =>
    call<SubView>(
      `/v1/pay/sub?session_id=${encodeURIComponent(sessionId)}`),

  /** 그만두기. **시작한 길만큼 쉬워야 합니다** — 버튼 하나입니다. */
  subCancel: (req: { session_id: string }) =>
    post<{ ok: boolean; sub: SubView; say: string }>("/v1/pay/sub/cancel", req),

  subResume: (req: { session_id: string }) =>
    post<{ ok: boolean; sub: SubView; say: string }>("/v1/pay/sub/resume", req),

  /** 기기를 바꿨을 때. 다음 달 청구가 옛 브라우저로 가지 않게 주인도 옮깁니다. */
  subRestore: (req: { session_id: string; order_id: string }) =>
    post<{ ok: boolean; sub: SubView; say: string }>("/v1/pay/sub/restore", req),

  /**
   * 오늘의 일진.
   *
   * ★ 고른 자리를 같이 넘깁니다 — **점수는 안 바뀌고** 오늘을 어느
   *   자리에서 읽을지 한 줄이 붙습니다 (engine/daily.py).
   */
  daily: (chartId: string, concern?: string | null) =>
    call<DailyResponse>(
      `/v1/daily?chart_id=${encodeURIComponent(chartId)}`
      + (concern ? `&concern=${encodeURIComponent(concern)}` : "")),
};

export type { Features };
